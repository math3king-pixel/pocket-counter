import sys,collections,json
from sw2 import *
MODE,TH,SCAP='max',25,0.75
def recs(a):
    out=[]
    if not hasatk(a): return [],[]
    for D in P:
        if D==a or not hasatk(D): continue
        e=evalpair(a,D,MODE)
        if any(mu>=4 for _,_,mu in e['se']) or any(p>=TH for p,_,_ in e['se']): continue
        if e['S']>SCAP: continue
        e['rec']=rec(a,D); e['tier']='○' if e['se'] else '◎'
        out.append(e)
    good=sorted([e for e in out if e['rec']!='⚠'],key=lambda e:(e['tier']!='◎',e['S']))
    bad=[e for e in out if e['rec']=='⚠']
    return good,bad
def tdisp(a):
    by=collections.defaultdict(float)
    for m in P[a]['mv']:
        if m['c'] in 'PS': by[m['t']]=max(by[m['t']],m['p'])
    return ' · '.join(f"{TK[t]} {v:.0f}" for t,v in sorted(by.items(),key=lambda x:-x[1]) if v>=10)
def cdisp(e):
    s=P[e['D']]['k']+' '+e['tier']+e['rec']
    if e['se']: s+='('+', '.join(('일격기' if k=='OHKO' else TK[k.rstrip('*')])+f" {p:.0f}%" for p,k,mu in e['se'])+')'
    return s
ST={'あくび':'하품','どくどく':'맹독','おにび':'도깨비불','やどりぎのタネ':'씨뿌리기','ねむりごな':'수면가루','さいみんじゅつ':'최면술'}
OH={'じわれ':'땅가르기','ハサミギロチン':'가위자르기'}
if __name__=='__main__':
    N=json.load(open('defall.json'))
    rows=[];cnt=collections.Counter();tiers=collections.Counter();ok=[];bads=[];n3=collections.Counter();allgood=0;full={}
    for a in P:
        good,bad=recs(a); top=good[:3]; full[a]=good
        allgood+=len(good); n3[len(top)]+=1
        for e in top:
            cnt[P[e['D']]['k']]+=1; tiers[e['tier']]+=1
            if e['rec']=='✓': ok.append((P[a]['k'],P[e['D']]['k']))
        bads+=[(P[a]['k'],P[e['D']]['k']) for e in bad]
        rows.append(f"| {a} | {P[a]['k']} | {tdisp(a)} | {', '.join(cdisp(e) for e in top)} |")
    print('\n'.join(rows))
    print('top3 counts',sorted(n3.items()),tiers,'all candidates',allgood,'pairs',70*69)
    print('most recommended',cnt.most_common(12))
    print('confirmed',len(ok),ok)
    print('excluded by records',len(bads),bads)
    print('--status/ohko')
    for d in N:
        st=[(ST[m],p) for m,p in d['moves'] if m in ST and p>=30]+[(OH[m]+'(일격기)',p) for m,p in d['moves'] if m in OH and p>=10]
        if st: print(f"| {P[d['rank']]['k']} | "+', '.join(f"{n} {p:.0f}%" for n,p in st)+" |")
    json.dump({str(a):[dict(D=e['D'],tier=e['tier'],rec=e['rec'],S=round(e['S'],3),E=round(e['E'],3),se=e['se']) for e in g_] for a,g_ in full.items()},open('switchins.json','w'),ensure_ascii=False)
