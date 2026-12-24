from fin import *
def cd(e):
    s=P[e['D']]['k']+(' ✓' if e['rec']=='✓' else '')
    if e['se']: s+=' ('+', '.join(('일격기' if k=='OHKO' else TK[k.rstrip('*')])+f" {p:.0f}%" for p,k,mu in e['se'])+')'
    return s
out=[]
for a in P:
    good,bad=recs(a)
    out.append(f"| {a} | {P[a]['k']} | {tdisp(a)} | {', '.join(cd(e) for e in good[:3])} |")
open('table.md','w').write('\n'.join(out))
print('\n'.join(out))
