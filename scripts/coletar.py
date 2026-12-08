#!/usr/bin/env python3
"""Baixa referências públicas; mantém origem, integridade e falhas no catálogo."""
import urllib.request, urllib.parse, json, hashlib, re, concurrent.futures
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
class Links(HTMLParser):
 def __init__(self): super().__init__(); self.links=[]; self.href=None; self.label=''
 def handle_starttag(self,t,a):
  if t=='a': self.href=dict(a).get('href'); self.label=''
 def handle_data(self,d):
  if self.href: self.label+=d
 def handle_endtag(self,t):
  if t=='a' and self.href: self.links.append((self.label.strip(),self.href)); self.href=None

def fetch(u):
 import subprocess
 result=subprocess.run(['curl','--location','--fail','--silent','--show-error','--max-time','45','--connect-timeout','10','--user-agent','Mozilla/5.0','--write-out','\n%{url_effective}\n%{content_type}',u],capture_output=True)
 if result.returncode: raise RuntimeError(result.stderr.decode('utf8','replace').strip())
 data,final,mime=result.stdout.rsplit(b'\n',2)
 return data,final.decode(),mime.decode()

def slug(s): return re.sub(r'[^a-z0-9]+','-',__import__('unicodedata').normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip('-')[:100]
items=[]
def add(title,url,group='referencias',ext=None): items.append(dict(title=title,url=url,group=group,extension=ext))
base='https://cdn.cebraspe.org.br/concursos/banco_do_nordeste_22/arquivos/'
for title,name in [('Edital BNB TI 2022','ED_1_2022_BNB_ABERTURA.PDF'),('Gabarito definitivo BNB 2022 conhecimentos gerais','GAB_DEFINITIVO_772_BNB_CG1_01.PDF'),('Justificativas de alterações BNB 2022','BANCO_DO_NORDESTE_22_JUSTIFICATIVAS_DE_ALTERAES_DE_GABARITO.PDF')]: add(title,base+name,'provas')
add('Scrum Guide 2020 Português BR','https://scrumguides.org/docs/scrumguide/v2020/2020-Scrum-Guide-PortugueseBR-3.0.pdf')
for title,url in [
 ('Twelve Factor App PT BR','https://12factor.net/pt_br/'),('Manifesto Ágil PT BR','https://agilemanifesto.org/iso/ptbr/manifesto.html'),('Princípios Ágeis PT BR','https://agilemanifesto.org/iso/ptbr/principles.html'),
 ('PostgreSQL tutorial SQL','https://www.postgresql.org/docs/current/tutorial.html'),('PostgreSQL transações e isolamento','https://www.postgresql.org/docs/current/transaction-iso.html'),('PostgreSQL índices','https://www.postgresql.org/docs/current/indexes.html'),
 ('OWASP Top 10','https://owasp.org/www-project-top-ten/'),('OWASP API Security Top 10 2023','https://owasp.org/API-Security/editions/2023/en/0x11-t10/'),('Docker conceitos','https://docs.docker.com/get-started/docker-concepts/'),('Kubernetes conceitos','https://kubernetes.io/pt-br/docs/concepts/'),('Python tutorial PT BR','https://docs.python.org/pt-br/3/tutorial/'),('Java guia da linguagem','https://dev.java/learn/'),('Spring Boot referência','https://docs.spring.io/spring-boot/reference/'),('TypeScript handbook','https://www.typescriptlang.org/docs/handbook/intro.html'),('Git livro PT BR','https://git-scm.com/book/pt-br/v2'),('MDN JavaScript guia','https://developer.mozilla.org/pt-BR/docs/Web/JavaScript/Guide'),('AWS Well Architected','https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html'),('Azure arquitetura','https://learn.microsoft.com/pt-br/azure/architecture/'),('OAuth 2 RFC 6749','https://www.rfc-editor.org/rfc/rfc6749.txt'),('JWT RFC 7519','https://www.rfc-editor.org/rfc/rfc7519.txt'),('HTTP semântica RFC 9110','https://www.rfc-editor.org/rfc/rfc9110.txt'),('LGPD texto oficial','https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm'),('BNB perguntas frequentes concurso','https://bancodonordeste.gov.br/acesso-a-informacao/perguntas-frequentes')]: add(title,url)
if __name__=='__main__':
 # Os links são descobertos na página oficial, sem adivinhar nomes de provas.
 page='https://www.bndes.gov.br/wps/portal/site/home/quem-somos/trabalhar-no-bndes/concursos-selecao-publica-2024/'
 try:
  data,_,_=fetch(page); parser=Links(); parser.feed(data.decode('utf8','replace'))
  active=False
  for title,url in parser.links:
   if ('Análise de sistemas' in title or 'Análise de Sistemas' in title or 'Ciência de Dados' in title or title=='Provas objetivas' or 'Edital' in title and '01/2024' in title) and '.pdf' in url.lower(): add('BNDES 2024 '+title,urllib.parse.urljoin(page,url),'provas')
 except Exception as e: add('Página oficial BNDES 2024',page,'provas')
 # Descobrir anexos da página espelho do concurso; somente PDFs do CDN oficial.
 try:
  data,_,_=fetch('https://www.concursosdobrasil.com.br/concurso/banco-do-nordeste-22'); p=Links(); p.feed(data.decode('utf8','replace'))
  for title,url in p.links:
   if 'cdn.cebraspe.org.br' in url and any(x in (title+' '+url).upper() for x in ['772_BNB_001','772_BNB_002','772_BNB_CG','GAB_DEFINITIVO']): add('BNB 2022 '+(title or url.split('/')[-1]),url,'provas')
 except Exception: pass
def download(item):
 try:
  prefix=slug(item['title'])+'-'+hashlib.sha256(item['url'].encode()).hexdigest()[:7]
  cached=next((ROOT/'materiais'/item['group']).glob(prefix+'.*'),None)
  if cached:
   data=cached.read_bytes();final=item['url'];mime='text/html' if cached.suffix=='.html' else 'text/plain'
  else: data,final,mime=fetch(item['url'])
  pdf=data.startswith(b'%PDF-'); ext='pdf' if pdf else 'html' if 'html' in mime else 'txt'
  if '.pdf' in item['url'].lower() and not pdf: raise ValueError('Resposta não é um PDF válido')
  filename=slug(item['title'])+'-'+hashlib.sha256(item['url'].encode()).hexdigest()[:7]+'.'+ext
  path=ROOT/'materiais'/item['group']/filename; path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(data)
  item.update(status='baixado',path=str(path.relative_to(ROOT)),bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),final_url=final,format=ext)
 except Exception as e: item.update(status='pendente',error=str(e))
 item['consultado_em']='2026-12-08'; return item
if __name__=='__main__':
 existing=json.loads((ROOT/'seeds'/'biblioteca.json').read_text()) if (ROOT/'seeds'/'biblioteca.json').exists() else []
 unique={x['url']:x for x in existing+items}
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool: result=list(pool.map(download,unique.values()))
 (ROOT/'seeds'/'biblioteca.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
 print(json.dumps({'baixados':sum(x['status']=='baixado' for x in result),'pendentes':[{'titulo':x['title'],'erro':x.get('error')} for x in result if x['status']!='baixado']},ensure_ascii=False,indent=2))
