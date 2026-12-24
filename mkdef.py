"""배틀 데이터베이스 Markdown(pokedb_md/) → defall.json(채용률) · all.json(쓰러뜨린/쓰러진 기록) · movetab.json(기술 타입·분류)"""
import re,json,csv,unicodedata
nk=lambda s:unicodedata.normalize('NFKC',s)
order=re.findall(r'\| (\d+) \| \[(.+?)\]\(.*?\| (\d{4}-\d\d) \|',open('pokedb_md/_list.md',encoding='utf-8').read())
SP={r['pokemon_species_id']:r['name'] for r in csv.DictReader(open('pokemon_species_names.csv',encoding='utf-8')) if r['local_language_id']=='3'}
KO={'0658-01':'유대변화 개굴닌자','0670-05':'영원의 꽃 플라엣테','0479-01':'히트로토무','0479-02':'워시로토무','0479-03':'프로스트로토무','0479-04':'스핀로토무','0479-05':'커트로토무',
'0128-01':'팔데아 켄타로스(컴뱃)','0128-02':'팔데아 켄타로스(블레이즈)','0128-03':'팔데아 켄타로스(워터)','0711-00':'펌킨인(중)','0711-01':'펌킨인(소)','0711-02':'펌킨인(대)','0711-03':'펌킨인(특대)',
'0745-00':'루가루암(한낮)','0745-01':'루가루암(한밤중)','0745-02':'루가루암(황혼)','0849-00':'스트린더(하이)','0849-01':'스트린더(로우)','0931-00':'시비꼬(그린)','0931-02':'시비꼬(옐로)',
'0978-00':'싸리용(젖힌)','0978-01':'싸리용(늘어진)','0978-02':'싸리용(뻗은)','0678-00':'냐오닉스♂','0678-01':'냐오닉스♀','0876-00':'에써르♂','0876-01':'에써르♀','0902-00':'대쓰여너♂','0902-01':'대쓰여너♀'}
REG={'アローラ':'알로라','ヒスイ':'히스이','ガラル':'가라르'}
def ko(k,n):
    if k in KO: return KO[k]
    m=re.search(r'\((アローラ|ヒスイ|ガラル)\)',n); return (REG[m[1]]+' ' if m else '')+SP[str(int(k[:4]))]
D=[];O=[];T={}
for r,n,k in order:
    t=open(f'pokedb_md/{k}.md',encoding='utf-8').read(); r=int(r)
    def tab(h):
        m=re.search(r'(?s)\n## '+re.escape(h)+r'[^\n]*\n(.*?)(?=\n## |\Z)',t)
        return [[y.strip() for y in x.split('|')[1:-1]] for x in (m[1] if m else '').split('\n') if x.startswith('|')][2:]
    def lst(h):
        m=re.search(r'(?s)\n## '+re.escape(h)+r'\n(.*?)(?=\n## |\Z)',t); return re.findall(r'(?m)^\d+\. (.+?)\s*$',m[1]) if m else []
    pc=lambda s:float(s.rstrip('%'))
    fm=[dict(name=x[0],types=x[1].split(' / '),abilities=x[9].split('、'),stats=[int(v) for v in x[2:8]],weight=float(x[11].rstrip('kg'))) for x in tab('基本データ')]
    if k=='0964-00': fm=fm[::-1]                                  # 돌핀맨: 실전에서 싸우는 마이티폼을 기준으로
    else: fm=[f for i,f in enumerate(fm) if not i or f['name'].startswith('メガ') or 'ブレード' in f['name']]
    if len(fm)>1 and 'ブレード' in fm[1]['name']: fm[1]['name']='ブレードフォルム'
    if k=='0964-00': fm=fm[:1]
    for x in tab('採用技'): T[x[1]]=[x[3],x[4],x[5],x[6]]
    nat=[(re.sub('（.*','',x[1]),pc(x[2])) for x in tab('能力補正')]
    D.append(dict(rank=r,id=k,name=n,ko=ko(k,n),forms=fm,moves=[[x[1],pc(x[2])] for x in tab('採用技')],abilities=[[x[1],pc(x[2])] for x in tab('特性')],
      items=[[x[1],pc(x[2])] for x in tab('持ち物')],natures=nat,ev=[[x[1],pc(x[2])] for x in tab('能力ポイント配分')][:3],ko_moves=[[x[1],pc(x[2])] for x in tab('倒した技')]))
    O.append(dict(rank=r,id=k,name=n,beat=lst('倒したポケモン'),beaten_by=lst('倒されたポケモン')))
names={d['name'] for d in D}; un={x for o in O for x in o['beat']+o['beaten_by']}-names
assert len(D)==len({d['ko'] for d in D}),'이름 겹침'; assert not un,un
for f,x in(('defall.json',D),('all.json',O),('movetab.json',T)): json.dump(x,open(f,'w',encoding='utf-8'),ensure_ascii=False)
print(len(D),'마리',len(T),'기술','기록 없는',[d['ko'] for d,o in zip(D,O) if not o['beat']],'특성 없는',[d['ko'] for d in D if not d['abilities']],'도구 없는',[d['ko'] for d in D if not d['items']])
