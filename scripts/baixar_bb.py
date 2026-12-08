import sys,json,concurrent.futures,urllib.parse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from coletar import fetch,Links,download
root=Path(__file__).resolve().parents[1];page='https://cesgranrio.org.br/concurso/banco-do-brasil-bb-01-2022/'
raw,_,_=fetch(page);p=Links();p.feed(raw.decode('utf8','replace'));items=[]
for title,url in p.links:
 if 'TECNOLOGIA' in title.upper() and ('GABARITO 1' in title.upper() or 'ALTERADOS' in title.upper()):items.append(dict(title='BB 2023 · '+title,url=urllib.parse.quote(url,safe=':/?=&%'),group='provas',discovery_source=page))
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:result=list(pool.map(download,items))
p=root/'dados/biblioteca.json';old=json.loads(p.read_text());merged={x['url']:x for x in old+result};p.write_text(json.dumps(list(merged.values()),ensure_ascii=False,indent=2));print([(x['title'],x['status']) for x in result])
