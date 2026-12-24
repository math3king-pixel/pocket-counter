"""PokeAPI + 챔피언스 기술표로 extra.json(종족값·특성 설명·기술 수치)을 만든다.
실행: python -X utf8 extra.py
자료: PokeAPI CSV(github.com/PokeAPI/pokeapi), champ_moves.json(serebii.net/pokemonchampions/moves.shtml)"""
import csv,json,collections,re,unicodedata
import sw
nk=lambda s:unicodedata.normalize('NFKC',s)
rows=lambda f:list(csv.DictReader(open(f+'.csv',encoding='utf-8')))
def names(f,key):
    ja={nk(x['name']):x[key] for x in rows(f) if x['local_language_id']=='1'}
    ko={x[key]:x['name'] for x in rows(f) if x['local_language_id']=='3'}
    return ja,ko
MJ,MK=names('move_names','move_id'); AJ,AK=names('ability_names','ability_id'); AJ['とくじょう']='toku'; AK['toku']='특상'
def flavor(f,key):
    # 스칼렛·바이올렛(25) 이하 최신 문장 우선. 24·30은 실시간/액션 게임이라 뒤로 미룬다
    rank=lambda v:v if v<=25 and v!=24 else -1
    best={}
    for x in rows(f):
        v=rank(int(x['version_group_id'])); i=x[key]
        if i not in best or v>best[i][0]: best[i]=(v,re.sub(r'\s+',' ',x['flavor_text']).strip())
    return {i:t for i,(v,t) in best.items()}
MF=flavor('move_flavor_text_ko','move_id'); AF=flavor('ability_flavor_text_ko','ability_id')
# PokeAPI에 한국어 설명이 아직 없는 챔피언스 신규 특성 (영문 설명을 옮김)
AF_NEW={'ほのおのたてがみ':'불꽃타입 기술의 위력이 1.5배가 된다.','うなぎのぼり':'땅 위에 있지 않게 되어 땅타입 기술, 압정뿌리기, 독압정, 끈적끈적네트 상태의 효과를 받지 않는다. 공격으로 상대를 쓰러뜨리면 자신의 가장 높은 능력이 1단계 올라간다.','かんつうドリル':'접촉 기술을 사용할 때 상대의 방어 효과를 무시하고 본래 데미지의 1/4만큼 데미지를 준다. 상대의 방어 효과 이외에는 발동된다.','とびだすハバネロ':'기술로 데미지를 입으면 상대를 화상 상태로 만든다.','ドラゴンスキン':'노말타입 기술이 드래곤타입이 되며 위력이 1.2배가 된다.','とくじょう':'등장 시 특수공격이 1단계 올라간다.','メガソーラー':'날씨가 쾌청이 아니어도 쾌청일 때처럼 기술을 쓸 수 있다.','はどうのぼうご':'접촉하는 기술로 받는 데미지가 절반이 된다.'}
AB_CH={'どくぼうそう':'챔피언스에서는 독 상태일 때 물리 기술 위력이 2배(본가 1.5배)입니다.'}
MV_CH={'いわなだれ':'명중 90→95, 풀죽음 확률 30→20%','であいがしら':'위력 90→100','ゴールドラッシュ':'명중 100→95, 특수공격이 2단계 하락(본가 1단계)',
'せいちょう':'노말→풀 타입','ムーンフォース':'특수공격 하락 확률 30→10%','アイアンヘッド':'풀죽음 확률 30→20%','フェイタルクロー':'상태 이상 확률 50→30%'}
TKO=dict(zip('normal fire water electric grass ice fighting poison ground flying psychic bug rock ghost dragon dark steel fairy'.split(),sw.TK.values()))
CK={'physical':'물리','special':'특수','other':'변화'}
CM=json.load(open('champ_moves.json',encoding='utf-8'))
PA={r['id']:r for r in rows('moves')}
def change(m,i,c):
    """본가(PokeAPI)와 다른 챔피언스 수치"""
    if m in MV_CH: return {'n':MV_CH[m]}
    o=PA[i]; TI='normal fighting flying poison ground rock bug ghost steel fire water grass electric psychic ice dragon dark fairy'.split(); L=[]
    ot=TI[int(o['type_id'])-1]
    if ot!=c['type']: L.append(f"{TKO[ot]}→{TKO[c['type']]} 타입")
    if o['power'] and c['power'].isdigit() and int(c['power'])>1 and o['power']!=c['power']: L.append(f"위력 {o['power']}→{c['power']}")
    if o['accuracy'] and c['acc'].isdigit() and c['acc']!='101' and o['accuracy']!=c['acc']: L.append(f"명중 {o['accuracy']}→{c['acc']}")
    return {'n':', '.join(L)} if L else {}
moves={}
for d in sw.N:
    for m,_ in d['moves']:
        i=MJ[nk(m)]; c=CM[i]
        moves[MK[i]]=dict(t=TKO[c['type']],c=CK[c['cat']],p=None if c['power']=='--' else int(c['power']),a=None if c['acc'] in('101','--') else int(c['acc']),pp=int(c['pp']),d=MF[i],**change(m,i,c))
assert set(MV_CH)<={m for d in sw.N for m,_ in d['moves']}
st=collections.defaultdict(dict)
for x in rows('pokemon_stats'): st[x['pokemon_id']][int(x['stat_id'])]=int(x['base_stat'])
PK=[(p['identifier'],p['species_id'],[st[p['id']][k] for k in range(1,7)],int(p['weight'])/10) for p in rows('pokemon')]
GEN={x['pokemon_species_id']:x['genus'] for x in rows('pokemon_species_names') if x['local_language_id']=='3'}
abil=lambda a:dict(k=AK[AJ[nk(a)]],d=AF.get(AJ[nk(a)]) or AF_NEW[a],**({'n':AB_CH[a]} if a in AB_CH else {}))
mons={}; NOAPI=[]
for d in sw.N:
    r=d['rank']; sp=str(int(d['id'].split('-')[0])); f0=d['forms'][0]
    c=[p for p in PK if p[1]==sp]
    assert any(p[2]==f0['stats'] for p in c),d['name']      # 원자료와 PokeAPI 종족값 대조
    short=re.sub(r'^(유대변화|영원의 꽃) |\(.*\)|[♂♀]','',sw.KN[r-1])
    fm=[]
    for f in d['forms'][1:]:
        if f['name'].startswith('メガ'):
            suf={'Ｘ':'x','Ｙ':'y','Ｚ':'z'}.get(f['name'][-1],'')
            p=[p for p in c if '-mega' in p[0] and p[0].endswith('-'+(suf or 'mega')) and p[2]==f['stats']] or [(None,None,f['stats'],0)]; p=p[0]
            if p[0] is None: NOAPI.append(f['name'])
            rate=next(x[3] for x in sw.P[r]['megas'] if x[0]==f['name'])
            nm='메가'+short+suf.upper()
        elif f['name']=='ブレードフォルム':
            p,=[p for p in c if p[0]=='aegislash-blade']; rate=None; nm='블레이드폼'
        else: raise SystemExit('모르는 폼 '+f['name'])
        fm.append(dict(k=nm,s=p[2],t=[sw.TK[t] for t in f['types']],ab=[abil(a) for a in f['abilities']],r=None if rate is None else round(rate)))
    mons[r]=dict(g=GEN[sp],w=f0['weight'],s=f0['stats'],ab=[dict(abil(a),r=round(p)) for a,p in d['abilities']],f=fm,
        mv=[[MK[MJ[nk(m)]],round(p)] for m,p in d['moves']],sc=round(dict(d['items']).get('こだわりスカーフ',0)))
json.dump(dict(moves=moves,mons=mons),open('extra.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('PokeAPI에서 못 찾은 메가(통계 사이트 값 사용)',NOAPI)
print(len(mons),'마리',len(moves),'기술',sum(len(m['f']) for m in mons.values()),'폼')
