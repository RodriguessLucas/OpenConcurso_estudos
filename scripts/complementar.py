import json,sys,concurrent.futures
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from coletar import download
root=Path(__file__).resolve().parents[1]; path=root/'dados/biblioteca.json'; data=json.loads(path.read_text())
for x in data:
 if x['title']=='Docker conceitos': x['url']='https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/'
 if x['title'].startswith('BNDES 2024'):
  url=x['url'].lower()
  x['title']+= ' · Padrão de resposta' if 'resposta' in url else ' · Discursiva' if 'discursiva' in url else ' · Gabarito definitivo' if 'gabarito' in url else ' · Objetiva' if 'objetiva' in url else ''
extra=[('Algoritmos livro aberto Jeff Erickson','https://jeffe.cs.illinois.edu/teaching/algorithms/book/Algorithms-JeffE.pdf'),('Sistemas operacionais OSTEP processos','https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-intro.pdf'),('Redes TCP IP RFC 9293','https://www.rfc-editor.org/rfc/rfc9293.txt'),('Docker imagens','https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-an-image/'),('Português apoio Manual de Redação Presidência 2018','https://www.gov.br/cidades/pt-br/midia/documentos/pdf/manualderedacao.pdf/@@download/file'),('Matemática apoio OBMEP contagem e probabilidade','https://www.obmep.org.br/docs/apostila2.pdf')]
tasks=[x for x in data if x['status']=='pendente']+[dict(title=t,url=u,group='referencias') for t,u in extra if u not in {x['url'] for x in data}]
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
 for x in pool.map(download,tasks):
  data=[old for old in data if old['title']!=x['title']];data.append(x)
path.write_text(json.dumps(data,ensure_ascii=False,indent=2)); print('Baixados',sum(x['status']=='baixado' for x in data));print('Pendentes',[(x['title'],x.get('error')) for x in data if x['status']!='baixado'])
