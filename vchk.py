# 독립 검증: data.json의 칩(기술 타입·배율·채용률)을 PokeAPI 원본 표로 다시 계산해 비교
import csv,json,unicodedata,collections,re
nk=lambda s:unicodedata.normalize('NFKC',s).replace(' ','')
rows=lambda f:list(csv.DictReader(open(f'{f}.csv',encoding='utf-8')))
tn={r['type_id']:r['name'] for r in rows('type_names') if r['local_language_id']=='3'}
eff={(tn[r['damage_type_id']],tn[r['target_type_id']]):int(r['damage_factor'])/100 for r in rows('type_efficacy') if r['damage_type_id'] in tn and r['target_type_id'] in tn}
mv={r['id']:r for r in rows('moves')}
ko2id={};ja2id={}
for r in rows('move_names'):
    if r['local_language_id']=='3': ko2id[nk(r['name'])]=r['move_id']
    if r['local_language_id'] in('1','11'): ja2id[nk(r['name'])]=r['move_id']
id2ko={v:k for k,v in ko2id.items()}
D=json.load(open('full.json')); R={d['r']:d for d in D}
N=json.load(open('defall.json'))
N={ (x.get('rank') or i+1):x for i,x in enumerate(N)} if isinstance(N,list) else N
def M(t,types):
    m=1
    for y in types: m*=eff[(t,y)]
    return m
fm={0:'무효',0.25:'¼',0.5:'½',1:'1',2:'2',4:'4'}
unk=set();tdiff=collections.Counter();mdiff=collections.defaultdict(list);pdiff=[];cnt=0
def adopt(r):
    out={}
    for j,p in N[r]['moves']:
        i=ja2id.get(nk(j))
        out[id2ko.get(i,j)]=p
    return out
AD={r:adopt(r) for r in R}
for a in D:
    for sec in('hard','gen','face','trap'):
        for e in a[sec]:
            d=R[e['r']]
            for kind,chips,atk,dfn in(('def',e['chips'],a,d),('rep',e['rep'],d,a)):
                for name,typ,mult,pct in chips:
                    cnt+=1
                    i=ko2id.get(nk(name))
                    if not i: unk.add(name);continue
                    pt=tn[mv[i]['type_id']]
                    if pt!=typ: tdiff[(atk['k'],name,pt,typ)]+=1
                    exp=fm[M(typ,dfn['t'])]
                    if exp!=mult: mdiff[(kind,atk['k'],name,typ,dfn['k'],'/'.join(dfn['t']),exp,mult)].append(a['k'])
                    ap=AD[atk['r']].get(nk(name))
                    if ap is None or round(ap)!=pct: pdiff.append((atk['k'],name,ap,pct))
print('chips checked',cnt,'| unknown move names',unk)
print('TYPE differs from PokeAPI (attacker, move, pokeapi, shown):')
for k,v in sorted(tdiff.items()): print('  ',k,v)
print('PCT differs:',len(pdiff),pdiff[:8])
print('MULT differs from plain type chart on base typing:',len(mdiff))
g=collections.defaultdict(list)
for k in mdiff: g[(k[0],k[4],k[5])].append((k[1],k[2],k[3],k[6],'->',k[7]))
for k,v in sorted(g.items()): print('  ',k,sorted(set(v))[:12])
print('--- collapsed: (kind, defender, typing) : movetype exp->shown [n pairs] ---')
c=collections.defaultdict(lambda: collections.Counter())
for k,v in mdiff.items(): c[(k[0],k[4],k[5])][(k[3],k[6],k[7],'Scrappy' if k[1]=='이어롭' else 'FD' if k[2]=='프리즈드라이' else '')]+=len(v)
for k,v in sorted(c.items()): print(k,' '.join(f"{t}:{a}→{b}{'('+n+')' if n else ''}×{q}" for (t,a,b,n),q in sorted(v.items())))
