import json,collections,statistics
from mv import T,MV,SPECIAL,STATUS
C="""1 1 1 1 1 1 1 1 1 1 1 1 .5 0 1 1 .5 1
1 .5 .5 1 2 2 1 1 1 1 1 2 .5 1 .5 1 2 1
1 2 .5 1 .5 1 1 1 2 1 1 1 2 1 .5 1 1 1
1 1 2 .5 .5 1 1 1 0 2 1 1 1 1 .5 1 1 1
1 .5 2 1 .5 1 1 .5 2 .5 1 .5 2 1 .5 1 .5 1
1 .5 .5 1 2 .5 1 1 2 2 1 1 1 1 2 1 .5 1
2 1 1 1 1 2 1 .5 1 .5 .5 .5 2 0 1 2 2 .5
1 1 1 1 2 1 1 .5 .5 1 1 1 .5 .5 1 1 0 2
1 2 1 2 .5 1 1 2 1 0 1 .5 2 1 1 1 2 1
1 1 1 .5 2 1 2 1 1 1 1 2 .5 1 1 1 .5 1
1 1 1 1 1 1 2 2 1 1 .5 1 1 1 1 0 .5 1
1 .5 1 1 2 1 .5 .5 1 .5 2 1 1 .5 1 2 .5 .5
1 2 1 1 1 2 .5 1 .5 2 1 2 1 1 1 1 .5 1
0 1 1 1 1 1 1 1 1 1 2 1 1 2 1 .5 1 1
1 1 1 1 1 1 1 1 1 1 1 1 1 1 2 1 .5 0
1 1 1 1 1 1 .5 1 1 1 2 1 1 2 1 .5 1 .5
1 .5 .5 .5 1 2 1 1 1 1 1 1 2 1 1 1 .5 2
1 .5 1 1 1 1 2 .5 1 1 1 1 1 1 2 2 .5 1"""
C=[list(map(float,l.split())) for l in C.split('\n')]
TK=dict(zip(T,"노말 불꽃 물 전기 풀 얼음 격투 독 땅 비행 에스퍼 벌레 바위 고스트 드래곤 악 강철 페어리".split()))
N=json.load(open('defall.json',encoding='utf-8')); OLD=json.load(open('all.json',encoding='utf-8')); KN=[d['ko'] for d in N]
TOP=70                 # 추천을 먼저 채우는 '자주 쓰이는' 범위. 내구 기준값과 기록 평균도 이 범위로 잰다
assert [d['rank'] for d in N]==[d['rank'] for d in OLD]==list(range(1,len(N)+1)) and len(set(KN))==len(KN)
ABEFF={'ふゆう':{'じめん':0},'もらいび':{'ほのお':0},'ひらいしん':{'でんき':0},'ちくでん':{'でんき':0},'そうしょく':{'くさ':0},'あついしぼう':{'ほのお':.5,'こおり':.5},
 'ちょすい':{'みず':0},'よびみず':{'みず':0},'かんそうはだ':{'みず':0},'うなぎのぼり':{'じめん':0},'でんきエンジン':{'でんき':0},'どしょく':{'じめん':0},'こんがりボディ':{'ほのお':0},'すいほう':{'ほのお':.5},'たいねつ':{'ほのお':.5},'きよめのしお':{'ゴースト':.5}}
SKIN={'スカイスキン':'ひこう','フェアリースキン':'フェアリー','フリーズスキン':'こおり','エレキスキン':'でんき','ドラゴンスキン':'ドラゴン'}
def abrate(d,j):
    """특성 j로 싸우는 비율: 메가진화하면 메가 특성"""
    st=[(i,p) for i,p in d['items'] if 'ナイト' in i]; out=dict(d['abilities']).get(j,0)*(1-min(1,sum(p for _,p in st)/100))
    for f in d['forms'][1:]:
        if f['name'].startswith('メガ') and j in f['abilities']:
            suf=f['name'][-1] if f['name'][-1] in 'ＸＹＺ' else ''
            out+=sum(p for i,p in st if (i[-1] if i[-1] in 'ＸＹＺ' else '')==suf)
    return out
CONV={d['rank']:('ノーマル',t) for d in N for j,t in SKIN.items() if abrate(d,j)>=50}          # 스킨 계열
def wtype(d):                                                                                  # 웨더볼: 날씨 특성, 없으면 풀 타입은 쾌청 가정
    w=[(abrate(d,j),t) for j,t in (('ひでり','ほのお'),('メガソーラー','ほのお'),('あめふらし','みず'),('ゆきふらし','こおり'),('すなおこし','いわ'))]
    r,t=max(w); return t if r>=30 else 'ほのお' if 'くさ' in d['forms'][0]['types'] or 'てんきや' in d['forms'][0]['abilities'] else 'ノーマル'
WB={d['rank']:wtype(d) for d in N if 'ウェザーボール' in dict(d['moves'])}
SCRAPPY={d['rank'] for d in N if abrate(d,'きもったま')+abrate(d,'しんがん')>=50}
MOLD={d['rank'] for d in N if abrate(d,'かたやぶり')>=70}                                       # 상대의 무효·반감 특성을 무시
BULLT={'0128-01':'かくとう','0128-02':'ほのお','0128-03':'みず'}                                 # 레이징불의 타입
P={}   # profiles by rank
for d in N:
    r=d['rank']; f0=d['forms'][0]
    assert f0['stats'] and len(f0['stats'])==6,(r,f0)
    ab=d['abilities'][0] if d['abilities'] else [None,0]
    megas=[]
    stones=[(i,p) for i,p in d['items'] if 'ナイト' in i]
    mf=[f for f in d['forms'][1:] if f['name'].startswith('メガ')]
    for f in mf:
        suf=f['name'][-1] if f['name'][-1] in 'ＸＹＺ' else ''
        rate=sum(p for i,p in stones if (i[-1] if i[-1] in 'ＸＹＺ' else '')==suf and i[:2]==f['name'][2:4])
        megas.append((f['name'],f['types'],f['abilities'],rate))
    mv=[]
    for m,p in d['moves']:
        if m in STATUS: continue
        if m in SPECIAL:
            t,c=SPECIAL[m]
            if c=='R': continue
        else: t,c=MV[m]
        if r in CONV and t==CONV[r][0]: t=CONV[r][1]
        if m=='ウェザーボール': t=WB[r]
        if m=='レイジングブル': t=BULLT.get(d['id'],t)
        mv.append(dict(n=m,p=p,t=t,c=c))
    P[r]=dict(r=r,name=d['name'],k=KN[r-1],types=f0['types'],stats=f0['stats'],ab=ab[0] if ab[1]>=70 else None,ab_all=d['abilities'],megas=megas,mv=mv,items=d['items'])
def mult(a,m,types,ab):
    x=1
    for dt in types:
        e=C[T.index(m['t'])][T.index(dt)]
        if m['n']=='フリーズドライ' and dt=='みず': e=2
        if a in SCRAPPY and m['t'] in('ノーマル','かくとう') and dt=='ゴースト': e=1
        x*=e
    if ab in ABEFF and m['t'] in ABEFF[ab] and a not in MOLD: x*=ABEFF[ab][m['t']]
    return x
def key(m): return m['t']+('*' if m['n']=='フリーズドライ' else '')
def bulk(D,w):
    hp,_,df,_,sd,_=P[D]['stats']; df*=2 if P[D]['ab']=='ファーコート' else 1; return ((hp+75)*(df+20))**w*((hp+75)*(sd+20))**(1-w)
import functools
@functools.lru_cache(None)
def medbulk(w): return statistics.median(bulk(x,w) for x in range(1,TOP+1))
@functools.lru_cache(None)
def hasatk(r): return any(m['c'] in 'PS' for m in P[r]['mv'])
def evalpair(a,D,mode='sum'):
    A=P[a]; dm=[m for m in A['mv'] if m['c'] in 'PS']
    forms=[(P[D]['types'],P[D]['ab'])]+[(t,None) for n,t,abl,rate in P[D]['megas'] if rate>=30 and (t!=P[D]['types'] or (P[D]['ab'] in ABEFF and P[D]['ab'] not in abl))]
    res=[]
    for types,ab in forms:
        byk=collections.defaultdict(list)
        for m in dm: byk[key(m)].append((m['p'],mult(a,m,types,ab)))
        agg=(lambda v:min(100,sum(v))) if mode=='sum' else max
        se=[]
        for k,v in byk.items():
            mu=v[0][1]; pk=agg([p for p,_ in v])
            if (mu>=4 and pk>=5) or (mu>=2 and pk>=10): se.append((pk,k,mu))
        E=sum(m['p']*mult(a,m,types,ab) for m in dm)/sum(m['p'] for m in dm)
        R=sum(m['p'] for m in dm if mult(a,m,types,ab)<=.5)/sum(m['p'] for m in dm)
        res.append((se,E,R))
    uni={}
    for s_,_,_ in res:
        for p_,k_,mu_ in s_:
            if k_ not in uni or (mu_,p_)>(uni[k_][2],uni[k_][0]): uni[k_]=(p_,k_,mu_)
    se=list(uni.values())            # 모든 폼의 약점 노출을 합친다 (폼별로 가장 불리한 배율)
    semax=max([p for p,_,_ in se],default=0); se4=max([p for p,_,mu in se if mu>=4],default=0)
    E=max(x[1] for x in res); R=min(x[2] for x in res)
    w=sum(m['p'] for m in dm if m['c']=='P' or m['n']=='サイコショック')/sum(m['p'] for m in dm)
    rb=bulk(D,w)/medbulk(w)
    oh=[(m['n'],m['p']) for m in A['mv'] if m['c']=='O' and mult(a,m,P[D]['types'],P[D]['ab'])>0]
    for n_,p_ in oh:
        if p_>=10: se=se+[(p_,'OHKO',2)]
    semax=max([p for p,_,_ in se],default=0)
    return dict(D=D,se=sorted(se,reverse=True),semax=semax,se4=se4,E=E,R=R,rb=rb,S=E/rb,w=w,oh=oh,meganote=len(forms)>1)
if __name__=='__main__':
    for r in P:
        A=P[r]
        if A['megas']: print(r,A['k'],[(n,'/'.join(t),'+'.join(a),rate) for n,t,a,rate in A['megas']])
    print({P[r]['k']:P[r]['ab'] for r in P if P[r]['ab'] in ABEFF})
    print('no main ability (<70%):',{P[r]['k']:P[r]['ab_all'] for r in P if not P[r]['ab']})
