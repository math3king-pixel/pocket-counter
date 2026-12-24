"""대면 카운터의 '압박형' 선정. D가 a보다 빠르고, 주력 공격 기술로 약점을 크게 찌르는지 본다.
피해량은 후보를 거르는 어림값이다: Lv.50, 공격 쪽은 능력 포인트 32·성격 보정 없음, 받는 쪽은 투자 없음, 도구·날씨 없음, 평균 난수."""
import json
from sw import P,N,mult,ABEFF,CONV,hasatk
from names import MVK,nk
EX=json.load(open('extra.json',encoding='utf-8')); MV_=EX['moves']; MON=EX['mons']
RATE,DMG,ACC,CAP=50,.6,75,4          # 기술 채용률 50%↑, HP 60%↑ 피해, 명중 75↑, 사용률 높은 순으로 페이지당 최대 4마리 추가
HITS={'スケイルショット':3,'つららばり':3,'みずしゅりけん':3,'ダブルウイング':2}   # 연속 기술 평균 횟수
TOTAL={'トリプルアクセル':120}
SKIP={'だいばくはつ','であいがしら','ねこだまし','ふいうち','はかいこうせん'}      # 한 번뿐이거나 조건이 붙는 기술
def forms(x):
    """(종족값, 타입, 무효 특성) 목록. 메가진화 50% 이상이면 메가 모습을 마지막에 둔다"""
    A=P[x]; out=[(A['stats'],A['types'],A['ab'])]
    for (n,t,abl,r),f in zip(A['megas'],[f for f in MON[str(x)]['f'] if f['r'] is not None]):
        if r>=50: out.append((f['s'],t,abl[0]))
    return out
def damage(D,m,a):
    """D의 기술 m이 a의 HP에서 깎는 비율. a의 메가 전후 가운데 덜 아픈 쪽"""
    st,ty,ab=forms(D)[-1]; w=TOTAL.get(m['n']) or (MV_[MVK[nk(m['n'])]]['p'] or 0)*HITS.get(m['n'],1)
    phys=m['c']=='P'; atk=st[2 if m['n']=='ボディプレス' else 1 if phys else 3]+52
    if ab=='ちからもち' and phys: atk*=2
    pro=dict(N[D-1]['abilities']); pro=max(pro.get('へんげんじざい',0),pro.get('リベロ',0))>=70
    stab=(2 if ab=='てきおうりょく' else 1.5) if m['t'] in ty or pro else 1
    if D in CONV and MV_[MVK[nk(m['n'])]]['t']=='노말': stab*=1.2          # 스카이스킨·페어리스킨
    if ab=='テクニシャン' and w<=60: w*=1.5
    if m['n']=='トリックフラワー': w*=1.5                                       # 반드시 급소
    if m['n']=='ソーラービーム' and ab not in('ひでり','メガソーラー'): return 0      # 쾌청이 아니면 한 턴 모아야 한다
    best=9
    for s,t,b in forms(a):
        df=s[2 if phys or m['n']=='サイコショック' else 4]+20
        u=mult(D,m,t,b if b in ABEFF else None)
        if b=='マルチスケイル': u*=.5
        best=min(best,(22*w*atk/df/50+2)*stab*u*.925/(s[0]+75) if mult(D,m,t,b if b in ABEFF else None)>=2 else 0)
    return best
def press(D,a):
    """압박형이면 (피해 비율, 기술) 아니면 None"""
    if D==a or forms(D)[-1][0][5]<=max(f[0][5] for f in forms(a)): return None
    c=[(damage(D,m,a),m) for m in P[D]['mv'] if m['c'] in 'PS' and m['p']>=RATE and m['n'] not in SKIP and (MV_[MVK[nk(m['n'])]]['a'] or 100)>=ACC]
    c=[x for x in c if x[0]>=DMG]
    return max(c,key=lambda x:x[0]) if c else None
