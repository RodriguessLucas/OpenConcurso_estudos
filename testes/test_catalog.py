import copy,hashlib,io,json,sqlite3,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import catalog_service as cat,catalog_import as imp,conversation_service as chat,backup_service as backup
class CatalogTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);(self.root/'dados').mkdir();self.db=self.root/'dados/estudos.sqlite3';self.c=sqlite3.connect(self.db);cat.setup(self.c);self.c.row_factory=sqlite3.Row
  self.state={'topics':[],'questions':[],'attempts':[],'sessions':[],'reviews':[],'exams':[]};self.c.execute('CREATE TABLE estado(id INTEGER PRIMARY KEY,revision INTEGER,json TEXT)');self.c.execute('INSERT INTO estado VALUES(1,0,?)',(json.dumps(self.state),));self.c.commit();self.library=[{'title':'Meu PDF','path':'acervo/test/original.pdf'}]
 def tearDown(self):self.c.close();self.tmp.cleanup()
 def call(self,**body):return cat.handle(self.c,body,self.state,self.library)
 def plan(self,name='Concurso A'):return self.call(action='save-contest',name=name,role='TI',year=2026)['plan']
 def test_two_contests_and_edit_archive(self):
  a=self.plan();b=self.plan('Outro');r=self.call(action='list');self.assertEqual(len(r['contests']),2);self.assertEqual(r['activePlan'],b)
  c=r['contests'][0];self.call(action='save-contest',id=c['id'],name='A editado',role='TI',year=2026);self.assertEqual(self.call(action='list')['contests'][1]['name'],'Outro');self.call(action='archive-contest',id=c['id']);self.assertTrue(self.call(action='list')['contests'][0]['archived_at']);self.call(action='archive-contest',id=c['id'],restore=True);self.assertFalse(self.call(action='list')['contests'][0]['archived_at'])
 def test_tree_cycle_cross_plan_links(self):
  p=self.plan();self.call(action='save-node',plan=p,title='Disciplina',kind='discipline');a=self.call(action='detail',plan=p)['program'][0];self.call(action='save-node',plan=p,title='Sub',parent=a['id']);b=self.call(action='detail',plan=p)['program'][1]
  with self.assertRaises(ValueError):self.call(action='save-node',plan=p,id=a['id'],title='Ciclo',parent=b['id'])
  with self.assertRaises(ValueError):self.call(action='remove-node',id=a['id'])
  other=self.plan('B')
  with self.assertRaises(ValueError):self.call(action='save-node',plan=other,title='Inválido',parent=a['id'])
  with self.assertRaises(ValueError):self.call(action='save-node',plan=p,title='Peso',weight='NaN')
 def test_material_question_links_and_detach(self):
  p=self.plan();r=self.call(action='save-node',plan=p,title='Assunto');node=r['program'][0];self.state['questions']=[{'id':'q','official':True}]
  self.call(action='link-question',node=node['id'],question='q');self.call(action='link-material',node=node['id'],path=self.library[0]['path']);self.assertEqual(self.call(action='detail',plan=p)['program'][0]['questionIds'],['q'])
  self.call(action='unlink-question',node=node['id'],question='q');self.assertEqual(len(self.state['questions']),1)
 def test_grade_preview_idempotency_and_order(self):
  p=self.plan();grade={'source':'https://example.org/grade','formats':[{'name':'Vídeo','disciplines':[{'name':'TI','topics':[{'label':'T1','description':'SQL','items':[{'title':'2 - Aula','duration':None},{'title':'1 - Aviso','kind':'aviso','status':'Em produção'}]}]}]}]}
  self.assertIn('preview',imp.import_grade(self.c,{'plan':p,'grade':grade}));self.assertEqual(len(self.call(action='detail',plan=p)['program']),0)
  r=imp.import_grade(self.c,{'plan':p,'grade':grade,'reviewed':True});self.assertFalse(r.get('reused'));self.assertTrue(imp.import_grade(self.c,{'plan':p,'grade':grade,'reviewed':True})['reused']);entries=self.call(action='detail',plan=p)['gradeEntries'];self.assertEqual([e['title'] for e in entries][-2:],['2 - Aula','1 - Aviso'])
 def test_chat_persistence_and_conflict(self):
  d=chat.handle(self.c,{'action':'chat-new','title':'Um'});cid=d['conversation']['id'];messages=[{'role':'user','content':'oi','meta':{'context':{'question':'q'}}} for _ in range(25)];r=chat.handle(self.c,{'action':'chat-save','id':cid,'revision':0,'messages':messages});self.assertEqual(len(r['messages']),25)
  with self.assertRaises(ValueError):chat.handle(self.c,{'action':'chat-save','id':cid,'revision':0,'messages':[]})
  chat.handle(self.c,{'action':'chat-new','title':'Dois'});self.assertEqual(len(chat.handle(self.c,{'action':'chat-get','id':cid})['messages']),25)
 def test_backup_restore_with_files_and_without_keys(self):
  p=self.plan();chat.handle(self.c,{'action':'chat-new','title':'Histórico'});(self.root/'dados/ia-config.json').write_text('PRIVATE_KEY');folder=self.root/'dados/acervo/a';folder.mkdir(parents=True);(folder/'original.txt').write_text('meu material')
  payload=backup.export(self.root,self.db);z,m=backup.inspect(payload);self.assertNotIn('ia-config.json',z.namelist());self.assertNotIn(b'PRIVATE_KEY',payload)
  self.assertEqual(backup.restore(self.root,self.db,payload)['questions'],0)
  self.c.close();self.c=sqlite3.connect(self.db);self.c.row_factory=sqlite3.Row;self.call(action='save-contest',name='Novo',role='TI',year=2026);self.c.close();backup.restore(self.root,self.db,payload,True);self.c=sqlite3.connect(self.db);self.c.row_factory=sqlite3.Row
  self.assertEqual(len(self.call(action='list')['contests']),1);self.assertEqual((self.root/'dados/ia-config.json').read_text(),'PRIVATE_KEY');self.assertEqual((folder/'original.txt').read_text(),'meu material')
 def test_backup_rejects_path_and_tampering(self):
  payload=backup.export(self.root,self.db);out=io.BytesIO()
  with zipfile.ZipFile(out,'w') as z:z.writestr('../evil','x');z.writestr('manifest.json','{}')
  with self.assertRaises(ValueError):backup.inspect(out.getvalue())
  z,m=backup.inspect(payload);out=io.BytesIO()
  with zipfile.ZipFile(out,'w') as target:
   for name in z.namelist():target.writestr(name,z.read(name) if name!='estudos.sqlite3' else b'changed')
  with self.assertRaises(ValueError):backup.inspect(out.getvalue())
 def test_ai_proposal_validates_quotes_and_associates_existing_node(self):
  from unittest.mock import patch
  p=self.plan();node=self.call(action='save-node',plan=p,title='SQL')['program'][0]
  folder=self.root/'materiais';folder.mkdir();(folder/'sql.txt').write_text('SQL permite consultar tabelas.')
  lib=[{'path':'materiais/sql.txt','title':'SQL','status':'baixado'}]
  method={'protocol':'Use evidências.'}
  answer=json.dumps({'items':[{'title':'SQL','ref':'D1','quote':'SQL permite consultar tabelas.','targetNode':node['id']},{'title':'Inventado','ref':'D1','quote':'sem fonte'}]})
  with patch('catalog_import.concursos.method',return_value=method),patch('catalog_import.ai_service.complete',return_value=answer):
   result=imp.propose(self.root,self.c,{'plan':p,'paths':['materiais/sql.txt']},lib)
  self.assertEqual(len(result['items']),1)
  with self.assertRaises(ValueError):imp.apply(self.c,{'plan':p,'proposal':result['id'],'selected':[result['items'][0]['id']]},lib,self.state)
  body={'plan':p,'proposal':result['id'],'selected':[result['items'][0]['id']],'reviewed':True}
  imp.apply(self.c,body,lib,self.state);imp.apply(self.c,body,lib,self.state)
  detail=self.call(action='detail',plan=p);self.assertEqual(len(detail['program']),1);self.assertEqual(len(detail['program'][0]['materials']),1)
 def test_recovery_journal_restores_previous_database(self):
  import shutil
  self.plan();old=self.root/'dados/backups/staging/old';old.mkdir(parents=True);self.c.close();shutil.copyfile(self.db,old/'estudos.sqlite3')
  self.c=sqlite3.connect(self.db);self.c.row_factory=sqlite3.Row;self.plan('depois');self.c.close()
  journal=self.root/'dados/backups/restore-journal.json';journal.write_text(json.dumps({'old':str(old),'existed':{name:name=='estudos.sqlite3' for name in backup.ALLOWED}}))
  backup.recover(self.root);self.c=sqlite3.connect(self.db);self.c.row_factory=sqlite3.Row
  self.assertEqual(len(self.call(action='list')['contests']),1);self.assertFalse(journal.exists())
 def test_reviewed_web_map_reuses_legacy_id_and_is_idempotent(self):
  from unittest.mock import patch
  p=self.plan();self.state['topics']=[{'id':'legacy-sql','title':'SQL','group':'TI'}]
  job={'status':'completed','kind':'map','result':{'disciplines':[{'name':'TI','topics':[{'title':'SQL','reference':'D1:1','quote':'SQL'}]}],'sources':[{'id':'D1','path':self.library[0]['path']}]}}
  body={'plan':p,'profile':'profile','job':'job','topics':['TI\nSQL'],'reviewed':True}
  with patch('catalog_import.concursos.get_job',return_value=job):
   imp.import_reviewed_map(self.root,self.c,body,self.state,self.library);imp.import_reviewed_map(self.root,self.c,body,self.state,self.library)
  program=self.call(action='detail',plan=p)['program'];self.assertEqual(len(program),1);self.assertEqual(program[0]['content_id'],'legacy-sql');self.assertEqual(len(program[0]['materials']),1)
 def test_multiple_roles_same_contest_edit_correct_profile(self):
  a=self.plan();first=self.call(action='list')['contests'][0]
  b=self.call(action='add-profile',contest=first['id'],role='Infra',year=2026)['plan'];self.assertNotEqual(a,b)
  second=next(r for r in self.call(action='list')['contests'] if r['plan_id']==b)
  self.call(action='save-contest',id=second['id'],profileId=second['profile_id'],name=second['name'],role='Infra editado',year=2026)
  result=self.call(action='list')['contests'];self.assertEqual(next(r for r in result if r['plan_id']==a)['role'],'TI');self.assertEqual(next(r for r in result if r['plan_id']==b)['role'],'Infra editado')
if __name__=='__main__':unittest.main()
