"""Descobre PDFs em páginas públicas, baixa de domínios oficiais e atualiza o catálogo."""
import json,sys,concurrent.futures,urllib.parse,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from coletar import fetch,Links,download
root=Path(__file__).resolve().parents[1]
pages=[
 ('BCB 2024','https://www.concursosdobrasil.com.br/concurso/banco-central-24','cebraspe'),
 ('SERPRO 2023','https://www.concursosdobrasil.com.br/concurso/serpro-23','cebraspe'),
 ('CNU 2024 Bloco 2','https://www.gov.br/gestao/pt-br/concursonacional/caderno-de-provas/tarde','cnu-prova'),
 ('CNU 2024 Bloco 2','https://www.gov.br/gestao/pt-br/concursonacional/gabaritos-finais/gabaritos-finais','cnu-gab'),
 ('CAIXA 2024','https://www.caixa.gov.br/sobre-a-caixa/trabalhe-na-caixa/Paginas/default.aspx','caixa'),
 ('BB 2023','https://www1.folha.uol.com.br/mercado/2023/04/gabarito-do-concurso-do-banco-do-brasil-e-divulgado.shtml','bb')]
def discover(entry):
 title,page,kind=entry
 try:
  raw,_,_=fetch(page);p=Links();p.feed(raw.decode('utf8','replace'));items=[]
  for label,href in p.links:
   url=urllib.parse.urljoin(page,href);decoded=urllib.parse.unquote(url).lower();text=(label+' '+decoded).lower();host=urllib.parse.urlparse(url).hostname or ''
   if kind=='cebraspe': include=host=='cdn.cebraspe.org.br' and '.pdf' in decoded and any(w in text for w in ['prova objetiva','prova discursiva','padrão','padrao','gabarito definitivo','justificativas']) and not any(w in text for w in ['preliminar','consulta individual'])
   elif kind=='cnu-prova':include=host=='www.gov.br' and '.pdf' in decoded and ('tecnologia' in text or 'prova 10' in text)
   elif kind=='cnu-gab':include=host=='www.gov.br' and '.pdf' in decoded and ('tarde' in text or label.strip()=='Bloco 2')
   elif kind=='caixa':include=host.endswith('caixa.gov.br') and '.pdf' in decoded and any(w in text for w in ['gabarito','prova']) and ('2024' in text or '2021' in text)
   else:include=any(host.endswith(h) for h in ['cesgranrio.org.br','bb.com.br']) and '.pdf' in decoded and ('tecnologia' in text or 'ti' in text)
   if include:items.append(dict(title=title+' · '+(label.strip() or urllib.parse.unquote(url.split('/')[-1])),url=url,group='provas',discovery_source=page))
  print(title,'links',len(items),flush=True);return items
 except Exception as e: print(title,'falha de descoberta',str(e),flush=True);return []
if __name__=='__main__':
 items=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
  for rows in pool.map(discover,pages):items+=rows
 unique={x['url']:x for x in items}
 print('Baixando',len(unique),'PDFs',flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:result=list(pool.map(download,unique.values()))
 path=root/'dados/biblioteca.json';existing=json.loads(path.read_text());known={x['url']:x for x in existing};fresh=[x for x in result if x['url'] not in known];known.update({x['url']:x for x in result});path.write_text(json.dumps(list(known.values()),ensure_ascii=False,indent=2));(root/'dados/ultimo_lote_provas.json').write_text(json.dumps(fresh,ensure_ascii=False,indent=2))
 print(json.dumps({'novos_baixados':sum(x['status']=='baixado' for x in fresh),'pendentes':[x['title'] for x in fresh if x['status']!='baixado']},ensure_ascii=False),flush=True)
