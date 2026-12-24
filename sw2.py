import json,collections,statistics,sys
from sw import *
# records (same adjusted metric as the offensive table)
def nrm(s): return s
ON=[d['name'] for d in OLD]; OR={d['name']:d['rank'] for d in OLD}
sc=lambda l,x:11-(l.index(x)+1) if x in l else 0
pool={x for d in OLD for x in d['beat']+d['beaten_by']}
g={(d['rank'],OR[x]):sc(d['beaten_by'],x)-sc(d['beat'],x) for d in OLD for x in pool if x!=d['name']}
mean={OR[x]:statistics.mean(g[d['rank'],OR[x]] for d in OLD[:TOP] if d['name']!=x) for x in pool}
def rec(a,D):
    if (a,D) not in g: return ''
    o=OLD[a-1]; dn=ON[D-1]; adj=g[a,D]-mean[D]
    if adj>=3 and g[a,D]>=2 and dn in o['beaten_by']: return '✓'
    if adj<=-3 and g[a,D]<=-2 and dn in o['beat']: return '⚠'
    return ''
def typesum(a,mode):
    by=collections.defaultdict(list)
    for m in P[a]['mv']:
        if m['c'] in 'PS': by[key(m)].append(m['p'])
    f=(lambda v:min(100,sum(v))) if mode=='sum' else max
    return sorted(((f(v),k) for k,v in by.items()),reverse=True)
def cands(a,mode='sum',th=20,th4=10):
    out=[]
    for D in P:
        if D==a: continue
        e=evalpair(a,D,mode)
        if e['semax']<th and e['se4']<th4: out.append(e)
    return sorted(out,key=lambda e:e['S'])
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'sum'
    diff=0
    for a in P:
        A=P[a]; cs=cands(a,mode)
        ts=typesum(a,'max'); tsum=dict((k,v) for v,k in typesum(a,'sum'))
        print(f"{a} {A['k']} [{'/'.join(TK[t] for t in A['types'])}] w={cs[0]['w']:.2f} | "+' '.join(f"{TK[k.rstrip('*')]}{'*' if '*' in k else ''}{v:.0f}({tsum[k]:.0f})" for v,k in ts))
        oth=[(m['n'],m['p']) for m in A['mv'] if m['c'] in 'OF']
        if oth: print('    special:',oth)
        for e in cs[:6]:
            D=P[e['D']]
            tier='◎' if e['semax']==0 else '○'
            print(f"    {tier}{rec(a,e['D'])} {D['k']} S={e['S']:.2f} E={e['E']:.2f} R={e['R']:.0%} rb={e['rb']:.2f}"+(' se:'+','.join(f"{TK[k.rstrip('*')]}x{mu:g}@{p:.0f}" for p,k,mu in e['se']) if e['se'] else '')+(' OHKO' if e['oh'] else '')+(' [mega-type]' if e['meganote'] else ''))
