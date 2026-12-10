"""Busca textual por página no catálogo, sem IA ou envio externo."""
import collections,math,re,threading
from pathlib import Path
import acervo,knowledge,pdf_markdown
CACHE={};LOCK=threading.RLock()
STOP=knowledge.STOP|set('conceitos basicos conhecimento conhecimentos principios desenvolvimento sistemas estrutura estruturas introducao estudo conteudo conteudos gerais'.split())
def words(value):return knowledge.terms(value)-STOP

def category(item):
 title=str(item.get('title','')).lower()
 return 'exam' if item.get('group')=='provas' or re.search(r'\b(prova|gabarito|edital|justificativas)\b',title) else 'reference'

def sections(root,item):
 source=acervo.resolve(root,item['path']);job=item.get('conversion') or {};file=source;fmt=source.suffix.lower()
 if fmt=='.pdf':
  if job.get('status') in ['completed','needs_ocr']:file=pdf_markdown.directory(root,job['id'])/'pages.json'
  else:file=source.parent/'extraido.txt' if item.get('imported') else root/'conteudos/extraidos'/(source.stem+'.txt')
 if not file.is_file():return []
 key=(str(root.resolve()),item['path']);signature=(str(file),file.stat().st_mtime_ns,file.stat().st_size)
 with LOCK:
  old=CACHE.get(key)
  if old and old[0]==signature:return old[1]
 if fmt=='.pdf' and file.name=='pages.json':
  import json
  rows=[(p['page'],p['text']) for p in json.loads(file.read_text())]
 else:
  text=file.read_text(errors='replace')[:2_000_000]
  if fmt=='.html':parser=knowledge.TextParser();parser.feed(text);text=' '.join(parser.parts)
  rows=list(enumerate(text.split('\f'),1)) if fmt=='.pdf' else [(None,chunk) for chunk in knowledge.chunks(text,size=4000)]
 rows=[(page,text,words(text)) for page,text in rows if text.strip()]
 with LOCK:CACHE[key]=(signature,rows)
 return rows

def search(root,body):
 query=str(body.get('query','')).strip()[:300];terms=words(query)
 if not terms:raise ValueError('Digite um termo específico, por exemplo SQL, Scrum ou recursividade.')
 kind=body.get('kind','reference');fmt=body.get('format','');offset=body.get('offset',0)
 if kind not in ['reference','exam','all'] or fmt not in ['','pdf','html','txt','md']:raise ValueError('Filtro de material inválido.')
 if not isinstance(offset,int) or isinstance(offset,bool) or not 0<=offset<=10000:raise ValueError('Página de resultados inválida.')
 lib=acervo.library(root);documents=[];pending=0;failures=0
 for item in lib:
  if not item.get('path') or item.get('status')!='baixado':continue
  if kind!='all' and category(item)!=kind:continue
  if fmt and item.get('format')!=fmt:continue
  pending+=item.get('conversion',{}).get('status') in ['queued','running']
  failures+=item.get('conversion',{}).get('status') in ['error','needs_ocr']
  try:rows=sections(root,item)
  except (ValueError,OSError):continue
  if rows:documents.append((item,rows))
 df=collections.Counter()
 for item,rows in documents:
  found=set().union(*(tokens for _,_,tokens in rows));df.update(terms&found)
 matches=[];minimum=min(2,len(terms));count=len(documents)
 for item,rows in documents:
  title_hits=words(item['title'])&terms
  for page,text,tokens in rows:
   hits=terms&tokens
   if len(hits)<minimum:continue
   score=sum(math.log(1+count/(1+df[t])) for t in hits)+len(hits)/len(terms)*5+len(title_hits)*.25
   # Excerpts preserve the source; normalize accents only to locate a term.
   import unicodedata
   plain=''.join(c for c in unicodedata.normalize('NFD',text.lower()) if unicodedata.category(c)!='Mn')
   positions=[m.start() for t in sorted(hits) for m in [re.search(r'\b'+re.escape(t)+r'\b',plain)] if m]
   toc=bool(re.search(r'(?:\.\s*){8,}',text) or re.search(r'\bsum[aá]rio\b',text[:600],re.I))
   heading=any(len(line.strip())<110 and re.match(r'^\s*(?:\d+[.\d]*\s+|#{1,4}\s+)',line) and words(line)&hits for line in text.splitlines())
   score+=min(2,math.log1p(sum(len(re.findall(r'\b'+re.escape(t)+r'\b',plain)) for t in hits))*.6)+(2 if heading else 0)-(5 if toc else 0)
   at=min(positions,default=0);start=max(0,at-100);excerpt=' '.join(text[start:start+650].split())
   matches.append((score,dict(title=item['title'],path=item['path'],url=item.get('url',''),format=item.get('format',Path(item['path']).suffix[1:]),kind=category(item),page=page,toc=toc,excerpt=excerpt,terms=sorted(hits),markdown=bool(item.get('conversion',{}).get('path')),href='/'+item['path']+('#page='+str(page) if page else ''))))
 matches.sort(key=lambda x:(-x[0],x[1]['title'],x[1]['page'] or 0))
 # Keep a useful range of documents while preserving exact page hits.
 rows=[r for _,r in matches]
 return dict(query=query,results=rows[offset:offset+20],total=len(rows),offset=offset,documents=len(documents),pending=pending,unavailable=failures,notice='Ocorrências no texto, não comprovação de cobertura ou qualidade. Confira se o trecho explica o assunto; sumários e questões também podem mencionar o termo.')

def text_markdown(root,item):
 import hashlib
 source=acervo.resolve(root,item['path']);data=source.read_bytes();digest=hashlib.sha256(data).hexdigest();target=Path(root)/'dados/acervo/textos'/digest/'documento.md'
 if not target.is_file():
  text=data.decode('utf8','replace')
  if source.suffix=='.html':parser=acervo.ReadHTML();parser.feed(text);text=''.join(parser.parts)
  if not item.get('markdown') and source.suffix!='.md':text='\n\n'.join(x.strip() for x in text.split('\n\n') if x.strip())
  md='# '+item['title'].replace('\n',' ')+'\n\n> Texto de referência extraído do material cadastrado; confira a fonte e a atualização.\n\n'+text
  pdf_markdown.write_text(target,md)
 return 'acervo/textos/'+digest+'/documento.md'

def convert_all(root):
 items=acervo.library(root);converted=0;failures=[]
 for item in items:
  if item.get('format') not in ['txt','md','html'] or not item.get('path') or item.get('status')!='baixado':continue
  try:text_markdown(root,item);converted+=1
  except (OSError,ValueError) as error:failures.append(dict(title=item['title'],error=str(error)))
 return dict(materials=items,textConverted=converted,textErrors=failures)

def read(root,body):
 item=next((x for x in acervo.library(root) if x.get('path')==body.get('path')),None)
 if not item:raise ValueError('Material não cadastrado.')
 if item.get('format')=='pdf':return acervo.handle(root,dict(action='markdown-preview',path=item['path'],page=body.get('page')))
 path=text_markdown(root,item)
 with acervo.resolve(root,path).open() as f:markdown=f.read(60001)
 return dict(title=item['title'],path=path,markdown=markdown[:60000],truncated=len(markdown)>60000,format=item.get('format'),generated=item.get('aiGenerated',False))
