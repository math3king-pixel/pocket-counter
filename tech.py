"""기술 상성(하품·도발·기합의띠 역전 등) 자료. 만들기: python -X utf8 tech.py (match.py 뒤에)
tech.bin = N×N 표 2장: 상대가 단단하게 육성했을 때의 내 최대 피해 %(uint8), 표시(uint8: 1 약점 찌름, 2 접촉, 4 연속기, 8 선공기 통함, 16·32 단단한 형태 번호)
tech.json = 포켓몬별 변화기술·도구·특성·상태이상 면역. mist.json = 미스트필드를 배우는 포켓몬(Serebii 챔피언스 기술 도감)"""
import json,math
from match import *
N_=len(N); R_=range(1,N_+1); MIST=set(json.load(open('mist.json')))
T1=lambda a,d:table(a,d) if hasatk(a) else (0,255,0,0,0,0,0,255)
def variants(d):
    """(이름, 채용률, 바꾼 자료): 방어 투자형, 특방 투자형, 돌격조끼"""
    o=[]
    for k,t in(('B','방어'),('D','특방')):
        L=[e for e in d['ev'] if any(x[0]==k and int(x[1:])>=20 for x in e[0].split())]; p=sum(e[1] for e in L)
        if p<10: continue
        n=[x for x in d['natures'] if NATV.get(x[0],('',''))[0]==k and x[1]>=10]
        o.append((f'{t} 투자형',round(p),{**d,'ev':[L[0]]+d['ev'],'natures':n[:1]+d['natures']}))
    v=[x for x in d['items'][1:] if x[0]=='とつげきチョッキ' and x[1]>=10]
    if v: o.append(('돌격조끼',round(v[0][1]),{**d,'items':v+d['items']}))
    return o
IM={'잠듦':({'ふみん','やるき','スイートベール','きよめのしお','リーフガード'},set()),'화상':({'みずのベール','すいほう','ねつこうかん','きよめのしお'},{'ほのお'}),'독':({'めんえき','きよめのしお','ポイズンヒール'},{'どく','はがね'}),
 '마비':({'じゅうなん','きよめのしお'},{'でんき','じめん'}),'씨':({'そうしょく'},{'くさ'}),'가루':({'ぼうじん','そうしょく'},{'くさ'}),'도발':({'どんかん','アロマベール'},set()),'앙코르':({'アロマベール'},set())}
out={}; V=bytearray(N_*N_); F=bytearray(N_*N_); u8=lambda v:min(255,round(v*100))
T={(i,j):T1(i,j) for i in R_ for j in R_}
for d in N:
    j=d['rank']; b=B[j]; vs=variants(d); keep=b; low={i:(T[i,j][0],0) for i in R_}
    for n,(_,_,nd) in enumerate(vs,1):
        B[j]=build(nd)
        for i in R_:
            if i!=j:
                y=T1(i,j)[0]
                if y<low[i][0]-.005: low[i]=(y,n)
    B[j]=keep
    for i in R_:
        k=(i-1)*N_+j-1; V[k]=u8(low[i][0]); m=T[i,j][1]; f=low[i][1]<<4
        if m<255:
            x=next(z for z,w in B[i].mv if w==m); n=x['n']; fl=FLAG.get(n,())
            if mult(i,x,b.forms[-1][1],b.forms[-1][2] if b.forms[-1][2] in ABEFF else None)>=2: f|=1
            if 'contact' in fl and B[i].forms[-1][2]!='えんかく': f|=2
            if n in MULTI: f|=4
        if T[i,j][2]>0: f|=8
        F[k]=f
    ab={b.forms[0][2],b.forms[-1][2]}; ty=set(b.forms[0][1]); im=[k for k,(a,t) in IM.items() if ab&a or ty&t]
    if 'おうごんのからだ' in ab or 'マジックミラー' in ab: im=list(IM)
    if b.forms[0][2]=='ポイズンヒール' or 'マジックガード' in ab: im+=['독']
    tab=json.load(open('movetab.json',encoding='utf-8')) if j==1 else tab
    st=[[MVK[nk(a)],round(p)] for a,p in d['moves'] if p>=5 and tab.get(a,['',''])[1]=='変化']
    dex=d['id'][:4]; mist=dex in MIST and (dex!='0038' or 'フェアリー' in ty)
    out[j]=dict(k=P[j]['k'],m=[MVK.get(nk(a),a) for a,_ in d['moves']],s=st,i=[[ITK.get(nk(a),a),round(p)] for a,p in d['items'] if p>=8 and 'ナイト' not in a],a=[x['k'] for x in MON[str(j)]['ab'] if (x.get('r') or 0)>=40]+([x['k'] for f in MON[str(j)]['f'] for x in f.get('ab') or []][:1] if b.mega else []),
        a2=[x['k'] for f in MON[str(j)]['f'] for x in f.get('ab') or []][:1] if b.mega else [x['k'] for x in MON[str(j)]['ab'] if (x.get('r') or 0)>=40],im=sorted(set(im)),g=int(not('ひこう' in ty or 'ふゆう' in ab)),dk=int('あく' in ty),ph=int(b.ph),mist=int(mist),v=[[a,p] for a,p,_ in vs],bulk=int(b.item=='とつげきチョッキ'),ch=int(b.item in('こだわりハチマキ','こだわりメガネ','こだわりスカーフ')))
# 킬가르도: 공격한 뒤 블레이드폼일 때 받는 피해
a=next(d['rank'] for d in N if d['id']=='0681-00'); b=B[a]; s=MON[str(a)]['f'][0]['s']; ev={x[0]:int(x[1:]) for x in N[a-1]['ev'][0][0].split()}; up,dn=NATV[N[a-1]['natures'][0][0]]
v,ty,ab=b.forms[-1]; w=list(v)
for i,k in((2,'B'),(4,'D')): w[i]=math.floor((s[i]+20+ev.get(k,0))*(1.1 if k==up else .9 if k==dn else 1))
b.forms[-1]=(w,ty,ab); bl=[]
for i in R_: y=T1(i,a); bl.append([u8(y[0]),y[1]])
open('tech.bin','wb').write(bytes(V+F)); json.dump(dict(r=out,blade=dict(r=a,d=bl)),open('tech.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('킬가르도',v,w,'미스트필드',sum(x['mist'] for x in out.values()),'변형',sum(len(x['v']) for x in out.values()))
