import copy,json,sqlite3,sys,tempfile,unittest,datetime
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import trail_service as t,trail_schedule as schedule,trail_diagnostics as diag,trail_videos as videos,catalog_service as cat,servidor,backup_service
class TrailTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);(self.root/'dados').mkdir();self.db=self.root/'dados/estudos.sqlite3';self.c=sqlite3.connect(self.db);self.c.row_factory=sqlite3.Row;cat.setup(self.c);t.setup(self.c)
  self.data={'topics':[],'questions':[{'id':'q','topic':'legacy','prompt':'SQL?','answer':'A','source':'Oficial de teste','explanation':'Referência'}],'attempts':[{'id':'a','question':'q','correct':False,'selected':'B','date':t.today().isoformat(),'reasoning':'Confundi chave e índice','reasoningStage':'before','confidence':'high'}],'sessions':[],'reviews':[],'exams':[]}
  self.c.execute('CREATE TABLE estado(id INTEGER PRIMARY KEY,revision INTEGER,json TEXT)');self.c.execute('INSERT INTO estado VALUES(1,0,?)',(json.dumps(self.data),));self.c.commit()
  self.plan=self.call(action='save-contest',name='BNB de teste',role='TI',year=2026)['plan'];self.node=self.call(action='save-node',plan=self.plan,title='Banco de dados')['program'][0];self.call(action='link-question',node=self.node['id'],question='q')
 def tearDown(self):self.c.close();self.tmp.cleanup()
 def call(self,**b):return cat.handle(self.c,b,self.data,[])
 def op(self,action,**b):return t.operate(self.c,{'action':action,'plan':self.plan,**b},self.data,servidor.validate,lambda c:None)
 def cfg(self,**b):return {'plan':self.plan,'weeklyMinutes':[60]*7,'targetDate':(t.today()+datetime.timedelta(days=7)).isoformat(),'targetType':'personal','blockMinutes':25,'effortPerTopic':60,'practiceMinutes':15,**b}
 def task(self,**b):return self.op('add-task',**{'node':self.node['id'],'minutes':25,**b})['item']
 def test_complete_idempotent_history_reviews_and_plan_isolation(self):
  task=self.task();self.op('start',item=task);self.op('pause',item=task);r=self.op('complete',item=task,actualMinutes=24);self.assertEqual(len(r['state']['data']['sessions']),1);self.assertEqual(len(r['state']['data']['reviews']),3);self.assertTrue(self.op('complete',item=task,actualMinutes=24)['alreadyCompleted']);d=t.dashboard(self.c,self.plan,t.state(self.c));self.assertEqual(d['studiedMinutesToday'],24);other=self.call(action='save-contest',name='Outro',role='TI',year=2026)['plan'];self.assertEqual(t.dashboard(self.c,other,t.state(self.c))['items'],[])
 def test_single_timer_cross_plan(self):
  first=self.task();second=self.task();self.op('start',item=first)
  with self.assertRaises(ValueError):self.op('start',item=second)
  self.op('pause',item=first);self.op('start',item=second);self.assertEqual(t.item(self.c,second)['status'],'running')
 def test_review_recall_required_and_linked_legacy_review_completed(self):
  task=self.task(kind='review')
  with self.assertRaises(ValueError):self.op('complete',item=task,actualMinutes=10,recall='',rating='good')
  result=self.op('complete',item=task,actualMinutes=10,recall='Recordei os relacionamentos',rating='partial');self.assertEqual(result['state']['data']['reviews'][0]['due'],(t.today()+datetime.timedelta(days=3)).isoformat())
 def test_schedule_capacity_rest_shortage_and_reapply(self):
  p=schedule.preview(self.c,self.cfg(weeklyMinutes=[0]*7),self.data)['proposal'];self.assertEqual(len(p['items']),0);self.assertGreater(p['summary']['missingMinutes'],0)
  p=schedule.preview(self.c,self.cfg(weeklyMinutes=[15]*7),self.data)['proposal'];self.assertTrue(all(sum(i['minutes'] for i in d['items'])<=d['capacity'] for d in p['days']));b={'plan':self.plan,'proposal':p['id'],'reviewed':True};schedule.apply(self.c,b,self.data);count=self.c.execute('SELECT count(*) FROM trail_items').fetchone()[0];self.assertTrue(schedule.apply(self.c,b,self.data)['alreadyApplied']);self.assertEqual(count,self.c.execute('SELECT count(*) FROM trail_items').fetchone()[0])
 def test_stale_preview_rejected_and_running_done_preserved(self):
  p=schedule.preview(self.c,self.cfg(),self.data)['proposal'];task=self.task();self.op('start',item=task)
  with self.assertRaises(ValueError):schedule.apply(self.c,{'plan':self.plan,'proposal':p['id'],'reviewed':True},self.data)
  p=schedule.preview(self.c,self.cfg(),t.state(self.c))['proposal'];schedule.apply(self.c,{'plan':self.plan,'proposal':p['id'],'reviewed':True},self.data);self.assertEqual(t.item(self.c,task)['status'],'running')
 def test_confirmed_parent_weight_and_errors(self):
  parent=self.call(action='save-node',plan=self.plan,title='Disciplina',kind='discipline',weight=3,weightConfirmed=True)['program'][-1];self.call(action='save-node',id=self.node['id'],plan=self.plan,parent=parent['id'],title='Banco');n=t.node(self.c,self.plan,self.node['id'],self.data);self.assertEqual(n['confirmedWeight'],3);self.assertEqual(n['metrics']['gaps'],1);self.assertGreater(n['priority'],3)
 def test_diagnosis_human_review_remediation_and_answer_unchanged(self):
  d=diag.suggest(self.root,self.c,{'plan':self.plan,'node':self.node['id'],'attempt':'a'},self.data)['diagnosis'];self.assertEqual(d['reasoningStage'],'before');b={'plan':self.plan,'diagnosis':d['id'],'category':'aplicacao','analysis':'Confusão entre conceitos','nextStep':'Rever chaves e índices','remediation':True,'reviewed':True};r=diag.confirm(self.c,b,self.data,servidor.validate,lambda c:None);self.assertEqual(r['state']['data']['questions'],self.data['questions']);self.assertEqual(len(r['state']['data']['reviews']),3);self.assertTrue(diag.confirm(self.c,b,self.data,servidor.validate,lambda c:None)['alreadyConfirmed'])
 def test_ai_rejects_invented_reference(self):
  with patch('trail_diagnostics.ai_service.read_config',return_value={'model':'test','localKnowledge':False}),patch('trail_diagnostics.ai_service.complete',return_value=json.dumps({'category':'lacuna','analysis':'a','nextStep':'b','references':['inventada']})):
   with self.assertRaises(ValueError):diag.suggest(self.root,self.c,{'plan':self.plan,'node':self.node['id'],'attempt':'a','useAI':True},self.data)
 def test_video_search_cache_link_and_url_validation(self):
  for bad in ['https://youtube.com.evil/watch?v=abcdefghijk','http://youtube.com/watch?v=abcdefghijk','https://user@youtube.com/watch?v=abcdefghijk','https://www.youtube.com/results?search_query=x']:
   with self.assertRaises(ValueError):videos.canonical(bad)
  self.assertEqual(videos.canonical('https://youtu.be/abcdefghijk?t=2'),'https://www.youtube.com/watch?v=abcdefghijk')
  with patch('trail_videos.public_search',return_value=[]),patch('trail_videos.ai_service.read_store',return_value={}),patch('trail_videos.web_sources.search',return_value={'results':[{'url':'https://youtu.be/abcdefghijk','title':'Aula real encontrada'}]}):s=videos.search(self.root,self.c,{'plan':self.plan,'node':self.node['id']},self.data)['search']
  b={'plan':self.plan,'node':self.node['id'],'search':s['id'],'index':0,'reviewed':True,'addTask':True};first=videos.link(self.c,b,self.data);self.assertEqual(first,videos.link(self.c,b,self.data));self.assertEqual(self.c.execute('SELECT count(*) FROM trail_items').fetchone()[0],1)
 def test_backup_retains_trail_not_credentials(self):
  self.task();(self.root/'dados/ia-config.json').write_text('PRIVATE');payload=backup_service.export(self.root,self.db);z,m=backup_service.inspect(payload);self.assertNotIn('ia-config.json',z.namelist());self.c.close();backup_service.restore(self.root,self.db,payload,True);self.c=sqlite3.connect(self.db);self.c.row_factory=sqlite3.Row;self.assertEqual(self.c.execute('SELECT count(*) FROM trail_items').fetchone()[0],1)
 def test_invalid_dates_and_config(self):
  with self.assertRaises(ValueError):schedule.preview(self.c,self.cfg(targetDate='not a date'),self.data)
  with self.assertRaises(ValueError):schedule.preview(self.c,self.cfg(targetType='exam',targetSource=''),self.data)
  with self.assertRaises(ValueError):self.task(minutes=0)

 def test_public_youtube_metadata_and_no_script_execution(self):
  markup='<script>var ytInitialData = '+json.dumps({'contents':[{'videoRenderer':{'videoId':'abcdefghijk','title':{'runs':[{'text':'SQL de referência'}]},'ownerText':{'runs':[{'text':'Canal público'}]}}},{'videoRenderer':{'videoId':'bad','title':{'simpleText':'Inválido'}}}]})+';</script>'
  rows=videos.parse_public_results(markup);self.assertEqual(len(rows),1);self.assertEqual(rows[0]['title'],'SQL de referência');self.assertEqual(rows[0]['channel'],'Canal público');self.assertFalse(rows[0]['verifiedMetadata']);self.assertEqual(videos.parse_public_results('<html>Consentimento</html>'),[])
 def test_paused_task_preserved_during_replan(self):
  p=schedule.preview(self.c,self.cfg(),self.data)['proposal'];schedule.apply(self.c,{'plan':self.plan,'proposal':p['id'],'reviewed':True},self.data);task=self.c.execute("SELECT id FROM trail_items WHERE source LIKE 'calendar:%' LIMIT 1").fetchone()[0]
  with self.c:self.c.execute('UPDATE trail_items SET elapsed_seconds=120 WHERE id=?',(task,))
  p=schedule.preview(self.c,self.cfg(),self.data)['proposal'];schedule.apply(self.c,{'plan':self.plan,'proposal':p['id'],'reviewed':True},self.data);self.assertEqual(t.item(self.c,task)['status'],'pending');self.assertEqual(t.item(self.c,task)['elapsed_seconds'],120)

 def test_existing_session_reserves_daily_capacity_without_double_counting(self):
  data=copy.deepcopy(self.data);data['sessions'].append({'id':'old','topic':self.node['content_id'],'minutes':30,'date':t.today().isoformat()})
  p=schedule.preview(self.c,self.cfg(),data)['proposal'];self.assertEqual(p['days'][0]['reserved'],30);self.assertLessEqual(sum(i['minutes'] for i in p['days'][0]['items']),30)
