import csv,json,unicodedata
def load(f,key):
    ja={};ko={}
    for r in csv.DictReader(open(f'{f}.csv',encoding='utf-8')):
        i=r[key]
        if r['local_language_id']=='1': ja[i]=r['name']
        if r['local_language_id']=='3': ko[i]=r['name']
    return {unicodedata.normalize('NFKC',ja[i]):ko[i] for i in ja if i in ko}, ja, ko
MVK,_,_=load('move_names','move_id')
ABK,_,_=load('ability_names','ability_id')
ITK,_,_=load('item_names','item_id')
SPK,_,_=load('pokemon_species_names','pokemon_species_id')
ABK['とくじょう']='특상'      # PokeAPI에 없음. 게임 한국어 텍스트의 표기
def nk(s): return unicodedata.normalize('NFKC',s)
if __name__=='__main__':
    N=json.load(open('defall.json'))
    mv={m for d in N for m,_ in d['moves']}|{m for d in N for m,_ in d['ko_moves']}
    miss=[m for m in sorted(mv) if nk(m) not in MVK]
    print('moves',len(mv),'missing',miss)
    ab={a for d in N for a,_ in d['abilities']}|{a for d in N for f in d['forms'] for a in f['abilities']}
    print('abil missing',[a for a in sorted(ab) if nk(a) not in ABK])
    it={i for d in N for i,_ in d['items']}
    print('item missing',[a for a in sorted(it) if nk(a) not in ITK])
    import re
    from sw import KN
    for d in N:
        base=re.sub(r'\s*[\(（:].*$','',d['name']).replace('ウォッシュ','').replace('ヒート','')
        print(d['rank'],d['name'],'->',SPK.get(nk(base),'??'),'| mine:',KN[d['rank']-1])
