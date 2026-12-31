#!/usr/bin/env python3
"""Aplicação pessoal local com SQLite e autenticação OAuth opcional."""
import json, sqlite3, mimetypes, argparse, re, os, sys
from pathlib import Path
from http.server import HTTPServer, ThreadingHTTPServer, BaseHTTPRequestHandler
from datetime import datetime
from contextlib import contextmanager
sys.path.insert(0,str(Path(__file__).resolve().parent))
import pdf_markdown
import trail_service, trail_schedule, trail_diagnostics, trail_videos
import exams, ai_service, ai_routes, seeding, acervo, concursos, catalog_service, catalog_import, conversation_service, backup_service, threading, base64
APP_LOCK=threading.RLock()
CATALOG_LOCK=threading.RLock()
IN_FLIGHT=0
ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'dados'/'estudos.sqlite3'
@contextmanager
def connect():
 DB.parent.mkdir(parents=True,exist_ok=True)
 c=sqlite3.connect(DB)
 c.execute('PRAGMA foreign_keys=ON')
 try:
  c.execute('CREATE TABLE IF NOT EXISTS estado (id INTEGER PRIMARY KEY CHECK(id=1), revision INTEGER NOT NULL, json TEXT NOT NULL)')
  yield c
  c.commit()
 except Exception:
  c.rollback();raise
 finally:c.close()

def initial():
 return {'topics':seeding.topics(ROOT),'sessions':[],'questions':seeding.official_questions(ROOT),'attempts':[],'reviews':[],'exams':[]}
def backup_old(c):
 old=c.execute('SELECT json FROM estado WHERE id=1').fetchone()
 if old:
  folder=ROOT/'dados'/'backups';folder.mkdir(exist_ok=True)
  (folder/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.json')).write_text(old[0])
def migrate(data):
 changed=False
 for topic in data['topics']:
  if topic.get('group')=='Língua Portuguesa (Foco Padrão Cesgranrio)':topic['group']='Língua Portuguesa';changed=True
 if 'exams' not in data:data['exams']=[];changed=True
 seeds=seeding.official_questions(ROOT);known={q['id']:q for q in data['questions']}
 for q in seeds:
  if q['id'] not in known:data['questions'].append(q);changed=True
  elif known[q['id']] != {**known[q['id']],**q}:
   known[q['id']].update(q);changed=True
 return changed
def read():
 with connect() as c:
  c.execute('BEGIN IMMEDIATE');row=c.execute('SELECT revision,json FROM estado WHERE id=1').fetchone()
  if not row:
   value=initial();c.execute('INSERT INTO estado VALUES(1,0,?)',(json.dumps(value),));return {'revision':0,'data':value}
  value=json.loads(row[1]);changed=migrate(value);changed=exams.expire(value) or changed
  if changed:
   backup_old(c);c.execute('UPDATE estado SET revision=revision+1,json=? WHERE id=1',(json.dumps(value,ensure_ascii=False),))
  return {'revision':row[0]+int(changed),'data':value}

def validate(d):
 if not isinstance(d,dict) or set(d) not in [{'topics','sessions','questions','attempts','reviews'},{'topics','sessions','questions','attempts','reviews','exams'}]: raise ValueError('Estrutura de backup inválida')
 d.setdefault('exams',[])
 for k,v in d.items():
  if not isinstance(v,list) or any(not isinstance(x,dict) or not isinstance(x.get('id'),str) for x in v): raise ValueError('Registros inválidos em '+k)
  ids=[x['id'] for x in v]
  if len(set(ids))!=len(ids): raise ValueError('IDs repetidos em '+k)
 for t in d['topics']:
  if not all(isinstance(t.get(k),str) for k in ['title','group','status','notes']) or t['status'] not in ['pendente','estudando','concluido']: raise ValueError('Conteúdo inválido')
 for q in d['questions']:
  if not all(isinstance(q.get(k),str) for k in ['topic','prompt','answer','source','explanation']) or not q['prompt'].strip() or q['answer'] not in ['A','B','C','D','E','Certo','Errado','Anulada']: raise ValueError('Questão inválida')
 for r in d['reviews']:
  if not isinstance(r.get('topic'),str) or not isinstance(r.get('due'),str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',r['due']) or not isinstance(r.get('done'),bool): raise ValueError('Revisão inválida')
 for s in d['sessions']:
  if not isinstance(s.get('minutes'),int) or not 1<=s['minutes']<=1440 or not isinstance(s.get('topic'),str): raise ValueError('Sessão inválida')
 for a in d['attempts']:
  if not isinstance(a.get('correct'),bool) or not isinstance(a.get('question'),str) or not isinstance(a.get('date'),str): raise ValueError('Resposta inválida')
 for exam in d['exams']:exams.validate(exam)
class Handler(BaseHTTPRequestHandler):
 def response(self,value,status=200):
  body=json.dumps(value,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
 def log_request(self,code='-',size='-'):
  if self.path.startswith('/auth/'):
   self.log_message('OAuth callback %s',str(code));return
  super().log_request(code,size)
 def do_HEAD(self):
  if self.path.startswith('/auth/'):return self.response({'error':'Use GET'},405)
  self.do_GET()
 def do_GET(self):
  with APP_LOCK:return self.get_locked()
 def get_locked(self):
  path=self.path.split('?')[0]
  if path=='/auth/callback':
   import oauth_login
   from urllib.parse import parse_qs,urlsplit
   try:
    raw=parse_qs(urlsplit(self.path).query,keep_blank_values=True,max_num_fields=20)
    if any(len(v)!=1 for v in raw.values()):raise ValueError('Retorno de login inválido.')
    oauth_login.finish(ROOT,{k:v[0] for k,v in raw.items()});ok=True
   except ValueError as exc:
    ok=False
    reason=getattr(exc,'code','callback')
    if reason not in oauth_login.LOGIN_HELP:reason='callback'
   self.send_response(303);self.send_header('Location','/auth/result?ok=1' if ok else '/auth/result?ok=0&reason='+reason);self.send_header('Cache-Control','no-store');self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Length','0');self.end_headers();return
  if path=='/auth/result':
   import oauth_login
   reason=self.path.partition('?ok=0&reason=')[2]
   ok=self.path.endswith('?ok=1');message='Conta conectada' if ok else 'Login não concluído'
   detail='' if ok else '<p>'+oauth_login.LOGIN_HELP.get(reason,oauth_login.LOGIN_HELP['callback'])+'</p>'
   body=('<!doctype html><html lang=pt-BR><meta charset=utf-8><meta name="viewport" content="width=device-width,initial-scale=1"><title>oConcurso · Login</title><h1>'+message+'</h1>'+detail+'<p>Volte à janela do oConcurso para conferir o resultado e continuar. Esta aba pode ser fechada.</p></html>').encode()
   self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Security-Policy',"default-src 'none'; frame-ancestors 'none'");self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
  if path=='/api/ai/config': return self.response(ai_service.public_config(ROOT))
  if path=='/api/ai/history': return self.response(ai_routes.history(connect))
  if path=='/api/backup/full':
   with APP_LOCK:
    try:body=backup_service.export(ROOT,DB)
    except ValueError as e:return self.response({'error':str(e)},400)
   self.send_response(200);self.send_header('Content-Type','application/zip');self.send_header('Content-Disposition','attachment; filename=OpenConcursos-backup.zip');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
  if path=='/api/health': return self.response({'ok':True,'version':'0.5.1'})
  if path=='/api/state': return self.response(read())
  if path=='/api/library': return self.response(acervo.lazy_library(ROOT,self.path.endswith('?status=1')))
  if path=='/api/backup': return self.response({'version':1,**read()})
  from urllib.parse import unquote
  path=unquote(path)
  if path.startswith('/acervo/'):
   try:target=acervo.resolve(ROOT,path.lstrip('/'))
   except ValueError:return self.response({'error':'Arquivo não encontrado'},404)
   permitted=(ROOT/'dados/acervo').resolve()
  else:
   target=(ROOT/path.lstrip('/')).resolve() if path.startswith('/materiais/') else (ROOT/'sistema'/('index.html' if path=='/' else path.lstrip('/'))).resolve()
   permitted=ROOT/'materiais' if path.startswith('/materiais/') else ROOT/'sistema'
  if not target.is_relative_to(permitted) or not target.is_file() or target.suffix not in ['.html','.js','.css','.pdf','.txt','.md','.png','.jpg','.webp']: return self.response({'error':'Arquivo não encontrado'},404)
  size=target.stat().st_size;start=0;end=size-1;status=200
  requested=self.headers.get('Range')
  if requested:
   match=re.fullmatch(r'bytes=(\d*)-(\d*)',requested)
   if match and (match[1] or match[2]):
    if match[1]:start=int(match[1]);end=min(int(match[2]),end) if match[2] else end
    else:start=max(0,size-int(match[2]))
    if start>=size or start>end:
     self.send_response(416);self.send_header('Content-Range',f'bytes */{size}');self.send_header('Content-Length','0');self.end_headers();return
    status=206
  self.send_response(status)
  self.send_header('Content-Type',mimetypes.guess_type(target)[0] or 'application/octet-stream')
  self.send_header('Accept-Ranges','bytes');self.send_header('Content-Length',str(end-start+1))
  if status==206:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
  if path.startswith('/acervo/'):self.send_header('Cache-Control','no-store')
  if target.suffix=='.pdf':self.send_header('Content-Disposition','inline')
  if target.suffix=='.md':self.send_header('Content-Disposition','attachment; filename=documento.md')
  if path.startswith('/materiais/') and target.suffix=='.html':
   self.send_header('Content-Security-Policy',"sandbox; default-src 'none'; style-src 'unsafe-inline'")
  self.end_headers()
  if self.command=='HEAD':return
  try:
   with target.open('rb') as file:
    file.seek(start);remaining=end-start+1
    while remaining:
     chunk=file.read(min(65536,remaining))
     if not chunk:break
     self.wfile.write(chunk);remaining-=len(chunk)
  except (BrokenPipeError,ConnectionResetError):pass
 def do_POST(self):
  if self.path=='/api/mobile-link':
   import mobile_link
   return mobile_link.handle(self)
  global IN_FLIGHT
  if self.path in ['/api/ai','/api/catalog','/api/trail','/api/guides']:
   with APP_LOCK:IN_FLIGHT+=1
   try:return self.post_locked()
   finally:
    with APP_LOCK:IN_FLIGHT-=1
  else:
   with APP_LOCK:return self.post_locked()
 def post_locked(self):
  # Rejeitar alterações vindas de outra origem, inclusive outros sites abertos no navegador.
  if self.headers.get('Origin') not in [None,f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}']: return self.response({'error':'Origem não autorizada'},403)
  if self.headers.get('Content-Type','').split(';')[0]!='application/json': return self.response({'error':'Use JSON'},415)
  if self.path not in ['/api/attempts','/api/state','/api/exams','/api/ai','/api/acervo','/api/guides','/api/concursos','/api/catalog','/api/trail','/api/backup/restore']: return self.response({'error':'Rota inexistente'},404)
  try:
   length=int(self.headers.get('Content-Length','0'))
   if not 0<length<=(120_000_000 if self.path=='/api/backup/restore' else 18_000_000 if self.path=='/api/acervo' else 32_000_000 if self.path=='/api/state' else 10_000_000): raise ValueError('Tamanho inválido')
   body=json.loads(self.rfile.read(length))
   if self.path=='/api/attempts':
    attempt=body['attempt']
    additions=body['topics']
    reviews=body['reviews']
    with connect() as c:
     c.execute('BEGIN IMMEDIATE')
     revision=c.execute('SELECT revision FROM estado WHERE id=1').fetchone()[0]
     if revision!=body['revision']:
      return self.response({'error':'O progresso foi atualizado.'},409)
     def entries(field):
      return c.execute("SELECT value FROM estado,json_each(estado.json,?) WHERE estado.id=1",('$.'+field,))
     q=next((json.loads(row[0]) for row in c.execute("SELECT value FROM estado,json_each(estado.json,'$.questions') WHERE estado.id=1 AND json_extract(value,'$.id')=?",(attempt['question'],))),None)
     if not q or q.get('annulled') or attempt['selected'] not in (('Certo','Errado') if q.get('type')=='ce' or q['answer'] in ('Certo','Errado') else ('A','B','C','D','E')):raise ValueError('Alternativa inválida')
     attempt['correct']=attempt['selected']==q['answer']
     if any(json.loads(row[0])['id']==attempt['id'] for row in entries('attempts')):raise ValueError('Tentativa já registrada')
     topics=[json.loads(row[0]) for row in entries('topics')]+additions
     validate(dict(topics=topics,reviews=reviews,attempts=[attempt],questions=[],sessions=[],exams=[]))
     c.execute("UPDATE estado SET revision=revision+1,json=json_set(json_insert(json,'$.attempts[#]',json(?)),'$.topics',json(?),'$.reviews',json(?)) WHERE id=1",tuple(json.dumps(obj,ensure_ascii=False) for obj in (attempt,topics,reviews)))
    return self.response({'revision':revision+1,'correct':attempt['correct']})
   if self.path=='/api/backup/restore':
    import quality
    if IN_FLIGHT or concursos.ACTIVE or quality.ACTIVE or pdf_markdown.active(ROOT):raise ValueError('Aguarde as tarefas de IA e conversões de PDF antes de restaurar.')
    return self.response(backup_service.restore(ROOT,DB,base64.b64decode(body.get('base64',''),validate=True),body.get('reviewed') is True))
   if self.path=='/api/trail':
    if not isinstance(body,dict):raise ValueError('Informe objeto JSON.')
    data=read()['data']
    with connect() as c:
     with CATALOG_LOCK:
      catalog_service.setup(c);c.row_factory=sqlite3.Row
      if not c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='trail_items'").fetchone():
       catalog_service.store.snapshot(c,ROOT/'dados/backups'/('antes-trilha-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.sqlite3'))
      trail_service.setup(c)
     action=body.get('action');plan=body.get('plan');catalog_service.require(c,'study_plans',plan)
     if action=='dashboard':result=trail_service.dashboard(c,plan,data)
     elif action in ['add-task','start','pause','complete']:result=trail_service.operate(c,body,data,validate,backup_old)
     elif action=='preview':result=trail_schedule.preview(c,body,data)
     elif action=='apply':result=trail_schedule.apply(c,body,data)
     elif action=='diagnose':result=trail_diagnostics.suggest(ROOT,c,body,data)
     elif action=='confirm-diagnosis':result=trail_diagnostics.confirm(c,body,data,validate,backup_old)
     elif action=='search-videos':result=trail_videos.search(ROOT,c,body,data)
     elif action=='link-video':result=trail_videos.link(c,body,data)
     else:raise ValueError('Ação da trilha inválida.')
    return self.response(result)
   if self.path=='/api/catalog':
    if not isinstance(body,dict):raise ValueError('Informe objeto JSON.')
    data=read()['data']
    with connect() as c:
     with CATALOG_LOCK:
      if not c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='schema_migrations'").fetchone():
       snapshot=ROOT/'dados/backups'/('antes-catalogo-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.sqlite3')
       catalog_service.store.snapshot(c,snapshot)
      catalog_service.setup(c);c.row_factory=sqlite3.Row;action=str(body.get('action',''))
     if action in ['quality-report','quality-save']:
      import study_quality
      result=study_quality.handle(ROOT,c,body,data,acervo.materials(ROOT))
     elif action.startswith('chat-'):result=conversation_service.handle(c,body)
     elif action=='import-grade':result=catalog_import.import_grade(c,body)
     elif action=='import-bnb-local':
      file=ROOT/'dados/referencias/gran-bnb-desenvolvimento/grade-organizada.json'
      if not file.is_file():raise ValueError('Grade local não encontrada. Selecione o JSON extraído para importar.')
      result=catalog_import.import_grade(c,{**body,'grade':json.loads(file.read_text())})
     elif action=='propose':result=catalog_import.propose(ROOT,c,body,acervo.materials(ROOT))
     elif action=='import-reviewed-map':result=catalog_import.import_reviewed_map(ROOT,c,body,data,acervo.materials(ROOT))
     elif action=='apply-proposal':result=catalog_import.apply(c,body,acervo.materials(ROOT),data)
     else:result=catalog_service.handle(c,body,data,acervo.materials(ROOT))
    return self.response(result)
   if self.path=='/api/concursos':
    if not isinstance(body,dict):raise ValueError('Informe um objeto JSON.')
    if body.get('action')!='apply-map':return self.response(concursos.handle(ROOT,read,body))
    read()
    with connect() as c:
     c.execute('BEGIN IMMEDIATE');row=c.execute('SELECT revision,json FROM estado WHERE id=1').fetchone();data=json.loads(row[1]);ids=concursos.apply_mapping(ROOT,body,data);validate(data);backup_old(c);c.execute('UPDATE estado SET revision=revision+1,json=? WHERE id=1',(json.dumps(data,ensure_ascii=False),))
    return self.response({'revision':row[0]+1,'data':data,'topicIds':ids})
   if self.path=='/api/guides':
    if body.get('action') not in ['guide-generate','guide-save']:raise ValueError('Ação de guia inválida.')
    return self.response(acervo.handle(ROOT,body))
   if self.path=='/api/acervo':
    if not isinstance(body,dict):raise ValueError('Informe um objeto JSON.')
    if body.get('action')!='save-questions':return self.response(acervo.handle(ROOT,body))
    read()
    with connect() as c:
     c.execute('BEGIN IMMEDIATE');row=c.execute('SELECT revision,json FROM estado WHERE id=1').fetchone();data=json.loads(row[1]);questions=acervo.prepared_questions(ROOT,body,data);known={q['id'] for q in data['questions']};added=[q for q in questions if q['id'] not in known];data['questions'].extend(added);validate(data);backup_old(c);c.execute('UPDATE estado SET revision=revision+1,json=? WHERE id=1',(json.dumps(data,ensure_ascii=False),))
    return self.response({'revision':row[0]+1,'data':data,'importedIds':[q['id'] for q in questions],'added':len(added)})
   if self.path=='/api/ai':return self.response(ai_routes.handle(ROOT,connect,read,body,self.server.server_port))
   if self.path=='/api/exams':
    read()
    with connect() as c:
     c.execute('BEGIN IMMEDIATE');row=c.execute('SELECT revision,json FROM estado WHERE id=1').fetchone();data=json.loads(row[1]);eid=exams.action(data,body);validate(data);backup_old(c);c.execute('UPDATE estado SET revision=revision+1,json=? WHERE id=1',(json.dumps(data,ensure_ascii=False),))
    return self.response({'revision':row[0]+1,'data':data,'examId':eid})
   data=body['data'];validate(data)
   with connect() as c:
    c.execute('BEGIN IMMEDIATE'); current=c.execute('SELECT revision FROM estado WHERE id=1').fetchone()
    if current is None: raise ValueError('Carregue o painel antes de salvar')
    if body.get('revision')!=current[0]: return self.response({'error':'Há alterações em outra aba. Recarregue o painel.'},409)
    backup_old(c)
    c.execute('UPDATE estado SET revision=revision+1,json=? WHERE id=1',(json.dumps(data,ensure_ascii=False),))
   return self.response({'revision':current[0]+1,'data':data})
  except (ValueError,KeyError,TypeError,sqlite3.IntegrityError) as e: return self.response({'error':str(e)},400)
if __name__=='__main__':
 p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=8765);p.add_argument('--host',default=os.environ.get('HOST','127.0.0.1')); a=p.parse_args(); backup_service.recover(ROOT); read(); print(f'oConcurso disponível em http://127.0.0.1:{a.port}',flush=True); ThreadingHTTPServer((a.host,a.port),Handler).serve_forever()
