# 사이트 목록(하드·일반 카운터) 독립 검증: PokeAPI 상성표·기술 분류 + defall.json 원자료로 규칙을 다시 계산
import csv,json,unicodedata,collections,sys
sys.argv=['x']
from sw import P                      # 메가진화 폼·채용률 결합 결과만 사용
nk=lambda s:unicodedata.normalize('NFKC',s).replace(' ','')
rows=lambda f:list(csv.DictReader(open(f'{f}.csv',encoding='utf-8')))
tja={nk(r['name']):r['type_id'] for r in rows('type_names') if r['local_language_id'] in('1','11')}
eff={(r['damage_type_id'],r['target_type_id']):int(r['damage_factor'])/100 for r in rows('type_efficacy')}
mv={r['id']:r for r in rows('moves')}
ja2id={nk(r['name']):r['move_id'] for r in rows('move_names') if r['local_language_id'] in('1','11')}
aja={nk(r['name']):r['ability_id'] for r in rows('ability_names') if r['local_language_id'] in('1','11')}
TID={k:tja[nk(k)] for k in ['ノーマル','かくとう','ひこう','どく','じめん','いわ','むし','ゴースト','はがね','ほのお','みず','くさ','でんき','エスパー','こおり','ドラゴン','あく','フェアリー']}
NRM,FLY,FAI,FIR,WAT,GRD,ELE,GRS,ICE,GHO,FGT=[TID[k] for k in ['ノーマル','ひこう','フェアリー','ほのお','みず','じめん','でんき','くさ','こおり','ゴースト','かくとう']]
N=json.load(open('defall.json'))
OHKO={'じわれ','ハサミギロチン','つのドリル','ぜったいれいど'}; IGN={'ほうふく','いかりのまえば','ちきゅうなげ','ナイトヘッド','いのちがけ','がむしゃら','カウンター','ミラーコート','メタルバースト'}
IDS=[d['id'] for d in N]; import sw
CONV={a:(NRM,TID[t[1]]) for a,t in sw.CONV.items()}; WB={a:TID[t] for a,t in sw.WB.items()}; BULL={'0128-01':FGT,'0128-02':FIR,'0128-03':WAT}
ABE={'ふゆう':{GRD:0},'もらいび':{FIR:0},'ひらいしん':{ELE:0},'ちくでん':{ELE:0},'そうしょく':{GRS:0},'あついしぼう':{FIR:.5,ICE:.5},'ちょすい':{WAT:0},'よびみず':{WAT:0},'かんそうはだ':{WAT:0},'うなぎのぼり':{GRD:0},'でんきエンジン':{ELE:0},'どしょく':{GRD:0},'こんがりボディ':{FIR:0},'すいほう':{FIR:.5},'たいねつ':{FIR:.5},'きよめのしお':{GHO:.5}}
def moves(a):
    out=[]
    for j,p in N[a-1]['moves']:
        i=ja2id[nk(j)]; m=mv[i]
        if m['damage_class_id']=='1' or j in IGN: continue
        t=m['type_id']
        if j=='ウェザーボール' and a in WB: t=WB[a]
        elif a in CONV and t==CONV[a][0]: t=CONV[a][1]
        if j=='トラバサミ': t=TID['はがね']      # 챔피언스에서 풀→강철로 바뀐 기술 (Serebii 기술표와 일치)
        if j=='レイジングブル': t=BULL.get(IDS[a-1],t)
        out.append((j,t,p,j in OHKO))
    return out
def mainab(D):
    ab=N[D-1]['abilities']
    return ab[0][0] if ab and ab[0][1]>=70 else None
def forms(D):
    base=[TID[t] for t in N[D-1]['forms'][0]['types']]; ab=mainab(D)
    f=[(base,ab)]
    for name,t,abl,rate in P[D]['megas']:
        tt=[TID[x] for x in t]
        if rate>=30 and (tt!=base or (ab in ABE and ab not in abl)): f.append((tt,None))
    return f
def mult(a,j,t,types,ab):
    x=1.0
    for dt in types:
        e=eff[(t,dt)]
        if j=='フリーズドライ' and dt==WAT: e=2
        if a in sw.SCRAPPY and t in(NRM,FGT) and dt==GHO: e=1
        x*=e
    if ab in ABE and a not in sw.MOLD: x*=ABE[ab].get(t,1)
    return x
D_=json.load(open('full.json')); viol=[];n=0;warnmis=[]
for A in D_:
    a=A['r']; ms=moves(a)
    for sec in('hard','gen'):
        for e in A[sec]:
            D=e['r']; n+=1; w2=0;w4=0;oh=0
            for types,ab in forms(D):
                by=collections.defaultdict(float)
                for j,t,p,o in ms:
                    if o: continue
                    x=mult(a,j,t,types,ab)
                    key=(t,j=='フリーズドライ')
                    if x>=4 and p>=5: w4=max(w4,p)
                    if x>=2 and p>=10: by[key]=max(by[key],p)
                w2=max([w2]+list(by.values()))
            base,ab=forms(D)[0]
            for j,t,p,o in ms:
                if o and p>=10 and mult(a,j,t,base,ab)>0: oh=max(oh,p)
            if w4>0 or w2>=25: viol.append((A['k'],sec,P[D]['k'],w2,w4))
            if bool(e['warn'])!=bool(w2>0 or oh>0): warnmis.append((A['k'],sec,P[D]['k'],e['warn'],w2,oh))
            if sec=='hard' and w2>0 and not e['ok']:      # 약점 있는 하드는 실전 확인(✓)이거나 50%+ 기술로 약점을 찔러야 한다
                st=max([mult(D,j,t,ty,ab_) for j,t,p,o in moves(D) if p>=50 and not o for ty,ab_ in forms(a)[:1]]+[0])
                if st<2: viol.append(('hard-with-weak',A['k'],P[D]['k'],w2))
print('entries checked',n,'| rule violations',len(viol),viol[:6],'| warn-flag mismatches',len(warnmis),warnmis[:6])
