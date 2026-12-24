import json,re
from sw import P,C,T,TK,KN,ABEFF
inv={k:i+1 for i,k in enumerate(KN)}
viol=0;n=0
for line in open('table.md'):
    c=[x.strip() for x in line.strip().strip('|').split('|')]
    a=int(c[0]); assert KN[a-1]==c[1]
    # independent display check
    by={}
    for m in P[a]['mv']:
        if m['c'] in 'PS': by[m['t']]=max(by.get(m['t'],0),m['p'])
    exp=' · '.join(f"{TK[t]} {v:.0f}" for t,v in sorted(by.items(),key=lambda x:-x[1]) if v>=10)
    assert exp==c[2],(a,exp,c[2])
    for item in re.split(r',\s*(?![^()]*\))',c[3]):
        nm=re.sub(r'\s*\(.*\)$','',item).replace(' ✓','').strip(); marked='(' in item
        D=inv[nm]; n+=1
        forms=[(P[D]['types'],P[D]['ab'])]+[(t,None) for _,t,_,r in P[D]['megas'] if r>=30 and t!=P[D]['types']]
        worst=0;w4=0
        for types,ab in forms:
            for m in P[a]['mv']:
                if m['c'] not in 'PS': continue
                x=1.0
                for dt in types:
                    e=C[T.index(m['t'])][T.index(dt)]
                    if m['n']=='フリーズドライ' and dt=='みず': e=2
                    if a==57 and m['t'] in('ノーマル','かくとう') and dt=='ゴースト': e=1
                    x*=e
                if ab in ABEFF: x*=ABEFF[ab].get(m['t'],1)
                if x>=2 and m['p']>=10: worst=max(worst,m['p'])
                if x>=4 and m['p']>=5: w4=max(w4,m['p'])
        oh=[m['p'] for m in P[a]['mv'] if m['c']=='O' and m['p']>=10 and not ((m['t']=='じめん' and ('ひこう' in P[D]['types'] or P[D]['ab']=='ふゆう')) or (m['t']=='ノーマル' and 'ゴースト' in P[D]['types']))]
        bad=(worst>=25) or w4>0 or (not marked and (worst>0 or oh)) or (marked and worst==0 and not oh)
        if bad: viol+=1; print('VIOLATION',c[1],'->',item,worst,w4,oh)
print('checked',n,'violations',viol)
