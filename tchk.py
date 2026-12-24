# 설명 문장 안의 "이름(NN%)" 표기가 원자료 채용률과 맞는지 독립 확인
import csv,json,re,unicodedata,collections
nk=lambda s:unicodedata.normalize('NFKC',s).replace(' ','')
rows=lambda f:list(csv.DictReader(open(f'{f}.csv',encoding='utf-8')))
ko={};ja={}
for r in rows('move_names'):
    if r['local_language_id']=='3': ko[r['move_id']]=nk(r['name'])
    if r['local_language_id'] in('1','11'): ja[nk(r['name'])]=r['move_id']
N=json.load(open('defall.json')); D=json.load(open('full.json')); R={d['r']:d for d in D}
AD={i+1:{ko[ja[nk(j)]]:p for j,p in x['moves']} for i,x in enumerate(N)}
pat=re.compile(r'([가-힣A-Za-z0-9♂♀]+)\((\d+)%\)')
bad=collections.Counter();n=0;other=collections.Counter()
def chk(text,rs):
    global n
    for name,p in pat.findall(text):
        n+=1; p=int(p)
        hit=[r for r in rs if name in AD[r] and round(AD[r][name])==p]
        if hit: continue
        if name in('메가진화','도구') or any(name==R[r]['k'].split(' ')[-1] for r in rs): other[name]+=1; continue
        bad[(name,p,tuple(R[r]['k'] for r in rs))]+=1
for a in D:
    for t in a['plan']: chk(t,[a['r']])
    for s in('hard','gen','face','trap'):
        for e in a[s]:
            for f in('why','atk','care'):
                for t in e[f]: chk(t,[a['r'],e['r']])
print('mentions checked',n,'| not matching adoption data',len(bad),list(bad.items())[:8])
print('non-move mentions (checked separately):',dict(other))
