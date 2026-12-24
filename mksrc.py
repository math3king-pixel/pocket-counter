"""공략 출처 목록(sources.json, 도감 번호-폼 키) 만들기.
입력: 게임위드 육성 글 HTML 폴더(인자 1, 있으면 '苦手なポケモン例'를 gwweak.json으로 추림) + 눈파티 영상에서 확인한 발언"""
import json,re,unicodedata,sys,os,html
nk=lambda s:unicodedata.normalize('NFKC',s).replace(' ','')
N=json.load(open('defall.json',encoding='utf-8'))
REG={'アローラ':'アローラ','ヒスイ':'ヒスイ','ガラル':'ガラル'}
SP={'フラエッテ(えいえん)':'フラエッテ(えいえんのはな)','ケンタロス(コンバット)':'パルデアケンタロス(かくとう)','ケンタロス(ブレイズ)':'パルデアケンタロス(ほのお)','ケンタロス(ウォーター)':'パルデアケンタロス(みず)'}
def key(n):
    n=nk(n); m=re.fullmatch(r'(.+)\((アローラ|ヒスイ|ガラル)\)',n); return m[2]+m[1] if m else SP.get(n,n)
ID={key(d['name']):d['id'] for d in N if d['id']!='0658-01'}
for d in N: ID.setdefault(re.sub(r'\(オス\)$','',key(d['name'])),d['id'])
base=lambda k:re.sub('[XYZ]$','',k[2:]) if k.startswith('メガ') and k not in ID else k
if len(sys.argv)>1:
    G=sys.argv[1]; t=open(G+'/554146.html',encoding='utf-8').read(); W=[]
    page={}
    for n,u in re.findall(r'data-name="([^"]+)" data-url="https://gamewith.jp/pokemon-champions/(\d+)"',t):
        n=nk(html.unescape(n)); i=ID.get(n) or ID.get(base(n)) or ID.get(re.sub(r'\(.*','',n))
        if i: page.setdefault(u,i)
    for u,i in page.items():
        x=re.sub(r'(?s)<(script|style).*?</\1>','',open(f'{G}/{u}.html',encoding='utf-8').read()); x=[y.strip() for y in html.unescape(re.sub(r'<[^>]+>','\n',x)).split('\n') if y.strip()]
        for j,y in enumerate(x):
            if not y.startswith('苦手なポケモン例'): continue
            L=[]
            for z in x[j+1:j+12]:
                z=nk(z); b=base(z)
                if b in ID: L.append(ID[b])
                elif z.startswith('メガ') and len(z)<14 or re.fullmatch('[ァ-ヶー]{3,10}',z): continue      # 챔피언스 목록에 없는 이름
                else: break
            h=next((k for k in range(j-1,-1,-1) if x[k].endswith('型の育成論')),0); reg=[z for z in x[h:h+8] if re.fullmatch('M-[A-D]',z)]
            if L and 'ダブル' not in x[h]: W.append(dict(a=i,u=u,build=x[h],reg=reg,weak=L))
    json.dump(W,open('gwweak.json','w',encoding='utf-8'),ensure_ascii=False)
    print('글',len(page),'목록',len(W),'목록 있는 포켓몬',len({w['a'] for w in W}))
best={}
for e in json.load(open('gwweak.json',encoding='utf-8')):
    now='M-D' in e['reg']
    for q in e['weak']:
        k=(e['a'],q)
        if q!=e['a'] and (k not in best or now and not best[k]['now']): best[k]=dict(a=e['a'],d=q,s='게임위드 공략',now=now,u='https://gamewith.jp/pokemon-champions/'+e['u'])
out=list(best.values()); Y='https://youtu.be/'
for a,L,u,now in (('ラティオス','アシレーヌ グソクムシャ ガブリアス ボーマンダ ミミッキュ ギルガルド バンギラス エースバーン',Y+'ezJE_gKz8Po?t=240',True),('ヒードラン','ラティアス',Y+'QtUvjF22MWs?t=1145',True),('マスカーニャ','グソクムシャ',Y+'X9TyWKfC5bw?t=430',False)):
    for d in L.split(): out.append(dict(a=ID[a],d=ID[d],s='눈파티 영상',now=now,u=u))
json.dump(out,open('sources.json','w',encoding='utf-8'),ensure_ascii=False,indent=0); print(len(out),'현재 규칙',sum(x['now'] for x in out))
