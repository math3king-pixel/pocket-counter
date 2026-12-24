"""특성 카운터(data.json과 cards/의 abil). 타입 상성만으로는 안 잡히는, 특성 덕분에 유리한 상대를 뽑는다. 만들기: python -X utf8 abil.py (gen2.py → match.py 뒤에. 여러 번 돌려도 된다)
확인만: python -X utf8 abil.py 12 35
네 갈래: 틀깨기(탈·부유·옹골참 등을 무시), 천진(랭크업 무시), 상태이상 역이용(독폭주·매직가드·포이즌힐·근성·황금몸 등), 위협 역이용(오기·승기·심술꾸러기)
조건: 그 특성이 상대의 실제 채용 기술·특성에 맞물리고, 모의전(match.py)에서 밀리지 않을 것"""
import json,copy,sys
import sw
from match import B,N,P,MON,X,MVK,nk,FULL,TOP,dmg,table,sim,duel,build,hasatk,HITS,FIRST
K={d['r']:d for d in FULL}; NM=lambda r:K[r]['k']; R=range(1,len(N)+1); D_={d['rank']:d for d in N}
AB=lambda r:{a['k']:a.get('r') or 0 for a in MON[str(r)]['ab']}
MV=lambda r:{MVK[nk(n)]:p for n,p in D_[r]['moves']}
def has(b):
    b=b.rstrip('♀♂)('); return bool(b and (ord(b[-1])-0xAC00)%28)
def jo(w,a,b): return w+(a if has(w) else b)
JA={'틀깨기':'かたやぶり','천진':'てんねん','독폭주':'どくぼうそう','포이즌힐':'ポイズンヒール','매직가드':'マジックガード','근성':'こんじょう','황금몸':'おうごんのからだ','정화의소금':'きよめのしお','이상한비늘':'ふしぎなうろこ','매직미러':'マジックミラー','오기':'まけんき','승기':'かちき','심술꾸러기':'あまのじゃく'}
def variant(r,ab,mega):
    """r이 특성 ab를 쓰는 모습. mega: 메가진화한 뒤의 특성인지"""
    d=copy.deepcopy(D_[r]); b=copy.copy(B[r]); p=P[r]
    if mega:
        old=p['megas']; p['megas']=[(*g[:3],100 if g[2][0]==JA[ab] else 0) for g in old]
        st=[x for x in d['items'] if 'ナイト' in x[0]]; d['items']=st+[x for x in d['items'] if x not in st]; b=build(d); p['megas']=old
    else:
        if b.mega: d['items']=[x for x in d['items'] if 'ナイト' not in x[0]] or d['items']; old=p['megas']; p['megas']=[(*g[:3],0) for g in old]; b=build(d); p['megas']=old
        b.forms=[(v,t,JA[ab]) for v,t,_ in b.forms[:1]]
    return b
def holders(ab,th):
    o=[]
    for r in R:
        if not hasatk(r): continue
        if AB(r).get(ab,0)>=th: o.append((r,False,AB(r)[ab]))
        else:
            for f in MON[str(r)]['f']:
                if f['r'] and f['r']>=th and any(a['k']==ab for a in f.get('ab') or []): o.append((r,True,f['r'])); break
    return o
bon={}
for p in FULL:
    for s,v in (('hard',.15),('gen',.08),('face',.08)):
        for e in p[s]: bon[e['r'],p['r']]=bon.get((e['r'],p['r']),0)+v+(.17 if e['ok'] else 0)
    for e in p['trap']: bon[e['r'],p['r']]=bon.get((e['r'],p['r']),0)-.15
def swap(i,b):
    """B[i]를 b로 바꾸고 틀깨기 여부도 맞춘다. 되돌릴 값을 준다"""
    old=(B[i],i in sw.MOLD); B[i]=b; (sw.MOLD.add if b.forms[-1][2]=='かたやぶり' else sw.MOLD.discard)(i); return old
def back(i,old): B[i]=old[0]; (sw.MOLD.add if old[1] else sw.MOLD.discard)(i)
def fight(i,b,j):
    """i가 b 모습일 때 j와의 (점수, i의 최대 피해, 그 기술, 받는 최대 피해)"""
    keep=swap(i,b)
    try:
        t,u=table(i,j),table(j,i) if hasatk(j) else (0,255,0,0,0,0,0,255); s=.85*duel(i,j,t,u)+bon.get((i,j),0)-bon.get((j,i),0)
        return s,t[0],(MON[str(i)]['mv'][t[1]][0] if t[1]<255 else ''),max(u[0],u[3])
    finally: back(i,keep)
def best(i,b,j):
    keep=swap(i,b)
    try: return max([(dmg(i,x,j)*(X[MVK[nk(x['n'])]]['a'] or 100)/100,MVK[nk(x['n'])]) for x,_ in b.mv if x['n'] not in FIRST] or [(0,'')])
    finally: back(i,keep)
DEFAB=('탈','옹골참','멀티스케일','부유','타오르는불꽃','축전','저수','마중물','피뢰침','초식','흙먹기','건조피부','방탄','방음','두꺼운지방','정화의소금','퍼코트','복슬복슬','필터','수포','내열')
SETUP=('칼춤','용의춤','나쁜음모','명상','나비춤','벌크업','껍질깨기','배북','저주','코스믹파워','똬리틀기','성장')
def defab(j):
    """상대가 싸울 때 가진 방어 특성(채용률 50% 이상)"""
    a=[(k,v) for k,v in AB(j).items() if k in DEFAB and v>=50]
    m=[(x['k'],f['r']) for f in MON[str(j)]['f'] if f['r'] and f['r']>=50 for x in f.get('ab') or []]
    if m: return [x for x in m if x[0] in DEFAB]+([x for x in a if x[0]=='탈'])
    return a
def orb(r,n): return round(dict(D_[r]["items"]).get(n,0))
def cand():
    out={j:[] for j in R}
    for r,mg,p in holders('틀깨기',40):
        b=variant(r,'틀깨기',mg); nb=copy.copy(b); nb.forms=b.forms[:-1]+[(b.forms[-1][0],b.forms[-1][1],'-')]
        for j in R:
            if j==r: continue
            for k,_ in defab(j):
                x,mv=best(r,b,j); y,_m=best(r,nb,j)
                if k in('탈',) or k=='옹골참' and x>=1 and not B[j].mega or x>=y*1.3 and x>=.4: out[j].append((r,'틀깨기',mg,p,k,fight(r,b,j),(x,mv,y))); break
    for r,mg,p in holders('천진',40):
        b=variant(r,'천진',mg)
        for j in R:
            s=[(MV(j)[m],m) for m in SETUP if MV(j).get(m,0)>=35 and not(m=='저주' and '고스트' in K[j]['t'])]
            if j!=r and s and B[j].forms[-1][2]!='かたやぶり': out[j].append((r,'천진',mg,p,max(s)[1],fight(r,b,j),max(s)))
    for ab in('독폭주','포이즌힐','매직가드','근성','황금몸','정화의소금','이상한비늘','매직미러'):
        for r,mg,p in holders(ab,50):
            b=variant(r,ab,mg); ty=set(b.forms[-1][1])
            for j in R:
                m=MV(j); s=[]
                if ab!='정화의소금' or 1:
                    if m.get('맹독',0)>=35 and not ty&{'どく','はがね'}: s.append((m['맹독'],'맹독'))
                    if m.get('도깨비불',0)>=35 and 'ほのお' not in ty and (ab not in('독폭주','포이즌힐') or orb(r,'どくどくだま')>=50): s.append((m['도깨비불'],'도깨비불'))
                if j!=r and s: out[j].append((r,ab,mg,p,max(s)[1],fight(r,b,j),max(s)))
    for ab in('오기','승기','심술꾸러기'):
        for r,mg,p in holders(ab,50):
            b=variant(r,ab,mg)
            for j in R:
                if j!=r and AB(j).get('위협',0)>=60: out[j].append((r,ab,mg,p,'위협',fight(r,b,j),(AB(j)['위협'],'위협')))
    return out

SRC={(23,12):[["알테마 공략",0,"https://altema.jp/pokemonchampions/mimikyu-ikuseiron"],["게임위드 공략",1,"https://gamewith.jp/pokemon-champions/554989"]],(83,12):[["알테마 공략",0,"https://altema.jp/pokemonchampions/mimikyu-ikuseiron"]]}      # 공략이 이름을 꼽은 쌍
BYAB={23:[["게임위드 공략",1,"https://gamewith.jp/pokemon-champions/554989"]],35:[["게임위드 공략",1,"https://gamewith.jp/pokemon-champions/591932"]]}      # 그 특성의 쓰임을 설명한 공략
LISTED={(e['r'],p['r']) for p in FULL for s in('hard','gen') for e in p[s]}; HARD={(e['r'],p['r']) for p in FULL for e in p['hard']}; TRAP={(e['r'],p['r']) for p in FULL for e in p['trap']}
def ok(j,c):
    r,ab,mg,p,k,(sc,do,mv,ta),z=c
    if (r,j) in SRC: return True
    if (j,r) in HARD or (r,j) in TRAP: return False
    if ab=='천진': return ta<=.55 and (sc>=0 or (r,j) in LISTED)
    return sc>=.1
FM={0:'무효',.125:'⅛',.25:'¼',.5:'½',1:'1',2:'2',4:'4'}
def chips(i,j,types,ab):
    o=[]
    for m in P[i]['mv']:
        if m['c'] in 'PS' and m['p']>=10: u=sw.mult(i,m,types,ab if ab in sw.ABEFF else None); o.append([MVK[nk(m['n'])],X[MVK[nk(m['n'])]]['t'],FM.get(u,str(u)),round(m['p'])])
    return o[:6]
def card(j,c):
    r,ab,mg,p,k,(sc,do,mv,ta),z=c; me,yo=NM(r),NM(j); b=variant(r,ab,mg); why,atk,care=[],[],[]; mj=MV(j); pc=lambda v:min(999,round(v*100))
    mega=f"메가진화({p}%)하면 특성이 {jo(ab,'으로','로') if ab not in('천진',) else '천진으로'} 바뀝니다. " if mg else ''
    head=f"{mega}" if mg else ''
    a_=f"특성 {ab}" if mg else f"특성 {ab}({p}%)"
    if ab=='틀깨기':
        w={'탈':f"상대 특성을 무시하고 공격합니다. {yo}의 탈을 먼저 벗길 필요 없이 첫 공격부터 피해가 그대로 들어갑니다.",'옹골참':f"상대 특성을 무시하고 공격합니다. {yo}의 HP가 가득 차 있어도 옹골참으로 버티지 못합니다.",'멀티스케일':f"상대 특성을 무시하고 공격합니다. HP가 가득 찼을 때 피해를 절반으로 줄이는 {yo}의 멀티스케일이 통하지 않습니다.",'부유':f"상대 특성을 무시하고 공격합니다. {yo}의 부유 때문에 안 통하던 땅 기술이 그대로 들어갑니다."}.get(k,f"상대 특성을 무시하고 공격합니다. {yo}의 특성 {jo(k,'이','가')} 막거나 줄이던 기술이 그대로 들어갑니다.")
        why.append(f"{head}{jo(a_ if a_[-1]!=')' else a_,'은','는')if mg else a_+'는'} {w}")
    elif ab=='천진':
        df=k in('코스믹파워','저주','똬리틀기')
        why.append(f"{a_}이라 상대의 능력 변화를 무시합니다. {yo}{'이' if has(yo) else '가'} {k}({z[0]:.0f}%){'으로' if has(k) and (ord(k[-1])-0xAC00)%28!=8 else '로'} "+("올린 방어도 무시하고 때립니다." if df else "공격을 올려도 올리기 전과 같은 피해만 받습니다."))
        if k in('용의춤','나비춤','껍질깨기') and b.spe>=B[j].spe: care.append(f"{jo(k,'으로','로')} 오른 스피드는 그대로입니다. 먼저 맞을 수 있습니다.")
        if B[r].mega and not mg: care.append(f"메가진화하면 천진이 사라집니다. 랭크업을 막을 때는 메가진화하지 않아야 합니다.")
    elif k=='위협':
        up={'오기':'공격이 크게 올라, 내려간 만큼을 채우고도 오히려 강해집니다.','승기':'특수공격이 크게 올라갑니다.','심술꾸러기':'내려가야 할 공격이 거꾸로 올라갑니다.'}[ab]
        why.append(f"{head}{yo}의 위협({z[0]:.0f}%)을 받으면 {a_} 때문에 {up}")
        care.append(f"위협은 {jo(yo,'이','가')} 나올 때 발동합니다. {jo(me,'이','가')} 먼저 나와 있어야 이득을 봅니다.")
    else:
        po,fi=orb(r,'どくどくだま'),orb(r,'かえんだま'); st='·'.join(f"{n}({mj[n]:.0f}%)" for n in('맹독','도깨비불') if mj.get(n,0)>=35)
        if ab=='독폭주': why+=[f"맹독구슬({po}%)로 스스로 독에 걸리는 포켓몬입니다. 이미 독 상태라 {yo}의 {jo(st,'은','는') if st[-1]!=')' else st+'은'} 통하지 않습니다.",f"{a_} 때문에 독 상태에서 물리 기술의 위력이 2배가 됩니다."]; care.append("맹독구슬 피해가 턴마다 커집니다. 오래 끌면 불리합니다.")
        if ab=='포이즌힐': why+=[f"맹독구슬({po}%)로 이미 독 상태라 {yo}의 {st}은 통하지 않습니다.",f"{a_} 때문에 독 피해를 받는 대신 매 턴 HP를 회복합니다."]
        if ab=='매직가드': why.append(f"{a_}는 공격 기술이 아닌 피해를 받지 않습니다. {yo}의 {st}에 걸려도 매 턴 HP가 줄지 않습니다.")
        if ab=='매직가드' and '도깨비불' in st and not b.ph: why.append("특수 기술로 공격하므로 화상으로 공격이 떨어져도 상관없습니다.")
        if ab=='근성': why.append(f"{a_} 때문에 상태이상이 되면 공격이 1.5배가 됩니다. {yo}의 {st}{'이 오히려 도움이 됩니다.' if fi<30 else f'에 걸려도 손해가 적고, 화염구슬({fi}%)로 먼저 화상을 입었다면 아예 걸리지 않습니다.'}")
        if ab=='근성': care.append("상태이상의 매 턴 피해는 그대로 받습니다.")
        if ab=='이상한비늘': why.append(f"{a_} 때문에 상태이상이 되면 방어가 1.5배가 됩니다. "+(f"화염구슬({fi}%)로 이미 화상 상태라 {yo}의 {st}이 통하지 않습니다." if fi>=50 else f"{yo}의 {st}에 걸리면 물리 공격에 더 단단해집니다."))
        if ab=='황금몸': why.append(f"{a_}이라 상대의 변화 기술을 받지 않습니다. {yo}의 {st}이 통하지 않습니다.")
        if ab=='정화의소금': why.append(f"{a_}이라 상태이상에 걸리지 않습니다. {yo}의 {st}이 통하지 않습니다.")
        if ab=='매직미러': why.append(f"{head}{a_ if not mg else '특성 매직미러'}는 변화 기술을 튕겨 냅니다. {yo}의 {st}에 걸리지 않습니다.")
        if B[r].mega and not mg: care.append(f"메가진화하면 특성이 바뀌어 {jo(ab,'이','가')} 사라집니다.")
    if ab in('독폭주','포이즌힐') and '도깨비불' in z[1] or ab in('근성','이상한비늘') and orb(r,'かえんだま')>=50: care.append('구슬은 나온 턴이 끝날 때 발동합니다. 그 전에 다른 상태이상에 걸리면 효과를 보지 못합니다.')
    if mg and ab=='매직미러': care.append("메가진화하기 전에는 변화 기술에 그대로 걸립니다.")
    if mg and ab=='틀깨기': care.append("메가진화하기 전에는 틀깨기가 아닙니다.")
    old=swap(r,b)
    try: rep_=chips(r,j,B[j].forms[-1][1],B[j].forms[-1][2]); de=chips(j,r,b.forms[-1][1],b.forms[-1][2])
    finally: back(r,old)
    if ab=='틀깨기' and z[0]>=do*.9: do,mv=z[0],z[1]
    if mv: atk.append(f"{jo(mv,'은','는')} {yo}의 HP를 약 {pc(do)}% 깎습니다."+(" 한 번에 쓰러뜨릴 수 있습니다." if do>=1.05 else " 한 번에 쓰러뜨릴 때도 있습니다." if do>=.95 else " 두 번이면 쓰러집니다." if do>=.55 else ""))
    if hasatk(j) and b.spe<B[j].spe and ta>=.35: care.append(f"{yo}{'이' if has(yo) else '가'} 더 빨라 먼저 맞습니다. 가장 아픈 기술에 HP가 약 {pc(ta)}% 깎입니다.")
    elif ta>=.6: care.append(f"{yo}의 가장 아픈 기술에 HP가 약 {pc(ta)}% 깎입니다.")
    if sc<0: care.append("랭크업 없이 1대1로 붙으면 조금 불리합니다. 상대를 깎아 두거나 능력을 올린 뒤에 맡기세요.")
    if p<60 and not mg: care.append(f"채용률이 {p}%라 {jo(ab,'이','가')} 아닌 {me}도 많습니다.")
    o=dict(chips=de,why=why,rep=rep_,atk=atk,care=care); src=SRC.get((r,j)) or (BYAB.get(r) if ab in('틀깨기','독폭주') else None)
    if src: o['src']=src
    return o
if __name__=='__main__':
    o=cand(); see=list(map(int,sys.argv[1:]))
    if see:
        for j in see:
            print('##',j,NM(j))
            for c in sorted(o[j],key=lambda c:-c[5][0]): print('  ','O' if ok(j,c) else '.',c[0],NM(c[0]),c[1],c[3],'<-',c[4],'점수%.2f 줌%.2f %s 받음%.2f'%c[5])
        sys.exit()
    idx=json.load(open('data.json',encoding='utf-8')); jd=lambda x,f: json.dump(x,open(f,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); tot=0; kinds={}
    for d in idx:
        j=d['r']; seen=set(); L=[]
        for c in sorted(o[j],key=lambda c:((c[0],j) not in SRC,-c[5][0])):
            if ok(j,c) and c[0] not in seen: seen.add(c[0]); L.append(c)
        L=[c for c in L if c[0]<=TOP][:6]+[c for c in L if c[0]>TOP][:4]
        d['abil']=[{'r':c[0],'ab':c[1],**({'mg':1} if c[2] else {}),**({'rare':1} if c[0]>TOP and (c[0],j) not in SRC else {})} for c in L]; d['abil'].sort(key=lambda e:e.get('rare',0))
        cd=json.load(open(f'cards/{j}.json',encoding='utf-8')); cd['abil']={c[0]:card(j,c) for c in L}; jd(cd,f'cards/{j}.json'); tot+=len(L)
        for c in L: kinds[c[1]]=kinds.get(c[1],0)+1
    jd(idx,'data.json'); print(tot,'쌍',sum(1 for d in idx if d['abil']),'마리',kinds)
