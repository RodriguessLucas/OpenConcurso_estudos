"""Fila local persistente para extração conservadora de PDFs, sem chamadas à IA."""
import concurrent.futures,datetime,hashlib,json,os,re,tempfile,threading
from pathlib import Path
LOCK=threading.RLock();EXECUTOR=concurrent.futures.ThreadPoolExecutor(max_workers=2,thread_name_prefix='pdf-markdown')
ACTIVE=set();FUTURES={};MAX_TEXT=4_000_000;VERSION=1

def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def directory(root,digest):return Path(root)/'dados/acervo/markdown'/digest

def write_text(path,text):
 path.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.NamedTemporaryFile('w',dir=path.parent,delete=False,encoding='utf8') as f:f.write(text);temp=f.name
 os.chmod(temp,0o600);os.replace(temp,path)

def active(root):
 with LOCK:return any(k[0]==str(Path(root).resolve()) for k in ACTIVE)

def page_markdown(text):
 """Keep code and aligned tables verbatim; reflow only ordinary paragraphs."""
 text=text.replace('\r\n','\n').replace('\x00','');blocks=[]
 for block in re.split(r'\n\s*\n',text.strip()):
  lines=block.splitlines()
  if not lines:continue
  aligned=sum(bool(re.search(r'\S {3,}\S|^ {4}\S',line)) for line in lines)
  code=any(re.search(r'^\s*(?:SELECT |CREATE TABLE|def |class |public |if\s*\(|for\s*\(|\{|\})',line,re.I) for line in lines)
  if aligned>=2 or code:
   fence='`'*max(3,max((len(x) for x in re.findall(r'`+',block)),default=0)+1);blocks.append(fence+'text\n'+block+'\n'+fence)
  elif len(lines)==1 and len(lines[0].strip())<110 and lines[0].strip().isupper() and re.search('[A-Za-zÀ-ÿ]',lines[0]):blocks.append('### '+lines[0].strip())
  elif any(re.match(r'^\s*(?:\(?[A-Ea-e]\)|\d+[.)]|[-•])\s',line) for line in lines):blocks.append('\n'.join(line.strip() for line in lines))
  else:
   prose=re.sub(r'([A-Za-zÀ-ÿ])-\n\s*([a-zà-ÿ])',r'\1\2',block);blocks.append(' '.join(line.strip() for line in prose.splitlines()))
 return '\n\n'.join(blocks)

def ensure(root,item,retry=False):
 try:return _ensure(root,item,retry)
 except PermissionError:
  return {'status':'error','error':'Sem permissão de leitura do PDF ou de acesso à pasta de conversão.'}

def _ensure(root,item,retry=False):
 import acervo
 if item.get('format')!='pdf' or not item.get('path'):return None
 source=acervo.resolve(root,item['path'])
 if not source.is_file():return {'status':'error','error':'Original PDF não encontrado.'}
 # Hash the original, never trust an imported path or a caller-provided job identifier.
 h=hashlib.sha256()
 with source.open('rb') as f:
  for chunk in iter(lambda:f.read(262144),b''):h.update(chunk)
 digest=h.hexdigest();folder=directory(root,digest);key=(str(Path(root).resolve()),digest)
 with LOCK:
  file=folder/'status.json'
  try:job=json.loads(file.read_text()) if file.is_file() else {}
  except (ValueError,OSError):job={}
  if not isinstance(job,dict):job={}
  if key not in ACTIVE and (not job or job.get('version')!=VERSION or job.get('status') in ['queued','running'] or retry or job.get('status') in ['completed','needs_ocr'] and (not (folder/'documento.md').is_file() or not (folder/'pages.json').is_file())):
   job={'id':digest,'version':VERSION,'status':'queued','source':item['path'],'title':item['title'],'updatedAt':now()};acervo.atomic(file,job);ACTIVE.add(key)
   FUTURES[key]=EXECUTOR.submit(convert,root,dict(item),source,digest,key)
 return public(root,job)

def public(root,job):
 result={k:v for k,v in job.items() if k not in ['source','title']}
 if job.get('status') in ['completed','needs_ocr'] and (directory(root,job['id'])/'documento.md').is_file():result['path']='acervo/markdown/'+job['id']+'/documento.md'
 return result

def convert(root,item,source,digest,key):
 import acervo
 folder=directory(root,digest);file=folder/'status.json';job={'id':digest,'version':VERSION,'source':item['path'],'title':item['title'],'status':'running','updatedAt':now()}
 try:
  acervo.atomic(file,job);info=acervo.run(['pdfinfo',str(source)]).decode('utf8','replace');match=re.search(r'Pages:\s+(\d+)',info);count=int(match[1]) if match else 0
  if not 1<=count<=2000:raise ValueError('Conversão limitada a PDFs de até 2000 páginas. Divida este volume.')
  tmp=folder/'poppler.txt';acervo.run(['pdftotext','-layout',str(source),str(tmp)],timeout=60)
  if tmp.stat().st_size>MAX_TEXT*4:raise ValueError('Texto extraído muito extenso. Divida o documento.')
  raw=tmp.read_text(errors='replace');tmp.unlink(missing_ok=True)
  if len(raw)>MAX_TEXT:raise ValueError('Texto extraído excede o limite. Divida o documento.')
  parts=raw.split('\f');parts=parts[:count];parts+=['']*max(0,count-len(parts));pages=[{'page':n+1,'text':text,'markdown':page_markdown(text)} for n,text in enumerate(parts)];empty=[p['page'] for p in pages if not p['text'].strip()]
  md='# '+item['title'].replace('\n',' ')+'\n\n> Extração automática do PDF original. Não é revisão editorial nem OCR. Figuras não foram transcritas; código e tabelas alinhadas podem aparecer como blocos de texto. Confira o PDF.\n\n'
  md+='Fonte no acervo: `'+item['path']+'`\n\nSHA-256: `'+digest+'`\n\n'
  md+='\n\n'.join('## Página '+str(p['page'])+'\n\n'+(p['markdown'] or '> Página sem texto selecionável; pode conter imagem. Consulte o original ou forneça uma transcrição.') for p in pages)+'\n'
  write_text(folder/'documento.md',md);acervo.atomic(folder/'pages.json',pages)
  if item.get('imported'):write_text(source.parent/'extraido.txt',raw)
  job.update(status='needs_ocr' if len(empty)==count else 'completed',pages=count,emptyPages=empty,textAvailable=len(empty)<count,characters=len(raw),updatedAt=now(),warning='Páginas sem texto selecionável exigem conferência; não foi realizado OCR.' if empty else 'Extração textual automática; confira figuras, fórmulas e a ordem das colunas no PDF.')
  acervo.atomic(file,job)
 except Exception as error:
  job.update(status='error',error=str(error)[:700],updatedAt=now());acervo.atomic(file,job)
 finally:
  with LOCK:ACTIVE.discard(key)

def pages(root,item,markdown=True):
 job=ensure(root,item)
 if not job or job.get('status') not in ['completed','needs_ocr']:return None
 file=directory(root,job['id'])/'pages.json'
 if not file.is_file():return None
 return [{'page':p['page'],'text':p['markdown'] if markdown else p['text']} for p in json.loads(file.read_text())]

def content(root,item,limit=24000):
 rows=pages(root,item)
 if rows is not None:
  if not any(p['text'].strip() for p in rows):raise ValueError('PDF sem texto selecionável. Use OCR ou forneça uma transcrição antes de enviar à IA.')
  return '\n\f\n'.join('## Página '+str(p['page'])+'\n\n'+p['text'] for p in rows)[:limit]
 source=__import__('acervo').resolve(root,item['path']);fallback=source.parent/'extraido.txt' if item.get('imported') else Path(root)/'conteudos/extraidos'/(source.stem+'.txt')
 if fallback.is_file():return fallback.read_text(errors='replace')[:limit]
 raise ValueError('Conversão do PDF em andamento ou indisponível. Confira o status na Biblioteca e tente novamente quando terminar.')

def enrich(root,items):
 return [{**item,'conversion':job,**({'textAvailable':job['textAvailable']} if 'textAvailable' in job else {})} if (job:=ensure(root,item)) else item for item in items]

def wait(root,item,timeout=65):
 job=ensure(root,item);key=(str(Path(root).resolve()),job['id']);future=FUTURES.get(key)
 if future:future.result(timeout=timeout)
 return ensure(root,item)
