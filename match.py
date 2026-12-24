"""선출 도우미용 맞대결 표(match.bin, setup.json). 288마리끼리 1:1 모의전을 미리 계산한다.
각 포켓몬은 '가장 많이 쓰는 형태'(능력 포인트·성격·도구·메가 50%↑·채용 25%↑ 기술)로 가정하고, 피해는 평균 난수, 급소·빗나감·랭크업은 넣지 않는다.
match.bin = N×N 칸짜리 표 4장: 맞대결 점수(int8), 교체로 나왔을 때 점수(int8), 가장 센 기술의 피해 %(uint8, 255 넘으면 255), 그 기술 번호(uint8, extra.json mv 순서)"""
import csv,json,collections,math,sys
from sw import P,N,OLD,TOP,mult,ABEFF,hasatk,CONV,abrate
from sw2 import rec
from names import MVK,ITK,nk,load
EX=json.load(open('extra.json',encoding='utf-8')); X=EX['moves']; MON=EX['mons']; FULL=json.load(open('full.json',encoding='utf-8'))
_,ja,_=load('move_names','move_id'); MID={nk(v):k for k,v in ja.items()}
FLAG=json.load(open('moveflags.json',encoding='utf-8'))      # 접촉·펀치·소리 등 기술 성질 (smogon damage-calc, MIT, 챔피언스 자료)
MR={r['id']:r for r in csv.DictReader(open('moves.csv'))}
HITS={'スケイルショット':3,'つららばり':3,'みずしゅりけん':3,'ダブルウイング':2,'タネマシンガン':3,'ロックブラスト':3,'ミサイルばり':3,'スイープビンタ':3,'ドラゴンアロー':2,'ダブルアタック':2,'にどげり':2,'ボーンラッシュ':3,'ネズミざん':8,'つっぱり':3,'タキオンカッター':2,'トリプルダイブ':3,'すいりゅうれんだ':3,'ツインビーム':2,'ホネブーメラン':2}
PW={'トリプルアクセル':120,'じたばた':40,'きしかいせい':40,'アシストパワー':20,'からげんき':70}
CRIT={'トリックフラワー','あんこくきょうだ','すいりゅうれんだ','こおりのいぶき','やまあらし'}
MULTI=set(HITS)|{'トリプルアクセル'}
NOUSE={'だいばくはつ','じばく','ミストバースト','きあいパンチ','ゆめくい','はかいこうせん','ギガインパクト','てっていこうせん'}       # 한 번뿐이거나 조건이 큰 기술
FIRST={'であいがしら','ねこだまし'}
ATKITEM={'こだわりハチマキ':('P',1.5),'こだわりメガネ':('S',1.5),'いのちのたま':('PS',1.3)}
TYITEM={'のろいのおふだ':'ゴースト','くろいメガネ':'あく','ようせいのハネ':'フェアリー','とけないこおり':'こおり','もくたん':'ほのお','くろおび':'かくとう','しんぴのしずく':'みず'}
HEAL='はねやすめ じこさいせい なまける つきのひかり あさのひざし こうごうせい すなあつめ ミルクのみ タマゴうみ'.split()
NATV={}
for u,L in dict(A='さみしがり いじっぱり やんちゃ ゆうかん',B='ずぶとい わんぱく のうてんき のんき',C='ひかえめ おっとり うっかりや れいせい',D='おだやか おとなしい しんちょう なまいき',S='おくびょう せっかち ようき むじゃき').items():
    for n,d in zip(L.split(),dict(A='BCDS',B='ACDS',C='ABDS',D='ABCS',S='ABCD')[u]): NATV[n]=(u,d)
NATV['おとなしい']=('D','B'); NATV['おだやか']=('D','A'); NATV['しんちょう']=('D','C'); NATV['せっかち']=('S','B'); NATV['ようき']=('S','C'); NATV['おくびょう']=('S','A'); NATV['むじゃき']=('S','D')
class M: pass
def build(d):
    r=d['rank']; m=M(); p=P[r]; m.r=r; ev={x[0]:int(x[1:]) for x in d['ev'][0][0].split()}; up,dn=NATV.get(d['natures'][0][0],('',''))
    m.item=d['items'][0][0]
    if m.item=='ふうせん' and d['items'][0][1]<50: m.item=d['items'][1][0]      # 풍선은 절반 이상이 들 때만 가정
    mega=[(f,g) for f,g in zip([f for f in MON[str(r)]['f'] if f['r'] is not None],p['megas']) if g[3]>=50]
    m.mega=bool(mega); base=[(p['stats'],p['types'],p['ab'] or p['ab_all'][0][0])]; forms=base+[(f['s'],g[1],g[2][0]) for f,g in mega]
    m.forms=[]
    for st,ty,ab in forms:
        v=[st[0]+75+ev.get('H',0)]+[math.floor((st[i]+20+ev.get(k,0))*(1.1 if k==up else .9 if k==dn else 1)) for i,k in enumerate('ABCDS',1)]
        m.forms.append((v,ty,ab))
    if d['id']=='0681-00': b=MON[str(r)]['f'][0]['s']; m.blade=[math.floor((b[i]+20+ev.get(k,0))*(1.1 if k==up else .9 if k==dn else 1)) for i,k in ((1,'A'),(3,'C'))]
    m.w=d['forms'][0]['weight']; m.stone='ナイト' in m.item; idx={n:i for i,(n,_) in enumerate(d['moves'])}
    c=[(x,idx[x['n']]) for x in p['mv'] if x['c'] in 'PSF' and x['n'] not in NOUSE]
    m.mv=[x for x in c if x[0]['p']>=25] or c[:1]
    md=dict(d['moves']); m.tox=md.get('どくどく',0)>=40; m.wow=md.get('おにび',0)>=40; m.ph=sum(x['p'] for x,_ in m.mv if x['c']=='P')>sum(x['p'] for x,_ in m.mv if x['c']!='P'); m.heal=max([md.get(h,0) for h in HEAL])>=40; m.sash=m.item=='きあいのタスキ' or m.forms[0][2]=='がんじょう' and not m.mega
    m.left=1/16 if m.item=='たべのこし' or m.item=='どくどくだま' and m.forms[0][2]=='ポイズンヒール' else 0
    if m.forms[0][2]=='ポイズンヒール' and m.item=='どくどくだま': m.left=1/8
    m.spe=m.forms[-1][0][5]*(1.5 if m.item=='こだわりスカーフ' else 1)
    if m.forms[-1][2]=='かそく': m.spe*=1.25
    return m
B={d['rank']:build(d) for d in N}
WEA={'ひでり':'sun','メガソーラー':'sun','あめふらし':'rain','ゆきふらし':'snow','すなおこし':'sand'}
TER={'グラスメイカー':'くさ','エレキメイカー':'でんき','サイコメイカー':'エスパー'}
NOINT={'クリアボディ','せいしんりょく','ミラーアーマー','マイペース','どんかん','きもったま','かいりきバサミ','しろいけむり','ばんけん','メタルプロテクト'}
def dmg(a,x,d,full=True,base=False):
    """a의 기술 x가 d의 최대 HP에서 깎는 비율(평균 난수). full: 받는 쪽 HP가 가득, base: 받는 쪽이 메가진화 전"""
    A,DD=B[a],B[d]; (s,ty,ab),(t,dt,db)=A.forms[-1],DD.forms[0 if base else -1]; n=x['n']; i=MID[nk(n)]; F=FLAG.get(n,())
    mold=ab=='かたやぶり'; m=mult(a,x,dt,db if db in ABEFF else None)
    if m==0: return 0
    if not mold and (db=='ぼうだん' and 'bullet' in F or db=='ぼうおん' and 'sound' in F): return 0
    if db in('テイルアーマー','じょおうのいげん','ビビッドボディ') and int(MR[i]['priority'])>0: return 0
    if DD.item=='ふうせん' and x['t']=='じめん' and full: return 0            # 풍선은 한 번 맞으면 터진다
    if x['c']=='F': return .5 if n=='いかりのまえば' else (s[0] if n=='いのちがけ' else 50)/t[0] if n!='がむしゃら' else 0
    if n in('おにび',): return 0
    pw=X[MVK[nk(n)]]['p']; pw=PW.get(n) or (pw if pw and pw>1 else 0)
    if n in('けたぐり','くさむすび'): w=DD.w; pw=20 if w<10 else 40 if w<25 else 60 if w<50 else 80 if w<100 else 100 if w<200 else 120
    elif n in('ヘビーボンバー','ヒートスタンプ'): q=A.w/DD.w; pw=120 if q>=5 else 100 if q>=4 else 80 if q>=3 else 60 if q>=2 else 40
    elif n=='エレキボール': q=A.forms[-1][0][5]/max(1,DD.forms[-1][0][5]); pw=150 if q>=4 else 120 if q>=3 else 80 if q>=2 else 60 if q>=1 else 40
    if not pw: return 0
    phys=x['c']=='P'; hits=HITS.get(n,1)
    if ab=='スキルリンク' and hits==3: hits=5
    we=WEA.get(ab) or WEA.get(db); te=TER.get(A.forms[0][2]) or TER.get(DD.forms[0][2])
    k=1.0
    if n=='ウェザーボール' and x['t']!='ノーマル' and we: pw=100
    if n=='はたきおとす' and not DD.stone: k*=1.5
    if n=='アクロバット' and A.item in('ふうせん',): pw=110
    if n=='ソーラービーム' and we!='sun': return 0
    if ab=='テクニシャン' and pw<=60: k*=1.5
    con='contact' in F and ab!='えんかく'
    for j,c,v in (('かたいツメ',con,1.3),('てつのこぶし','punch' in F,1.2),('がんじょうあご','bite' in F,1.5),('メガランチャー','pulse' in F,1.5),('パンクロック','sound' in F,1.3),('きれあじ','slicing' in F,1.5),('トランジスタ',x['t']=='でんき',1.3),('りゅうのあぎと',x['t']=='ドラゴン',1.5),('はがねのせいしん',x['t']=='はがね',1.5),('ほのおのたてがみ',x['t']=='ほのお',1.5),('すいほう',x['t']=='みず',2),('おやこあい',hits==1,1.25),('ちからずく',MR[i]['effect_chance'] not in('','0') ,1.3),('すてみ',n in('すてみタックル','フレアドライブ','ウッドハンマー','ブレイブバード','もろはのずつき','ウェーブタックル','ワイルドボルト','とびひざげり','アフロブレイク'),1.2)):
        if ab==j and c: k*=v
    if a in CONV and x['t']==CONV[a][1] and X[MVK[nk(n)]]['t']=='노말': k*=1.2
    if n=='からげんき' and A.item in('かえんだま','どくどくだま'): k*=2
    elif A.item=='かえんだま' and phys and ab!='こんじょう': k*=.5          # 화염구슬 화상
    if A.item in TYITEM and TYITEM[A.item]==x['t']: k*=1.2
    if te==x['t'] and not('ひこう' in ty or ab=='ふゆう'): k*=1.3
    if n=='ライジングボルト' and te=='でんき': k*=2
    if n=='ワイドフォース' and te=='エスパー': k*=1.5
    if te=='くさ' and n in('じしん','じならし','マグニチュード'): k*=.5
    at=t[1] if n=='イカサマ' else s[2] if n=='ボディプレス' else s[1 if phys else 3]
    if hasattr(A,'blade'): at=A.blade[0 if phys else 1]
    if ab in('ちからもち','ヨガパワー') and phys: at*=2
    if ab=='ダウンロード' and not phys and t[4]<=t[2] or ab=='ダウンロード' and phys and t[2]<t[4]: at*=1.5
    if ab=='はりきり' and phys: at*=1.5
    if ab=='こんじょう' and A.item in('かえんだま','どくどくだま') and phys: at*=1.5
    if ab=='どくぼうそう' and A.item=='どくどくだま' and phys: k*=2
    if ab=='スロースタート' and phys: at*=.5
    if A.item=='でんきだま': at*=2
    if A.item in ATKITEM and x['c'] in ATKITEM[A.item][0] and A.item!='いのちのたま': at*=1.5
    if phys and DD.forms[0][2]=='いかく' and ab not in NOINT and A.forms[0][2] not in NOINT and n!='ボディプレス' and n!='イカサマ' and n not in CRIT:
        at*=1.5 if 'まけんき' in(ab,A.forms[0][2]) else 1.5 if ab=='あまのじゃく' else 2/3
    dfp=phys or n=='サイコショック'; df=t[2 if dfp else 4]
    if db=='ファーコート' and dfp: df*=2
    if we=='sand' and 'いわ' in dt and not dfp: df*=1.5
    if we=='snow' and 'こおり' in dt and dfp: df*=1.5
    if DD.item=='とつげきチョッキ' and not dfp: df*=1.5
    y=(22*(pw*k)*at/df)/50+2
    if we=='sun': y*=1.5 if x['t']=='ほのお' else .5 if x['t']=='みず' else 1
    if we=='rain': y*=1.5 if x['t']=='みず' else .5 if x['t']=='ほのお' else 1
    if n in CRIT: y*=1.5
    pro=ab in('へんげんじざい','リベロ')
    y*=(2 if ab=='てきおうりょく' else 1.5) if x['t'] in ty or pro else 1
    y*=m*.925
    if db in('マルチスケイル','ファントムガード') and full and not mold: y*=1-.5*(20/120 if n=='トリプルアクセル' else 1/hits)
    if db in('フィルター','ハードロック') and m>=2 and not mold: y*=.75
    if db=='もふもふ' and not mold: y*=(.5 if con else 1)*(2 if x['t']=='ほのお' else 1)
    if db=='はどうのぼうご' and con: y*=.5
    if db=='パンクロック' and 'sound' in F: y*=.5
    if ab=='いろめがね' and m<1: y*=2
    if A.item=='いのちのたま': y*=1.3
    if A.item=='たつじんのおび' and m>=2: y*=1.2
    return y*hits/t[0]
def table(a,d):
    """공격 정보: (주력 피해, 주력 번호, 선공기 피해, 첫 턴 전용 피해, 메가 전 상대에게 주는 피해, 약해진 뒤 피해)"""
    best=(0,255,0);pr=fi=b0=wk=0; mu=0; wi=255
    for x,i in B[a].mv:
        z=dmg(a,x,d,False)*(X[MVK[nk(x['n'])]]['a'] or 100)/100
        if x['n'] not in FIRST and z>wk: wk,wi=z,i                 # 한 번 맞은 뒤(풍선·멀티스케일이 사라진 뒤) 가장 센 기술
        y=dmg(a,x,d)
        if not y: continue
        if x['n'] in FIRST: fi=max(fi,y); continue
        acc=(X[MVK[nk(x['n'])]]['a'] or 100)/100
        if y*acc>best[0]: best=(y*acc,i,dmg(a,x,d,False)); mu=0 if x['n'] not in MULTI else 5/6 if x['n']=='トリプルアクセル' else 1-1/HITS[x['n']]
        b0=max(b0,dmg(a,x,d,True,True)*acc)
        if int(MR[MID[nk(x['n'])]]['priority'])>0 or x['n']=='グラススライダー' and B[a].forms[0][2]=='グラスメイカー': pr=max(pr,dmg(a,x,d,False))
    if best[1]==255 and fi:
        x,i=next(z for z in B[a].mv if z[0]['n'] in FIRST); best=(0,i,0)
    return best[0],best[1],pr,fi,b0,wk,mu,wi
def status(a,d):
    """a가 d에게 걸 수 있는 상태이상: 't' 맹독, 'b' 화상(물리형 상대), 없으면 None"""
    A,DD=B[a],B[d]; t=DD.forms[-1][1]; ab={DD.forms[0][2],DD.forms[-1][2]}
    if ab&{'おうごんのからだ','マジックガード','マジックミラー','ポイズンヒール','どくぼうそう','こんじょう','きよめのしお','ふしぎなうろこ'} or DD.item in('どくどくだま','かえんだま','ラムのみ'): return None
    if A.wow and DD.ph and 'ほのお' not in t and not ab&{'もらいび','みずのベール','すいほう','ねつこうかん'}: return 'b'
    if A.tox and not set(t)&{'どく','はがね'} and not ab&{'めんえき'}: return 't'
def sim(i,j,ti,tj,pre=0,first=None):
    """i 기준 점수(-1~1). pre: i가 교체로 나오며 먼저 맞는 피해"""
    m=(B[i],B[j]); t=(ti,tj); h=[1.0,1.0]; dis=[x.forms[0][2]=='ばけのかわ' for x in m]; kills=None
    if pre: h[0]=h[0]-pre if not dis[0] else .875
    if dis[0] and pre: dis[0]=False
    if h[0]<=0:
        if m[0].sash or m[0].forms[0][2]=='がんじょう': h[0]=.01
        else: return -1
    o0=0 if m[0].spe>m[1].spe or m[0].spe==m[1].spe and first==0 else 1
    can=[status(i,j),status(j,i)]; st=[None,None]; cnt=[0,0]          # st[k]: k가 걸린 상태
    for turn in range(14):
        act=[]
        for k in(0,1):
            me,yo=t[k],h[1-k]; d=me[0] if yo>=.999 else me[5] or me[0]; pri=0
            if turn==0 and me[3] and (k==0 or not pre): 
                if me[3]>=d*.6 or me[3]>=yo: d=me[3]; pri=2
            if not pri and me[2] and me[2]>=yo: d=me[2]; pri=1
            if not pri and m[k].heal and h[k]<=.55 and t[1-k][0]<.5 and d<yo: d=-.5
            if not pri and can[k] and not st[1-k] and d<min(.4,yo) and t[1-k][0]<h[k]: d=-9
            if st[k]=='b' and d>0: d*=.5
            act.append((d,pri))
        o=o0 if act[0][1]==act[1][1] else (0 if act[0][1]>act[1][1] else 1)
        for k in(o,1-o):
            if h[k]<=0: break
            d=act[k][0]
            if d==-9: st[1-k]=can[k]; continue
            if d<0: h[k]=min(1,h[k]+.5); continue
            mu=t[k][6] if act[k][1]==0 else 0
            if d>0 and dis[1-k] and m[k].forms[-1][2]!='かたやぶり':      # 틀깨기는 탈을 무시한다
                dis[1-k]=False; h[1-k]-=.125+d*mu
                if h[1-k]<=0: return (1 if k==0 else -1)*(.35+.65*max(h[k],0))
                continue
            if d>=h[1-k] and not mu and m[1-k].sash and h[1-k]>=.999: h[1-k]=.01
            else: h[1-k]-=d
            if h[1-k]<=0: return (1 if k==0 else -1)*(.35+.65*max(h[k],0))
        for k in(0,1):
            if st[k]: cnt[k]+=1; h[k]-=min(15,cnt[k])/16 if st[k]=='t' else 1/16
            h[k]=min(1,h[k]+m[k].left) if h[k]>0 else h[k]
        if min(h)<=0:
            if max(h)<=0: return 0
            k=0 if h[0]>0 else 1; return (1 if k==0 else -1)*(.35+.65*h[k])
    return (h[0]-h[1])*.35
def duel(i,j,ti,tj,pre=0):
    if B[i].spe==B[j].spe: return (sim(i,j,ti,tj,pre,0)+sim(i,j,ti,tj,pre,1))/2
    return sim(i,j,ti,tj,pre)
if __name__=='__main__':
    n=len(N); R=range(1,n+1); T={(a,d):table(a,d) for a in R for d in R if hasatk(a)}; Z=(0,255,0,0,0,0,0,255)
    bon=collections.defaultdict(float)                       # 실전 기록·카운터 목록이 알려 주는 유불리
    for p in FULL:
        for s,v in (('hard',.15),('gen',.08),('face',.08)):
            for e in p[s]: bon[e['r'],p['r']]+=v+(.17 if e['ok'] else 0)
        for e in p['trap']: bon[e['r'],p['r']]-=.15
    M1=bytearray(n*n);M2=bytearray(n*n);DM=bytearray(n*n);MI=bytearray(b'\xff'*(n*n)); q=lambda v:round(max(-1,min(1,v))*100)&255; SC={}
    for i in R:
        for j in R:
            k=(i-1)*n+j-1; ti,tj=T.get((i,j),Z),T.get((j,i),Z)
            DM[k]=min(255,round(max(ti[0],ti[3] if ti[0]==0 else 0)*100)); MI[k]=ti[1]
            if B[j].item=='ふうせん' and ti[7]!=ti[1]: DM[k]=min(255,round(ti[5]*100)); MI[k]=ti[7]      # 풍선이 터진 뒤 기준
            if i==j or not hasatk(i) or not hasatk(j): continue
            b=bon[i,j]-bon[j,i]
            if i<j: SC[i,j]=.85*duel(i,j,ti,tj)+b; SC[j,i]=-SC[i,j]
            M1[k]=q(SC[i,j]); M2[k]=q(.85*duel(i,j,ti,tj,pre=max(tj[4],.001))+b)
    open('match.bin','wb').write(bytes(M1+M2+DM+MI))
    ROLE={}
    SET='つるぎのまい りゅうのまい わるだくみ めいそう ちょうのまい ビルドアップ てっぺき からをやぶる とぐろをまく のろい コスモパワー こうそくいどう ロックカット ギアチェンジ はらだいこ せいちょう'.split(); HAZ='ステルスロック まきびし どくびし ねばねばネット'.split(); STA='あくび おにび どくどく でんじは ねむりごな さいみんじゅつ キノコのほうし'.split(); PIV='とんぼがえり ボルトチェンジ クイックターン すてゼリフ さむいギャグ'.split()
    for d in N:
        md=dict(d['moves']); f=lambda L,th:[[MVK[nk(x)],round(md[x])] for x in sorted(L,key=lambda x:-md.get(x,0)) if md.get(x,0)>=th][:1]; b=B[d['rank']]
        ROLE[d['rank']]=dict(i=ITK.get(nk(b.item),'메가스톤') if not b.stone else '메가스톤',ip=round(d['items'][0][1]),g=int(b.mega),v=round(b.spe),set=f(SET,30),haz=f(HAZ,30),st=f(STA,30),pv=f(PIV,40),fi=f(FIRST,40),pr=f([x['n'] for x,_ in b.mv if int(MR[MID[nk(x['n'])]]['priority'])>0 and x['n'] not in FIRST],40),wall=f(['ひかりのかべ','リフレクター','オーロラベール'],40),enc=f(['アンコール','ちょうはつ'],35),trick=f(['トリックルーム'],30),phz=f(['ふきとばし','ほえる','くろいきり'],30))
    json.dump(ROLE,open('setup.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    print(n,'마리',n*n*4,'바이트')
