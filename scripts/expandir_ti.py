import json,concurrent.futures,sys,urllib.parse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from coletar import fetch, Links, download
root=Path(__file__).resolve().parents[1]
items=[dict(title='PostgreSQL 18 manual completo PDF',url='https://www.postgresql.org/files/documentation/pdf/18/postgresql-18-A4.pdf',group='referencias')]
for title,url,pattern in [('Engenharia de Software Moderna','https://engsoftmoderna.info/',r'cap\d+\.html'),('Twelve Factor detalhado','https://12factor.net/pt_br/',r'/pt_br/[a-z-]+')]:
 try:
  raw,_,_=fetch(url); p=Links();p.feed(raw.decode('utf8','replace'));import re
  for label,href in p.links:
   full=urllib.parse.urljoin(url,href)
   if urllib.parse.urlparse(full).netloc==urllib.parse.urlparse(url).netloc and re.search(pattern,full):items.append(dict(title=title+' · '+label,url=full.split('#')[0],group='referencias'))
 except Exception as e:print(title,e,flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:result=list(pool.map(download,{x['url']:x for x in items}.values()))
# Ler o catálogo apenas ao concluir para preservar downloads de outro lote.
path=root/'seeds/biblioteca.json';existing=json.loads(path.read_text()); merged={x['url']:x for x in existing+result};path.write_text(json.dumps(list(merged.values()),ensure_ascii=False,indent=2));print('Novos materiais',len(result),'Falhas',[x['title'] for x in result if x['status']!='baixado'])
