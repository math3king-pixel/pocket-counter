import json,re,collections,statistics
from fin import *
from names import MVK,ABK,ITK,nk
import sw,press
def ko(m): return MVK[nk(m)]
def bat(w):
    w=re.sub(r'\([^)]*\)$','',w.strip()); w=re.sub(r'[^0-9A-Za-z가-힣]+$','',w); c=w[-1]
    if '가'<=c<='힣': return (ord(c)-0xAC00)%28
    if c.isdigit(): return {'0':21,'1':8,'3':16,'6':1,'7':8,'8':8}.get(c,0)
    return {'L':8,'M':16,'N':4,'R':8}.get(c.upper(),0)
def J(w,a,b): return a if bat(w) else b
def Jro(w): return '로' if bat(w) in (0,8) else '으로'
def mvp(j,p): return f"{ko(j)}({p:.0f}%)"
def fm(x): return {0:'무효',0.125:'⅛',0.25:'¼',0.5:'½',1:'1',2:'2',4:'4'}[x]
PRIO={'ふいうち','アクアジェット','かげうち','バレットパンチ','こおりのつぶて','マッハパンチ','しんくうは','でんこうせっか','しんそく','ねこだまし','であいがしら','みずしゅりけん','フェイント','グラススライダー'}
PHS={'つるぎのまい':'공격을','りゅうのまい':'공격과 스피드를','ビルドアップ':'공격과 방어를','とぐろをまく':'공격과 방어를','のろい':'공격과 방어를'}
SPS={'わるだくみ':'특공을','めいそう':'특공과 특방을','ちょうのまい':'특공·특방·스피드를'}
REC=['はねやすめ','じこさいせい','なまける','つきのひかり','あさのひざし','こうごうせい','ねがいごと','ねむる']
PIV=['とんぼがえり','ボルトチェンジ','クイックターン','すてゼリフ']
CHOICE=['こだわりスカーフ','こだわりハチマキ','こだわりメガネ']
ORB=['どくどくだま','かえんだま']
def am(a): return dict(N[a-1]['moves'])
def items(a): return dict(N[a-1]['items'])
def megarate(a): return sum(r for _,_,_,r in P[a]['megas'])
def isghost(a): return 'ゴースト' in P[a]['types']
def gog(a): return P[a]['ab']=='おうごんのからだ'
def orbed(a): return sum(items(a).get(i,0) for i in ORB)>=70
def physshare(a):
    dm=[m for m in P[a]['mv'] if m['c'] in 'PS']
    if not dm: return .5
    return sum(m['p'] for m in dm if m['c']=='P' or m['n']=='サイコショック')/sum(m['p'] for m in dm)
def offsetup(a):
    m=am(a); best=None
    for j,w in list(PHS.items())+list(SPS.items()):
        if j=='のろい' and isghost(a): continue
        if m.get(j,0)>=30 and (best is None or m[j]>best[1]): best=(j,m[j],w)
    return best
def defsetup(a):
    m=am(a)
    for j in ['てっぺき','ビルドアップ','コスモパワー','とぐろをまく','のろい']:
        if j=='のろい' and isghost(a): continue
        if m.get(j,0)>=30: return (j,m[j])
    return None
def trap(a):
    for n_,t,abl,r in P[a]['megas']:
        if r>=50 and 'かげふみ' in abl: return r
    return 0
def special(a):
    A=P[a]; out=[]
    for name,t,abl,rate in A['megas']:
        if rate<50: continue
        if t!=A['types']: out.append(f"거의 항상 메가진화({rate:.0f}%)해 {'·'.join(TK[x] for x in t)} 타입이 됩니다.")
        if 'スカイスキン' in abl: out.append(f"메가진화({rate:.0f}%)하면 특성 스카이스킨으로 이판사판태클 같은 노말 기술이 비행 타입이 됩니다.")
        if 'メガソーラー' in abl: out.append("메가진화하면 날씨와 상관없이 쾌청일 때처럼 기술을 써서, 웨더볼이 불꽃 타입이 됩니다.")
        if 'きもったま' in abl: out.append("메가진화하면 특성 배짱으로 노말·격투 기술이 고스트 타입에도 맞습니다.")
        if 'ちからもち' in abl: out.append(f"메가진화({rate:.0f}%)하면 특성 {ABK[nk('ちからもち')]}로 물리 기술의 위력이 2배가 됩니다.")
    for t,abl,r,mk in altmega(a): out.append(f"{A['k']}의 {r:.0f}%는 "+(f"{mk}{Jro(mk)} " if mk[-1:] in 'XYZ' and mk else "")+f"메가진화해 {tyname(t,abl)}이 됩니다.")
    for name,t,abl,rate in A['megas']:
        if rate>=50 and 'ひでり' in abl:
            mk=megako(a,name); head=f"{rate:.0f}%는 {mk}{Jro(mk)} 메가진화해" if mk[-1:] in 'XYZ' and mk else f"메가진화({rate:.0f}%)하면"
            out.append(head+f" 특성 {ABK[nk('ひでり')]}으로 날씨를 쾌청으로 바꿉니다. 불꽃 기술이 강해지고"+(" 솔라빔을 바로 씁니다." if dict(N[a-1]['moves']).get('ソーラービーム',0)>=20 else " 물 기술은 약해집니다."))
    if A['ab']=='フェアリースキン' or dict(N[a-1]['abilities']).get('フェアリースキン',0)>=70: out.append("특성 페어리스킨으로 하이퍼보이스 같은 노말 기술이 페어리 타입이 됩니다.")
    if am(a).get('フリーズドライ',0)>=10: out.append("프리즈드라이는 얼음 기술이지만 물 타입에도 2배로 들어갑니다.")
    if A['ab']=='あめふらし' and WB.get(a)=='みず': out.append(f"특성 {ABK[nk('あめふらし')]}로 비를 내려 웨더볼이 물 타입이 됩니다.")
    return out
ABNOTE={'さめはだ':"접촉 기술로 때리면 특성 까칠한피부 때문에 때린 쪽도 피해를 입습니다.",
 'マルチスケイル':"HP가 가득일 때는 특성 멀티스케일로 받는 피해가 절반입니다. 스텔스록이나 약한 공격으로 먼저 HP를 깎아 두면 쓰러뜨리기 쉬워집니다.",
 'ばけのかわ':"특성 탈로 처음 맞는 공격 한 번을 거의 피해 없이 넘깁니다. 그 틈에 칼춤을 쓰는 일이 많습니다.",
 'さいせいりょく':"교체로 물러날 때마다 특성 재생력으로 HP를 회복합니다. 조금씩 깎는 것으로는 쓰러뜨리기 어렵습니다.",
 'てんねん':"특성 천진이라 이쪽이 능력을 올려도 무시합니다. 랭크업으로 밀어붙이는 방법은 통하지 않습니다.",
 'おうごんのからだ':"특성 황금몸이라 하품·맹독·도발 같은 변화 기술이 통하지 않습니다.",
 'ききかいひ':"HP가 절반 아래로 내려가면 특성 위기회피로 교체되어 나갑니다.",
 'いたずらごころ':"특성 짓궂은마음으로 변화 기술을 먼저 씁니다. 악 타입에게는 그 변화 기술이 통하지 않습니다.",
 'かちき':"능력이 내려가면 특성 승기로 특공이 2단계 오릅니다. 위협을 가진 포켓몬을 내보내면 오히려 손해입니다.",
 'バトルスイッチ':"공격할 때는 내구가 낮은 블레이드폼이 되고, 킹실드를 쓰면 단단한 실드폼으로 돌아갑니다.",
 'マイティチェンジ':"한 번 교체로 물러나면 능력치가 크게 오른 마이티폼이 됩니다. 여기서는 마이티폼을 기준으로 계산했습니다.",
 'かわりもの':"나오자마자 특성 괴짜로 앞에 있는 상대로 변신합니다.",
 'かそく':"특성 가속으로 턴이 끝날 때마다 스피드가 오릅니다.",
 'がんじょう':"HP가 가득일 때는 특성 옹골참으로 어떤 공격도 한 번 버팁니다.",
 'ひでり':"나오면서 특성 가뭄으로 날씨를 쾌청으로 바꿉니다. 불꽃 기술이 강해집니다.",
 'あめふらし':"나오면서 특성 잔비로 비를 내립니다. 물 기술이 강해집니다.",
 'ゆきふらし':"나오면서 특성 눈퍼뜨리기로 눈을 내립니다. 얼음 타입의 방어가 1.5배가 됩니다.",
 'ファーコート':"특성 퍼코트로 방어가 2배입니다. 물리 공격보다 특수 공격으로 상대하세요.",
 'マジックガード':"특성 매직가드라 스텔스록·독·화상 같은 간접 피해를 받지 않습니다.",
 'マジックミラー':"특성 매직미러로 하품·맹독 같은 변화 기술을 되돌려 보냅니다.",
 'ノーガード':"특성 노가드라 서로의 기술이 반드시 맞습니다.",
 'あまのじゃく':"특성 심술꾸러기라 능력이 내려갈 기술을 쓰면 오히려 올라갑니다.",
 'イリュージョン':"특성 일루전으로 뒤에 있는 아군의 모습으로 나타나 속입니다.",
 'ようりょくそ':"쾌청일 때는 특성 엽록소로 스피드가 2배가 됩니다.",
 'ちからもち':"특성 천하장사로 물리 기술의 위력이 2배입니다.",
 'ヨガパワー':"특성 순수한힘으로 물리 기술의 위력이 2배입니다.",
 'てきおうりょく':"특성 적응력으로 자기 타입 기술이 더 강하게 들어갑니다.",
 'テクニシャン':"특성 테크니션으로 위력 60 이하 기술이 1.5배가 됩니다.",
 'まけんき':"능력이 내려가면 특성 오기로 공격이 2단계 오릅니다. 위협을 가진 포켓몬을 내보내면 오히려 손해입니다.",
 'かたやぶり':"특성 틀깨기라 부유·저수처럼 기술을 막는 특성을 무시하고 때립니다.",
 'すなおこし':"나오면서 모래바람을 일으켜 바위·땅·강철 타입이 아닌 상대의 HP를 매 턴 깎습니다."}
def abnotes(a):
    ab=P[a]['ab']; out=[]
    if ab=='いかく':
        out.append("나올 때 특성 위협으로 상대의 공격을 한 단계 낮춥니다."+(f" 메가진화({megarate(a):.0f}%)한 뒤에는 특성이 바뀌어 다시 나와도 발동하지 않으니, 메가진화 전인지 확인하세요." if lostab(a) else " 교체로 다시 나올 때마다 발동합니다."))
    elif ab=='ポイズンヒール' and orbed(a): out.append("맹독구슬로 스스로 독에 걸린 뒤 특성 포이즌힐로 매 턴 HP를 회복합니다. 다른 상태이상에는 걸리지 않습니다.")
    elif ab in ABNOTE: out.append(ABNOTE[ab]+(" 메가진화한 뒤에는 이 특성이 사라집니다." if lostab(a) else ""))
    return out
def plan(a):
    A=P[a]; m=am(a); nm=A['k']; p=lambda j:m.get(j,0)
    dm=[x for x in A['mv'] if x['c'] in 'PS' and x['p']>=10][:3]
    if not dm: return [f"{nm}{J(nm,'은','는')} 공격 기술 없이 변신으로 상대의 모습과 기술을 그대로 베낍니다.","무엇으로 변하느냐에 따라 상성이 달라져 기술로 카운터를 계산하지 않았습니다. 실전 기록이 있는 상대만 보여 줍니다."]
    lead=(f"{nm}의 공격 기술은 대부분 {mvp(dm[0]['n'],dm[0]['p'])}입니다." if len(dm)==1 else f"{nm}{J(nm,'은','는')} "+', '.join(mvp(x['n'],x['p']) for x in dm)+J(ko(dm[-1]['n']),'을','를')+" 가장 많이 씁니다.")
    s=abnotes(a)+special(a)
    ibp=p('てっぺき')>=30 and p('ボディプレス')>=30
    if ibp: s.append(f"{mvp('てっぺき',p('てっぺき'))}으로 방어를 올리고, 올린 방어로 피해를 계산하는 {mvp('ボディプレス',p('ボディプレス'))}로 공격합니다.")
    o=offsetup(a)
    if o and not (ibp and o[0] in('ビルドアップ','のろい')): s.append(f"{mvp(o[0],o[1])}{Jro(ko(o[0]))} {o[2]} 올린 뒤 한꺼번에 밀어붙이는 "+("형태가 많습니다." if o[1]>=50 else "형태도 자주 보입니다."))
    if p('あくび')>=30: s.append(f"{mvp('あくび',p('あくび'))}으로 상대를 졸리게 만들어 교체를 강요합니다.")
    if p('どくどく')>=30: s.append(f"{mvp('どくどく',p('どくどく'))}을 걸어 두고 버티면서 HP를 깎습니다.")
    if p('おにび')>=30: s.append(f"{mvp('おにび',p('おにび'))}로 화상을 입혀 상대의 물리 공격을 약하게 만듭니다.")
    if p('やどりぎのタネ')>=30: s.append(f"{mvp('やどりぎのタネ',p('やどりぎのタネ'))}로 매 턴 HP를 빼앗습니다.")
    if p('ミラーコート')>=40: s.append(f"{mvp('ミラーコート',p('ミラーコート'))}로 특수 공격을 두 배로 되돌려 줍니다.")
    if trap(a): s.append(f"메가진화({trap(a):.0f}%)하면 특성 그림자밟기로 상대가 교체하지 못하게 합니다.")
    if p('みちづれ')>=30: s.append(f"{mvp('みちづれ',p('みちづれ'))}로 자신이 쓰러질 때 상대도 함께 쓰러뜨립니다.")
    if p('だいばくはつ')>=30: s.append(f"{mvp('だいばくはつ',p('だいばくはつ'))}로 자신을 희생해 큰 피해를 줍니다.")
    ch=sum(items(a).get(i,0) for i in CHOICE)
    if p('トリック')>=40 and ch>=40: s.append(f"{mvp('トリック',p('トリック'))}으로 구애 도구를 상대에게 떠넘깁니다.")
    if p('アンコール')>=50: s.append(f"{mvp('アンコール',p('アンコール'))}로 변화 기술을 쓴 상대를 그 기술에 묶습니다.")
    if ch>=50: s.append(f"구애 도구({ch:.0f}%)를 들어 한 번 고른 기술만 계속 쓰는 경우가 많습니다.")
    pv=max(PIV,key=p)
    if p(pv)>=40:
        s.append(f"{mvp(pv,p(pv))}로 상대의 공격과 특공을 낮추고 빠져나갑니다." if pv=='すてゼリフ' else f"불리한 상대가 나오면 {mvp(pv,p(pv))}{Jro(ko(pv))} 빠져나갑니다.")
    rc=max(REC,key=p)
    if p(rc)>=40: s.append(f"{mvp(rc,p(rc))}{Jro(ko(rc))} 회복하며 오래 버팁니다.")
    if p('ステルスロック')>=40: s.append(f"{mvp('ステルスロック',p('ステルスロック'))}을 깔아 상대가 교체할 때마다 피해를 줍니다.")
    sc_=[j for j in ['オーロラベール','リフレクター','ひかりのかべ'] if p(j)>=40]
    if sc_: s.append(' · '.join(mvp(j,p(j)) for j in sc_[:2])+f"{Jro(ko(sc_[:2][-1]))} 아군이 받는 피해를 줄입니다.")
    pr=[x for x in A['mv'] if x['n'] in PRIO and x['p']>=50]
    if pr: s.append(f"{mvp(pr[0]['n'],pr[0]['p'])} 같은 선공 기술로 빠른 상대도 마무리합니다.")
    return [lead]+s[:6]
def lostab(D):
    ab=P[D]['ab']
    return bool(ab) and any(r>=30 and ab not in abl for _,_,abl,r in P[D]['megas'])
def altmega(a):
    A=P[a]
    return [(t,abl,r,megako(a,n)) for n,t,abl,r in A['megas'] if 30<=r<50 and t!=A['types']]
def megako(a,jp):
    sfx=nk(jp)[-1]; k=re.sub(r'\(.*\)|[♂♀]','',P[a]['k'])
    return '' if ' ' in k else '메가'+k+(sfx if sfx in 'XYZ' else '')
def tyname(t,abl):
    s='·'.join(TK[x] for x in t)+' 타입'
    eff=[x for x in abl if x in ABEFF]
    return s+(f"(특성 {ABK[nk(eff[0])]})" if eff else '')
def bform(a):
    A=P[a]; types,ab,note=A['types'],A['ab'],''
    for name,t,abl,rate in A['megas']:
        if rate>=50:
            ab=abl[0] if abl and abl[0] in ABEFF else None
            if t!=A['types']: note='·'.join(TK[x] for x in t)
            types=t
    return types,ab,note
def chips_def(a,D):
    return [[ko(m['n']),TK[m['t']],fm(mult(a,m,P[D]['types'],P[D]['ab'])),round(m['p'])] for m in P[a]['mv'] if m['c'] in 'PS' and m['p']>=10][:6]
def defense(a,D,e,face=False):
    A,Dd=P[a],P[D]; m=am(a); an,dn=A['k'],Dd['k']; out=[]; w=physshare(a)
    dm=[x for x in A['mv'] if x['c'] in 'PS' and x['p']>=10][:6]
    mus=[mult(a,x,Dd['types'],Dd['ab']) for x in dm]
    n=len(dm); k=sum(u<=.5 for u in mus); se=any(u>=2 for u in mus)
    if face:
        out.append(f"교체로 받아내기는 어렵지만 대면은 강합니다. 실전 기록에서 {an}{J(an,'을','를')} 유독 많이 쓰러뜨렸습니다.")
        if megarate(a)<30 and megarate(D)<30:
            ds,as_=Dd['stats'][5],A['stats'][5]
            if ds>as_:
                t=f"스피드 종족값이 {ds}{Jro(str(ds))} {an}({as_})보다 높아 먼저 공격합니다."
                sf=items(a).get('こだわりスカーフ',0)
                if sf>=10: t+=f" 구애스카프를 든 {an}({sf:.0f}%)에게는 순서가 뒤집힙니다."
                out.append(t)
    else:
        if n==1 and k==1: out.append(f"{an}의 주력 공격 기술 {ko(dm[0]['n'])}{J(ko(dm[0]['n']),'을','를')} 반감 이하로 받습니다.")
        elif n and k==n: out.append(f"{an}{J(an,'이','가')} 자주 쓰는 공격 기술 {n}개를 모두 반감 이하로 받습니다.")
        elif k and not se: out.append(f"{an}{J(an,'이','가')} 자주 쓰는 공격 기술 {n}개 중 {k}개를 반감 이하로 받고, 나머지도 1배입니다.")
        elif k: out.append(f"{an}{J(an,'이','가')} 자주 쓰는 공격 기술 {n}개 중 {k}개를 반감 이하로 받습니다.")
        else: out.append("약점을 찔리는 기술은 없지만 반감하는 기술도 없습니다. 높은 내구로 버티는 방식입니다.")
    imm=[x for x,u in zip(dm,mus) if u==0]
    if imm:
        ab=Dd['ab']; byab=[x for x in imm if ab in ABEFF and ABEFF[ab].get(x['t'])==0]
        ty=[x for x in imm if x not in byab]
        if ty: out.append(', '.join(ko(x['n']) for x in ty)+J(ko(ty[-1]['n']),'은','는')+" 타입 상성으로 아예 통하지 않습니다.")
        if byab: out.append(f"특성 {ABK[nk(ab)]} 덕분에 "+', '.join(ko(x['n']) for x in byab)+J(ko(byab[-1]['n']),'이','가')+" 통하지 않습니다."+(" 단, 메가진화한 뒤에는 특성이 바뀌어 이 효과가 사라집니다." if lostab(D) else ""))
    ab=Dd['ab']
    half=[t for t,v in ABEFF.get(ab,{}).items() if v==.5 and a not in MOLD and any(x['t']==t for x in dm)]
    if half: out.append(f"특성 {ABK[nk(ab)]}{Jro(ABK[nk(ab)])} "+'·'.join(TK[t] for t in ABEFF[ab] if ABEFF[ab][t]==.5)+" 기술의 피해가 절반이 됩니다.")
    if ab=='ファーコート' and w>=.5 and not face: out.append("특성 퍼코트로 방어가 2배라 물리 공격에 아주 단단합니다.")
    if not face:
        aab=dict(N[a-1]['abilities']); blk=sum(aab.get(j,0) for j in ['クリアボディ','せいしんりょく','ミラーアーマー','マイペース','どんかん','きもったま','かいりきバサミ'])>=40 or aab.get('まけんき',0)>=20 or aab.get('かちき',0)>=20 or any('きもったま' in abl and r>=50 for _,_,abl,r in A['megas'])
        if ab=='いかく' and w>=.6 and not blk: out.append("나오면서 특성 위협으로 상대의 공격을 한 단계 낮춥니다."+(" 단, 이미 메가진화한 뒤라면 특성이 바뀌어 발동하지 않습니다." if lostab(D) else ""))
        o=offsetup(a)
        if ab=='てんねん' and o: out.append(f"특성 천진이라 상대가 {mvp(o[0],o[1])}{Jro(ko(o[0]))} 능력을 올려도 무시합니다."+(f" 단, 메가진화({megarate(D):.0f}%)한 뒤에는 특성이 바뀌어 무시하지 못합니다." if lostab(D) else ""))
        if ab=='ばけのかわ': out.append("특성 탈 덕분에 처음 맞는 공격 한 번은 거의 피해 없이 넘깁니다.")
        if ab=='マルチスケイル': out.append("HP가 가득일 때는 특성 멀티스케일로 받는 피해가 절반이 됩니다.")
        if ab=='さいせいりょく': out.append("물러날 때마다 특성 재생력으로 HP를 회복해 여러 번 받아낼 수 있습니다.")
        stt=[j for j in ['あくび','どくどく','おにび','やどりぎのタネ','ちょうはつ','アンコール','トリック'] if m.get(j,0)>=30]
        if gog(D) and stt: out.append(f"특성 황금몸이라 {mvp(stt[0],m[stt[0]])} 같은 변화 기술이 통하지 않습니다.")
        elif not gog(D):
            if m.get('どくどく',0)>=30 and (set(Dd['types'])&{'はがね','どく'}): out.append(f"{'강철' if 'はがね' in Dd['types'] else '독'} 타입이라 {mvp('どくどく',m['どくどく'])}에도 걸리지 않습니다.")
            if m.get('おにび',0)>=30 and 'ほのお' in Dd['types']: out.append(f"불꽃 타입이라 {mvp('おにび',m['おにび'])}로 화상을 입지 않습니다.")
            if m.get('やどりぎのタネ',0)>=30 and 'くさ' in Dd['types']: out.append(f"풀 타입이라 {mvp('やどりぎのタネ',m['やどりぎのタネ'])}가 통하지 않습니다.")
        if e and e['rb']>=1.25:
            hp,_,df,_,sd,_=Dd['stats']
            out.append(f"종족값(HP {hp}·방어 {df})이 높아 물리 공격을 잘 버팁니다." if w>=.6 else f"종족값(HP {hp}·특방 {sd})이 높아 특수 공격을 잘 버팁니다." if w<=.4 else f"종족값(HP {hp}·방어 {df}·특방 {sd})이 높아 잘 버팁니다.")
        mt=[t for _,t,_,r in Dd['megas'] if r>=30 and t!=Dd['types']]
        if mt and not (e and e['se']): out.append(f"메가진화하면 {'·'.join(TK[x] for x in mt[0])} 타입으로 바뀌지만, 그 모습에서도 자주 쓰는 기술에 약점을 찔리지 않습니다.")
        elif mt: out.append(f"메가진화하면 {'·'.join(TK[x] for x in mt[0])} 타입으로 바뀝니다. 주의할 기술은 두 모습 가운데 불리한 쪽을 기준으로 적었습니다.")
        if e and e['rec']=='✓': out.append(f"실전 기록에서도 {an}{J(an,'을','를')} 유독 많이 쓰러뜨린 상대입니다.")
    return out
def reply(D,a):
    types,ab,note=bform(a)
    return [(m,mult(D,m,types,ab)) for m in P[D]['mv'] if m['c'] in 'PS'],note
def attack(a,D,e):
    A,Dd=P[a],P[D]; an,dn=A['k'],Dd['k']; md=am(D); ma=am(a); out=[]
    rp,note=reply(D,a); cand=[x for x in rp if x[0]['p']>=10]
    chips=[[ko(m['n']),TK[m['t']],fm(u),round(m['p'])] for m,u in cand][:6]
    se=sorted([x for x in cand if x[1]>=2],key=lambda x:(-x[1],-x[0]['p']))[:2]
    if len(se)==2 and se[0][1]==se[1][1]: out.append(f"{mvp(se[0][0]['n'],se[0][0]['p'])}{J(ko(se[0][0]['n']),'과','와')} {mvp(se[1][0]['n'],se[1][0]['p'])}{J(ko(se[1][0]['n']),'이','가')} {fm(se[0][1])}배로 들어갑니다.")
    elif len(se)==2: out.append(f"{mvp(se[0][0]['n'],se[0][0]['p'])}{J(ko(se[0][0]['n']),'은','는')} {fm(se[0][1])}배, {mvp(se[1][0]['n'],se[1][0]['p'])}{J(ko(se[1][0]['n']),'은','는')} {fm(se[1][1])}배로 들어갑니다.")
    elif se: out.append(f"{mvp(se[0][0]['n'],se[0][0]['p'])}{J(ko(se[0][0]['n']),'이','가')} {fm(se[0][1])}배로 들어갑니다.")
    else:
        ne=[x for x in cand if x[1]>=1 and x[0]['p']>=20 and x[0]['n'] not in PRIO] or [x for x in cand if x[1]>=1 and x[0]['p']>=20]
        if ne: out.append(f"약점을 찌르는 기술은 없지만 {mvp(ne[0][0]['n'],ne[0][0]['p'])}{Jro(ko(ne[0][0]['n']))} 1배 타격을 줄 수 있습니다.")
        else: out.append("공격으로 밀어내기는 어렵습니다. 받아낸 뒤 유리한 아군으로 이어 가는 역할입니다.")
    if note: out.append(f"배율은 메가진화한 {an}({note} 타입) 기준입니다.")
    for t,abl,r,mk in altmega(a): out.append(f"{an}의 {r:.0f}%는 메가진화해 {tyname(t,abl)}이 됩니다. 그때는 위 배율이 달라집니다.")
    notes=[]; ds=defsetup(a); os_=offsetup(a); g_=gog(a)
    def has(j,th): return md.get(j,0)>=th
    if ds:
        if has('せいなるつるぎ',10): notes.append(f"{mvp('せいなるつるぎ',md['せいなるつるぎ'])}은 상대가 {ko(ds[0])}{Jro(ko(ds[0]))} 올린 방어를 무시하고 피해를 줍니다.")
        elif has('トリックフラワー',10): notes.append(f"{mvp('トリックフラワー',md['トリックフラワー'])}는 반드시 급소에 맞아 상대가 올린 방어를 무시합니다.")
        elif Dd['ab']=='てんねん': notes.append("메가진화 전에는 특성 천진으로 상대가 올린 방어를 무시하고 때립니다." if lostab(D) else "특성 천진이라 상대가 올린 방어도 무시하고 때립니다.")
    if megarate(a)<50:
        df,sd=A['stats'][2],A['stats'][4]
        phys=lambda x:(x['c']=='P' or x['n']=='サイコショック') and x['n']!='ボディプレス'
        if df-sd>=15:
            sp=sorted([x for x in cand if x[1]>=1 and x[0]['p']>=15 and x[0]['c']=='S' and x[0]['n']!='サイコショック'],key=lambda x:(-x[1],-x[0]['p']))
            if sp:
                nm_=ko(sp[0][0]['n']); told=se and any(x[0]['n']==sp[0][0]['n'] for x in se)
                notes.append(f"{nm_}{J(nm_,'은','는')} 특수 기술이라 방어({df})보다 낮은 특방({sd})을 찌릅니다." if told else f"특수 기술 {mvp(sp[0][0]['n'],sp[0][0]['p'])}{Jro(nm_)} 방어({df})보다 낮은 특방({sd})을 노릴 수 있습니다.")
        elif sd-df>=15:
            ph=sorted([x for x in cand if x[1]>=1 and x[0]['p']>=15 and phys(x[0])],key=lambda x:(-x[1],-x[0]['p']))
            if ph:
                nm_=ko(ph[0][0]['n']); told=se and any(x[0]['n']==ph[0][0]['n'] for x in se)
                notes.append(f"{nm_}{J(nm_,'은','는')} 물리 기술이라 특방({sd})보다 낮은 방어({df})를 찌릅니다." if told else f"물리 기술 {mvp(ph[0][0]['n'],ph[0][0]['p'])}{Jro(nm_)} 특방({sd})보다 낮은 방어({df})를 노릴 수 있습니다.")
    if e is not None:
        od=None
        for j,w_ in list(PHS.items())+list(SPS.items()):
            if j=='のろい' and isghost(D): continue
            if md.get(j,0)>=20 and (od is None or md[j]>od[1]): od=(j,md[j],w_)
        bp=[u for m_,u in rp if m_['n']=='ボディプレス']
        if has('てっぺき',30) and has('ボディプレス',30) and bp and bp[0]>=1: notes.append(f"{mvp('てっぺき',md['てっぺき'])}으로 방어를 올린 뒤 {mvp('ボディプレス',md['ボディプレス'])}로 반격할 수 있습니다.")
        elif od: notes.append((f"상대가 할 수 있는 일이 적어 교체가 예상될 때 " if e['E']<=.6 else "받아낸 뒤 ")+f"{mvp(od[0],od[1])}{Jro(ko(od[0]))} {od[2]} 올릴 수 있습니다.")
    if not g_ and not orbed(a):
        if has('おにび',30) and physshare(a)>=.6 and 'ほのお' not in A['types']: notes.append(f"{mvp('おにび',md['おにび'])}로 화상을 입히면 상대의 물리 공격 피해가 절반이 됩니다.")
        if has('どくどく',30) and not (set(A['types'])&{'はがね','どく'}): notes.append(f"{mvp('どくどく',md['どくどく'])}을 걸어 오래 버티는 상대의 HP를 깎을 수 있습니다.")
        if has('あくび',30): notes.append(f"{mvp('あくび',md['あくび'])}으로 상대의 교체를 유도할 수 있습니다.")
        if has('やどりぎのタネ',30) and 'くさ' not in A['types']: notes.append(f"{mvp('やどりぎのタネ',md['やどりぎのタネ'])}로 매 턴 HP를 빼앗을 수 있습니다.")
    if (ds or os_):
        if not g_:
            ph=max(['ふきとばし','ほえる'],key=lambda j:md.get(j,0))
            if has(ph,20): notes.append(f"{mvp(ph,md[ph])}로 상대를 강제로 교체시켜 올린 능력을 지울 수 있습니다.")
        if has('くろいきり',20): notes.append(f"{mvp('くろいきり',md['くろいきり'])}로 상대가 올린 능력을 원래대로 되돌릴 수 있습니다.")
    if not g_:
        rcv=max(ma.get(j,0) for j in REC)
        if has('ちょうはつ',20) and (rcv>=40 or ds or os_ or any(ma.get(j,0)>=30 for j in ['あくび','どくどく','おにび'])): notes.append(f"{mvp('ちょうはつ',md['ちょうはつ'])}로 상대의 변화 기술을 막을 수 있습니다.")
        if has('アンコール',30) and (ds or os_ or any(ma.get(j,0)>=30 for j in ['まもる','みがわり','キングシールド'])): notes.append(f"{mvp('アンコール',md['アンコール'])}로 변화 기술을 쓴 상대를 그 기술에 묶을 수 있습니다.")
    if has('はたきおとす',40) and megarate(a)<70: notes.append(f"{mvp('はたきおとす',md['はたきおとす'])}로 상대의 도구를 떨어뜨릴 수 있습니다.")
    pro=[j for j in ['へんげんじざい','リベロ'] if dict(N[a-1]['abilities']).get(j,0)>=70]
    tail=[f"{an}{J(an,'은','는')} 특성 {ABK[nk(pro[0])]}로 처음 쓴 기술의 타입으로 바뀌므로, 그 뒤에는 배율이 달라질 수 있습니다."] if pro else []
    return chips,out+notes[:4]+tail
def caution(a,D,e,face=False):
    A,Dd=P[a],P[D]; an=A['k']; m=am(a); out=[]; g_=gog(D)
    bykey=collections.defaultdict(list)
    for x in A['mv']:
        if x['c'] in 'PS': bykey[x['t']].append(x)
    if face:
        hit=[]
        for x in A['mv']:
            if x['c'] in 'PS' and x['p']>=10:
                u=mult(a,x,Dd['types'],Dd['ab'])
                if u>=2: hit.append((x,u))
        for x,u in hit[:2]: out.append(f"{mvp(x['n'],x['p'])}에는 {fm(u)}배로 맞습니다. 교체로 내보내면 위험합니다.")
        if not hit: out.append("메가진화 전에는 내구가 낮아 교체로 내보내기는 어렵습니다." if megarate(D)>=50 else "받는 피해가 큰 편이라 교체로 여러 번 내보내기는 어렵습니다.")
    else:
        for p_,k_,mu in e['se']:
            if k_=='OHKO':
                x=[y for y in A['mv'] if y['c']=='O'][0]; out.append(f"일격기 {mvp(x['n'],x['p'])}{J(ko(x['n']),'은','는')} 맞으면 한 번에 쓰러집니다.")
            else:
                xs=[y for y in bykey[k_.rstrip('*')] if y['p']>=10]
                x=max(xs,key=lambda y:y['p']); bm=mult(a,x,Dd['types'],Dd['ab'])
                out.append((f"메가진화한 뒤에는 {an} 일부가 채용한 {mvp(x['n'],x['p'])}에 {fm(mu)}배로 맞습니다." if bm<mu and bm<2 else f"메가진화한 뒤에는 {an} 일부가 채용한 {mvp(x['n'],x['p'])}의 배율이 {fm(mu)}배까지 올라갑니다.") if bm<mu else f"{an} 일부가 채용한 {mvp(x['n'],x['p'])}에는 {fm(mu)}배로 맞습니다.")
    if not g_:
        if m.get('あくび',0)>=30: out.append(f"{mvp('あくび',m['あくび'])}을 맞으면 다음 턴에 잠듭니다. 한 번 더 교체할 준비를 하세요.")
        if m.get('どくどく',0)>=30 and not (set(Dd['types'])&{'はがね','どく'}): out.append(f"{mvp('どくどく',m['どくどく'])}에 걸리면 오래 버티기 어렵습니다.")
        if m.get('おにび',0)>=30 and 'ほのお' not in Dd['types'] and physshare(D)>=.6: out.append(f"{mvp('おにび',m['おにび'])}로 화상을 입으면 물리 공격이 약해집니다.")
        if m.get('やどりぎのタネ',0)>=30 and 'くさ' not in Dd['types']: out.append(f"{mvp('やどりぎのタネ',m['やどりぎのタネ'])}에 주의하세요. 교체하면 풀립니다.")
        if m.get('トリック',0)>=40 and megarate(D)<70 and sum(items(a).get(i,0) for i in CHOICE)>=40: out.append(f"{mvp('トリック',m['トリック'])}으로 구애 도구를 떠안을 수 있습니다.")
    dab=dict(N[D-1]['abilities']); dblk=sum(dab.get(j,0) for j in ['クリアボディ','せいしんりょく','ミラーアーマー','マイペース','どんかん','きもったま','かいりきバサミ','まけんき','かちき','あまのじゃく'])>=70
    if A['ab']=='いかく' and physshare(D)>=.6 and not dblk: out.insert(0,f"{an}{J(an,'이','가')} 나중에 나오면 위협으로 {Dd['k']}의 공격이 한 단계 내려가 물리 기술의 화력이 줄어듭니다."+(" 메가진화 전에만 해당합니다." if lostab(a) else ""))
    elif A['ab']=='いかく' and dab.get('かちき',0)+dab.get('まけんき',0)>=70: out.insert(0,f"{an}의 위협을 받으면 오히려 특성 덕분에 능력이 오릅니다.")
    if m.get('はたきおとす',0)>=40 and megarate(D)<70: out.append(f"{mvp('はたきおとす',m['はたきおとす'])}에 도구를 잃을 수 있습니다.")
    if trap(a) and 'ゴースト' not in Dd['types']: out.append(f"메가진화한 {an} 앞에서는 교체할 수 없습니다.")
    o=offsetup(a)
    if o and not face and (Dd['ab']!='てんねん' or lostab(D)) and max(am(D).get(j,0) for j in ['ふきとばし','ほえる','くろいきり'])<20:
        top=[x for x in A['mv'] if x['c'] in 'PS'][:2]
        if max(mult(a,x,Dd['types'],Dd['ab']) for x in top)>=1: out.append(f"{mvp(o[0],o[1])}{J(ko(o[0]),'을','를')} 여러 번 쓰게 두면 1배로 받는 기술도 위험해집니다.")
    if m.get('みちづれ',0)>=30: out.append(f"{mvp('みちづれ',m['みちづれ'])}가 있어 쓰러뜨릴 때 함께 쓰러질 수 있습니다.")
    dmv=[x for x in Dd['mv'] if x['c'] in 'PS']
    if m.get('ミラーコート',0)>=40 and dmv and sum(x['p'] for x in dmv if x['c']=='S')/sum(x['p'] for x in dmv)>=.5: out.append(f"{mvp('ミラーコート',m['ミラーコート'])}가 있어 특수 공격은 두 배로 돌아올 수 있습니다.")
    return out[:4]
def press_text(a,D,hit):
    """압박형 대면 카운터의 설명 (이유, 반격 첫 문장, 추가 주의점)"""
    dmg,m=hit; A,Dd=P[a],P[D]; an=A['k']
    fd,fa=press.forms(D),press.forms(a); ds,as_=fd[-1][0][5],max(f[0][5] for f in fa)
    why=[f"대면에서 먼저 움직여 약점을 찌릅니다. 실전 기록이 아니라 스피드와 기술 화력을 따져 뽑았습니다."]
    t=("메가진화하면 " if len(fd)>1 and ds!=Dd['stats'][5] else "")+f"스피드 종족값이 {ds}{Jro(str(ds))} "+("메가진화한 " if as_!=A['stats'][5] else "")+f"{an}({as_})보다 높아 먼저 공격합니다."
    sf=items(a).get('こだわりスカーフ',0)
    if sf>=10: t+=f" 구애스카프를 든 {an}({sf:.0f}%)에게는 순서가 뒤집힐 수 있습니다."
    why.append(t)
    n=ko(m['n']); est=("메가진화한 모습으로 " if len(fd)>1 else "")+"공격에 최대로 투자하고 상대는 내구에 투자하지 않았을 때의 어림값"
    sun="메가진화로 쾌청일 때처럼 바로 쏘는 " if m['n']=='ソーラービーム' else ""
    if A['ab']=='ばけのかわ': atk=f"특성 탈이 벗겨진 뒤에는 {n}{Jro(n)} HP를 크게 깎습니다."
    elif dmg>=1: atk=f"{sun}{n} 한 번으로 쓰러뜨릴 수 있는 화력입니다({est})."
    else: atk=f"{sun}{n} 한 번에 HP를 약 {round(dmg*20)*5}% 깎아, 두 번이면 쓰러뜨릴 수 있습니다({est})."
    care=[]
    pr=[x for x in A['mv'] if x['n'] in PRIO and x['n'] not in('ねこだまし','であいがしら') and x['p']>=30 and mult(a,x,fd[-1][1],fd[-1][2])>0]
    if pr: care.append(f"{mvp(pr[0]['n'],pr[0]['p'])}{J(ko(pr[0]['n']),'은','는')} 선공 기술이라 스피드가 느려도 먼저 맞을 수 있습니다.")
    return why,atk,care
def off(a):
    o=OLD[a-1]; L=sorted(((g[a,D]-mean[D],g[a,D],D) for D in mean if D!=a and (a,D) in g),reverse=True)
    c=[D for s,r,D in L if s>=3 and r>=2 and ON[D-1] in o['beaten_by']][:3]
    f=[D for s,r,D in L[::-1] if s<=-3 and r<=-2 and ON[D-1] in o['beat']][:2]
    return c,f
MONO={'라티오스':'라티오','라티아스':'라티아','레지에레키':'레키','레지스틸':'스틸'}
def mono(r):
    k=re.sub(r'\(.*\)|[♂♀]','',P[r]['k']).strip(); parts=k.split(' ')
    tag=''
    if len(parts)>1: tag={'알로라':'알로라','히스이':'히스이','가라르':'가라르','팔데아':'팔데아','영원의':'영원','유대변화':'유대'}[parts[0]]
    return MONO.get(P[r]['k'],parts[-1][:2]),tag
ITN={'たべのこし':"매 턴 HP를 조금씩 회복합니다. 오래 버티는 형태입니다.",
'きあいのタスキ':"HP가 가득이면 어떤 공격도 한 번은 버팁니다. 스텔스록이나 연속 기술로 먼저 깨 두면 좋습니다.",
'とつげきチョッキ':"특방이 1.5배가 되는 대신 변화 기술을 못 씁니다. 특수 공격으로는 잘 안 쓰러집니다.",
'こだわりスカーフ':"스피드가 1.5배가 되어 느려 보여도 먼저 움직입니다. 한 번 고른 기술만 계속 씁니다.",
'こだわりメガネ':"특수 기술의 화력이 1.5배입니다. 한 번 고른 기술만 계속 쓰니 받아낸 뒤 교체를 유도할 수 있습니다.",
'こだわりハチマキ':"물리 기술의 화력이 1.5배입니다. 한 번 고른 기술만 계속 쓰니 받아낸 뒤 교체를 유도할 수 있습니다.",
'オボンのみ':"HP가 절반 아래로 내려가면 한 번 회복합니다. 계산보다 한 대 더 버팁니다.",
'ゴツゴツメット':"접촉 기술로 때리면 때린 쪽이 피해를 입습니다. 방어에 투자한 물리 받이인 경우가 많습니다.",
'いのちのたま':"기술 위력이 1.3배가 되는 대신 공격할 때마다 HP가 줄어듭니다.",
'ひかりのねんど':"리플렉터·빛의장막·오로라베일이 더 오래 갑니다. 벽을 깔고 물러나는 형태입니다.",
'ふうせん':"풍선이 터지기 전까지 땅 기술이 맞지 않습니다. 한 번 공격을 맞으면 터집니다.",
'じゃくてんほけん':"약점을 찔리면 공격과 특공이 2단계 오릅니다. 어설프게 약점을 찌르면 역전당합니다.",
'のろいのおふだ':"고스트 기술의 위력이 오릅니다.",'くろいメガネ':"악 기술의 위력이 오릅니다.",'ようせいのハネ':"페어리 기술의 위력이 오릅니다.",
'どくどくだま':"스스로 맹독에 걸립니다. 다른 상태이상에 걸리지 않고, 특성과 조합해 이득을 봅니다.",
'かえんだま':"스스로 화상에 걸립니다. 다른 상태이상에 걸리지 않고, 특성과 조합해 이득을 봅니다.",
'カゴのみ':"잠들면 바로 깹니다. 잠자기로 회복한 뒤 곧바로 움직이는 형태입니다.",
'シュカのみ':"약점인 땅 기술을 한 번 절반으로 받습니다.",
'レッドカード':"공격을 맞으면 때린 상대를 강제로 교체시킵니다. 랭크업한 상대를 돌려보냅니다.",
'たつじんのおび':"약점을 찌른 기술의 위력이 오릅니다. 여러 타입의 기술을 고루 쓰는 형태입니다.",
'こうかくレンズ':"기술의 명중률이 오릅니다.",'ノーマルジュエル':"노말 기술을 한 번 강하게 씁니다.",
'サイコシード':"사이코필드에서 특방이 오릅니다.",'しろいハーブ':"내려간 능력을 한 번 되돌립니다.",
 'とけないこおり':"얼음 기술의 위력이 오릅니다.",'もくたん':"불꽃 기술의 위력이 오릅니다.",'くろおび':"격투 기술의 위력이 오릅니다.",
'ピントレンズ':"급소에 맞히기 쉬워집니다.",'ながねぎ':"파오리 계열이 들면 급소에 맞히기 쉬워집니다.",'おおきなねっこ':"HP를 흡수하는 기술의 회복량이 늘어납니다.",
'だっしゅつボタン':"공격을 맞으면 바로 아군과 교체합니다.",'おうじゃのしるし':"공격할 때 상대를 풀죽게 할 때가 있습니다.",'せんせいのツメ':"가끔 상대보다 먼저 움직입니다.",
'あついいわ':"쾌청이 더 오래 갑니다.",'さらさらいわ':"모래바람이 더 오래 갑니다.",'エレキシード':"일렉트릭필드에서 방어가 오릅니다.",'グラスシード':"그래스필드에서 방어가 오릅니다.",
'でんきだま':"피카츄가 들면 공격과 특공이 2배가 됩니다.",'ロゼルのみ':"약점인 페어리 기술을 한 번 절반으로 받습니다.",'ヨプのみ':"약점인 격투 기술을 한 번 절반으로 받습니다.",
'ひかりのこな':"상대 기술이 빗나가기 쉬워집니다.",'フォーカスレンズ':"상대보다 늦게 움직이면 명중률이 오릅니다.",'メンタルハーブ':"도발이나 앙코르에 걸려도 한 번 풀립니다.",
'グランドコート':"필드가 더 오래 갑니다.",'しめったいわ':"비가 더 오래 갑니다."}
NAT={'いじっぱり':('고집','공격↑ 특공↓'),'ようき':('명랑','스피드↑ 특공↓'),'ひかえめ':('조심','특공↑ 공격↓'),'おくびょう':('겁쟁이','스피드↑ 공격↓'),
'ずぶとい':('대담','방어↑ 공격↓'),'わんぱく':('장난꾸러기','방어↑ 특공↓'),'おだやか':('차분','특방↑ 공격↓'),'しんちょう':('신중','특방↑ 특공↓'),
'のんき':('무사태평','방어↑ 스피드↓'),'なまいき':('건방','특방↑ 스피드↓'),'ゆうかん':('용감','공격↑ 스피드↓'),'れいせい':('냉정','특공↑ 스피드↓'),
'さみしがり':('외로움','공격↑ 방어↓'),'やんちゃ':('개구쟁이','공격↑ 특방↓'),'せっかち':('성급','스피드↑ 방어↓'),'むじゃき':('천진난만','스피드↑ 특방↓'),
'おっとり':('의젓','특공↑ 방어↓'),'うっかりや':('덜렁','특공↑ 특방↓'),'のうてんき':('촐랑','방어↑ 특방↓'),'おとなしい':('얌전','특방↑ 방어↓'),
'まじめ':('성실','보정 없음'),'がんばりや':('노력','보정 없음'),'すなお':('온순','보정 없음'),'てれや':('수줍음','보정 없음'),'きまぐれ':('변덕','보정 없음')}
def samples(a):
    A=P[a]; out=[]; unk=[]
    megaby={}
    for name,t,abl,rate in A['megas']: megaby[round(rate,1)]=(name,t,abl)
    for i,p in N[a-1]['items']:
        if p<8 or len(out)>=4: continue
        key=nk(i)
        if 'ナイト' in i:
            m=megaby.get(round(p,1)); sfx=key[-1] if key[-1] in 'XYZ' else ''
            note="메가진화합니다."
            if m:
                name,t,abl=m; bits=[]
                if t!=A['types']: bits.append('·'.join(TK[x] for x in t)+" 타입")
                if abl and nk(abl[0]) in ABK and abl[0]!=A['ab']: bits.append("특성 "+ABK[nk(abl[0])])
                if bits: note="메가진화하면 "+', '.join(bits)+J(bits[-1].split(' ')[-1],'으로','로')+" 바뀝니다."
            out.append(["메가진화형"+(' '+sfx if sfx else ''),round(p),note,1])
        elif i in ITN: out.append([ITK[key],round(p),ITN[i],0])
        else: unk.append(i)
    nat=[[NAT[n][0],NAT[n][1],round(p)] for n,p in (N[a-1].get('natures') or [])[:3] if n in NAT and p>=10]
    return out,nat,unk
def build():
    out=[]; stat=collections.Counter()
    SW={};BAD={};C={};F={}
    for a in P:
        g_,b_=recs(a); SW[a]={e['D']:e for e in g_}; BAD[a]={e['D']:e for e in b_}; C[a],F[a]=off(a)
    # 실전 기록으로 "X가 a를 이긴다"고 볼 근거를 한곳에 모은다 (양쪽 페이지 기록을 모두 사용)
    FACE={a:set(C[a]) for a in P}
    for X in P:
        for Y in F[X]: FACE[Y].add(X)
        for D in BAD[X]: FACE[D].add(X)
    for a in P:                      # 기록이 서로 엇갈리면 ✓로 확인된 쪽을 남긴다
        for D,e in SW[a].items():
            if e['rec']=='✓': FACE[D].discard(a)
    for a in P:                      # 기록상 a가 이기는 상대는 a의 카운터가 될 수 없다 → 함정으로
        for D in list(SW[a]):
            if a in FACE[D]: BAD[a][D]=SW[a].pop(D)
    for a in P:                      # 서로가 서로의 후내밀기 카운터인 경우: 더 안전하게 받는 쪽만 남긴다
        for D in list(SW[a]):
            if D in SW and a in SW[D] and D in SW[a]:
                ea,eb=SW[a][D],SW[D][a]      # ea: D가 a를 받음, eb: a가 D를 받음
                ka=(ea['rec']!='✓',ea['tier']!='◎',ea['S']); kb=(eb['rec']!='✓',eb['tier']!='◎',eb['S'])
                if ka<=kb: del SW[D][a]
                else: del SW[a][D]
    for a in P: FACE[a]-=set(SW[a])
    SEC={}; HQ={}
    for a in P:
        A=P[a]; good=sorted(SW[a].values(),key=lambda e:(e['tier']!='◎',e['S']))
        def can_hit(D):
            if any(u>=1 and m['p']>=20 for m,u in reply(D,a)[0]): return True
            md=am(D)
            if gog(a) or orbed(a): return False
            return (md.get('おにび',0)>=40 and physshare(a)>=.6 and 'ほのお' not in A['types']) or (md.get('どくどく',0)>=40 and not (set(A['types'])&{'はがね','どく'})) or md.get('あくび',0)>=40
        clean=lambda e: all(k_=='OHKO' for _,k_,_ in e['se'])
        strong=lambda D: any(u>=2 and m['p']>=50 for m,u in reply(D,a)[0])
        def pick(good):
            hard=[e for e in good if clean(e) and ((e['S']<=.6 and can_hit(e['D'])) or e['rec']=='✓')]
            # 소수(25% 미만)만 쓰는 기술의 약점은, 실전 기록으로 확인됐거나 잘 버티면서 주력 기술로 약점을 찌르면 하드로 인정한다
            hard+=sorted([e for e in good if not clean(e) and (e['rec']=='✓' or (e['S']<=.6 and strong(e['D'])))],key=lambda e:(e['rec']!='✓',e['S']))
            return hard
        com=[e for e in good if e['D']<=TOP]; rar=[e for e in good if e['D']>TOP]
        hard=pick(com)[:5]; gen=[e for e in com if e not in hard][:10]
        hr=pick(rar); hq={e['D'] for e in pick(good)}      # 상위 70위 밖은 '덜 쓰이는 카운터'로 뒤에 붙인다
        face=sorted(FACE[a],key=lambda D:(D not in C[a],D)); fr=[D for D in face if D>TOP][:4]
        HQ[a]=hq; SEC[a]=(hard+hr[:4],gen+[e for e in rar if e not in hr[:4]][:4],[D for D in face if D<=TOP][:6]+fr)
    # 압박형 대면 카운터: 더 빠르고 주력 기술로 약점을 크게 찌르는 상대. 받아내는 관계나 실전 기록과 어긋나면 넣지 않는다
    PR={}; PA={}
    for a in P:
        c=[(D,press.press(D,a)) for D in sorted(P) if hasatk(D) and hasatk(a) and D not in SW[a] and D not in BAD[a] and D not in FACE[a] and a not in SW[D] and a not in FACE[D]]
        PA[a]={D:h for D,h in c if h}
        PR[a]=dict([x for x in PA[a].items() if x[0]<=TOP][:press.CAP]+[x for x in PA[a].items() if x[0]>TOP][:2])
    # 공략 글·영상이 현재 규칙 기준으로 꼽았는데 위 규칙에 없던 상대. 기록·다른 목록과 반대거나 자주 맞는 4배 약점이 있으면 넣지 않는다
    # 덜 쓰이는 포켓몬도 자기 페이지의 '강한 상대'가 비지 않게, 규칙을 통과한 상대 가운데 사용률 높은 쪽 페이지에 4마리까지 더 올린다
    has=collections.defaultdict(set)
    for a in P:
        for D in [e['D'] for e in SEC[a][0]+SEC[a][1]]+SEC[a][2]+list(PR[a]): has[D].add(a)
    for D in P:
        if D<=TOP: continue
        for a in sorted(P):
            if len(has[D])>=4: break
            if a in has[D]: continue
            if D in SW[a]: SEC[a][0 if D in HQ[a] else 1].append(SW[a][D])
            elif D in FACE[a]: SEC[a][2].append(D)
            elif D in PA[a]: PR[a][D]=PA[a][D]
            else: continue
            has[D].add(a)
    SRC=collections.defaultdict(list)
    RK={d['id']:d['rank'] for d in N}
    for x in json.load(open('sources.json',encoding='utf-8')): SRC[RK[x['a']],RK[x['d']]].append(x)
    SR=collections.defaultdict(list)
    for (a,D),L in sorted(SRC.items()):
        if not any(x['now'] for x in L) or D in SW[a] or D in BAD[a] or D in FACE[a] or D in PR[a]: continue
        if a in SW[D] or a in FACE[D] or a in PR[D] or a in SR[D]: continue
        if not hasatk(a) or not hasatk(D) or any(mu>=4 and p>=25 for p,_,mu in evalpair(a,D,'max')['se']): continue
        SR[a].append(D)
    for a in P:
        A=P[a]; hard,gen,face=SEC[a]
        def X(e,D,face=False):
            ch,at=attack(a,D,e)
            return dict(r=D,ok=face or bool(e and e['rec']=='✓'),warn=bool(e and e['se']),chips=chips_def(a,D),why=defense(a,D,e,face),rep=ch,atk=at,care=caution(a,D,e,face))
        def Q(D):
            ch,at=attack(a,D,None); why,first,care=press_text(a,D,PR[a][D])
            return dict(r=D,ok=False,warn=False,pr=1,chips=chips_def(a,D),why=why+defense(a,D,None,True)[1:][-1:] if any(c[2]=='무효' for c in chips_def(a,D)) else why,rep=ch,atk=[at[0],first]+at[1:],care=(care+caution(a,D,None,True))[:4])
        def G(D):
            ch,at=attack(a,D,None); s=next(x for x in SRC[a,D] if x['now'])['s']; dn=P[D]['k']
            return dict(r=D,ok=False,warn=False,sr=1,chips=chips_def(a,D),why=[f"{s}에서 {A['k']}{J(A['k'],'이','가')} 상대하기 힘든 포켓몬으로 꼽았습니다. 우리 기록이나 계산이 아니라 공략을 근거로 넣었습니다."],rep=ch,atk=at,care=caution(a,D,None,True))
        def T(e):
            D=e['D']; an,dn=A['k'],P[D]['k']
            rs=[f"실전 기록에서는 {an}{J(an,'이','가')} {dn}{J(dn,'을','를')} 유독 많이 쓰러뜨렸습니다."]+caution(a,D,e)+["타입 상성만 보고 내보내면 위험한 예입니다."]
            return dict(r=D,ok=False,warn=bool(e['se']),chips=chips_def(a,D),why=defense(a,D,e),rep=[],atk=rs,care=[])
        trap=[e for e in BAD[a].values() if a in SEC[e['D']][2]]
        gd=[(k,Y) for Y in P for k in range(3) if a in ([e['D'] for e in SEC[Y][0]],[e['D'] for e in SEC[Y][1]],SEC[Y][2]+list(PR[Y])+SR[Y])[k]]
        gd=[Y for k,Y in sorted(gd,key=lambda t:({2:0,0:1,1:2}[t[0]],t[1]))]
        mv=[[ko(j),(TK[sw.MV[j][0]] if j in sw.MV else TK[sw.SPECIAL[j][0]] if j in sw.SPECIAL and sw.SPECIAL[j][0] else ''),round(p)] for j,p in N[a-1]['moves'][:6]]
        mo,tag=mono(a)
        out.append(dict(r=a,id=N[a-1]['id'],k=A['k'],mono=mo,tag=tag,t=[TK[t] for t in A['types']],mv=mv,plan=plan(a),smp=samples(a)[0],nat=samples(a)[1],hard=[X(e,e['D']) for e in hard],gen=[X(e,e['D']) for e in gen],face=[X(None,D,True) for D in face]+[Q(D) for D in PR[a]]+[G(D) for D in SR[a]],trap=[T(e) for e in trap],good=gd[:12],goodmore=max(0,len(gd)-12)))
        for s in('hard','gen','face'):
            out[-1][s].sort(key=lambda x:x['r']>TOP)
            for x in out[-1][s]:
                L=sorted(SRC.get((a,x['r']),[]),key=lambda y:not y['now'])
                if x['r']>TOP: x['rare']=1
                if L: x['src']=[[y['s'],int(y['now']),y['u']] for y in L]
        stat[len(hard)]+=1
    return out,stat
if __name__=='__main__':
    out,stat=build()
    # full.json: 검사용 전체본. 사이트는 목록(data.json)을 먼저 읽고, 설명은 cards/순위.json에서 필요할 때 읽는다
    jd=lambda x,f: json.dump(x,open(f,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    import os; jd(out,'full.json'); os.makedirs('cards',exist_ok=True); DET=('chips','why','rep','atk','care','src')
    idx=[]
    for d in out:
        jd({s:{x['r']:{k:x[k] for k in DET if k in x} for x in d[s]} for s in('hard','gen','face')},f"cards/{d['r']}.json")
        idx.append({**{k:v for k,v in d.items() if k!='trap'},**{s:[{k:v for k,v in x.items() if k not in DET and v is not False} for x in d[s]] for s in('hard','gen','face')}})
    jd(idx,'data.json')
    print(os.path.getsize('data.json'),'hard-count dist',sorted(stat.items()))
    by={d['k']:d for d in out}
    def show(an,dn):
        d=by[an]; print('==',an,'|',' / '.join(d['plan']))
        for sec in('hard','gen','face','trap'):
            for x in d[sec]:
                if P[x['r']]['k']==dn:
                    print('  [',sec,']',dn,x['chips']); print('   why:',' '.join(x['why'])); print('   rep:',x['rep']); print('   atk:',' '.join(x['atk'])); print('   care:',' '.join(x['care']))
    import sys
    for pair in [tuple(x.split('>')) for x in sys.argv[1:]]: show(*pair)
