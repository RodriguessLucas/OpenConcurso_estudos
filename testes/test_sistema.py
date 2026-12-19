import unittest, tempfile, importlib.util, json, threading, urllib.request, urllib.error
from pathlib import Path
spec=importlib.util.spec_from_file_location('server',Path(__file__).resolve().parents[1]/'sistema/servidor.py'); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
class SystemTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory(); cls.original_root=mod.ROOT
  mod.ROOT=Path(cls.tmp.name);(mod.ROOT/'dados').mkdir();(mod.ROOT/'seeds').mkdir();(mod.ROOT/'sistema').mkdir()
  for f in ['conteudos.json','questoes.json','biblioteca.json']:(mod.ROOT/'seeds'/f).write_bytes((cls.original_root/'seeds'/f).read_bytes())
  (mod.ROOT/'sistema'/'index.html').write_text('painel');mod.DB=mod.ROOT/'dados/test.sqlite3'
  cls.server=mod.HTTPServer(('127.0.0.1',0),mod.Handler);cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start();cls.url=f'http://127.0.0.1:{cls.server.server_port}'
 @classmethod
 def tearDownClass(cls): cls.server.shutdown();cls.server.server_close();cls.tmp.cleanup()
 def request(self,path,data=None,origin=None):
  req=urllib.request.Request(self.url+path,data=json.dumps(data).encode() if data else None,headers={'Content-Type':'application/json',**({'Origin':origin} if origin else {})})
  return urllib.request.urlopen(req)
 def test_pdf_markdown_http_download_and_private_paths(self):
  import base64,pdf_markdown
  source=next((self.original_root/'materiais/provas').glob('bnb-2022-prova-objetiva-conhecimentos-gerais-*.pdf'))
  result=json.load(self.request('/api/acervo',dict(action='upload',title='PDF público teste HTTP',filename='prova.pdf',base64=base64.b64encode(source.read_bytes()).decode())))
  item=result['material'];job=pdf_markdown.wait(mod.ROOT,item);self.assertEqual(job['status'],'completed')
  preview=json.load(self.request('/api/acervo',dict(action='markdown-preview',path=item['path'])));self.assertIn('## Página 1',preview['markdown'])
  with self.request('/'+job['path']) as response:
   self.assertIn('attachment',response.headers['Content-Disposition']);self.assertIn(b'## P',response.read())
  with self.assertRaises(urllib.error.HTTPError):self.request('/acervo/'+item['assetId']+'/extraido.txt')
  with self.assertRaises(urllib.error.HTTPError):self.request('/acervo/markdown/../../ia-config.json')
 def test_guides_http_preview_review_and_read(self):
  from unittest.mock import patch
  item=json.load(self.request('/api/acervo',dict(action='upload',title='Fonte SQL teste HTTP',text='Normalização organiza tabelas.')))['material']
  body=dict(action='guide-generate',title='Normalização SQL',paths=[item['path']],consent=True)
  with patch('study_guides.ai_service.read_config',return_value=dict(model='teste')),patch('study_guides.ai_service.complete',return_value=json.dumps(dict(markdown='## Estudo\n\n'+'A normalização auxilia na organização dos dados. '*3+' [R1]'))):draft=json.load(self.request('/api/guides',body))
  with self.assertRaises(urllib.error.HTTPError):self.request('/api/guides',dict(action='guide-save',draft=draft['id']))
  saved=json.load(self.request('/api/guides',dict(action='guide-save',draft=draft['id'],reviewed=True)))
  read=json.load(self.request('/api/acervo',dict(action='read-local',path=saved['material']['path'])))
  self.assertTrue(read['generated']);self.assertIn('[R1]',read['markdown'])
  with self.request('/'+read['path']) as response:self.assertIn(b'Guia',response.read())
 def test_oauth_callback_is_clean_and_credentials_stay_server_side(self):
  import oauth_login
  from unittest.mock import patch
  start=json.load(self.request('/api/ai',dict(action='oauth-start',kind='openrouter')))
  pending=oauth_login.ATTEMPTS[start['ticket']]
  self.assertIn(':'+str(self.server.server_port)+'/auth/callback',pending['redirect'])
  url='/auth/callback?state='+pending['state']+'&code=private-callback-code'
  with patch('oauth_login.http_json',return_value={'key':'private-issued-key'}),patch('connections.discover',return_value=['chat-test']),patch.object(mod.Handler,'log_message') as log:
   with self.request(url) as response:
    self.assertTrue(response.url.endswith('/auth/result?ok=1'));self.assertEqual(response.headers['Referrer-Policy'],'no-referrer');self.assertNotIn(b'private',response.read())
   self.assertNotIn('private-callback-code',str(log.call_args_list))
  status=json.load(self.request('/api/ai',dict(action='oauth-status',ticket=start['ticket'])))
  self.assertEqual(status['status'],'connected')
  config=json.load(self.request('/api/ai/config'));self.assertNotIn('private-issued-key',json.dumps(config));self.assertEqual(config['authType'],'oauth')
  backup=json.load(self.request('/api/backup'));self.assertNotIn('private-issued-key',json.dumps(backup))
 def test_workflow_persistence_conflicts_backup(self):
  state=json.load(self.request('/api/state')); self.assertGreaterEqual(len(state['data']['topics']),47);self.assertGreater(len(state['data']['questions']),40)
  t=state['data']['topics'][0];t['status']='estudando';state['data']['sessions'].append(dict(id='s1',topic=t['id'],minutes=30,date='2026-12-08',notes='teste'));state['data']['reviews'].append(dict(id='r1',topic=t['id'],due='2026-12-09',done=False))
  result=json.load(self.request('/api/state',state));self.assertEqual(result['revision'],state['revision']+1);self.assertEqual(mod.read(),result)
  with self.assertRaises(urllib.error.HTTPError) as ctx:self.request('/api/state',state)
  self.assertEqual(ctx.exception.code,409)
  backup=json.load(self.request('/api/backup'));self.assertEqual(backup['data'],result['data']);self.assertTrue(list((mod.ROOT/'dados/backups').glob('*.json')))
  result['data']['reviews'][0].update(done=True,rating='Boa',completed='2026-12-09');json.load(self.request('/api/state',result))
 def test_invalid_backup_and_cross_origin(self):
  s=json.load(self.request('/api/state'));s['data']['topics'][0]['status']='invalido'
  with self.assertRaises(urllib.error.HTTPError) as ctx:self.request('/api/state',s)
  self.assertEqual(ctx.exception.code,400)
  with self.assertRaises(urllib.error.HTTPError) as ctx:self.request('/api/state',s,'https://example.com')
  self.assertEqual(ctx.exception.code,403)
 def test_files_and_traversal(self):
  self.assertEqual(self.request('/').status,200)
  with self.assertRaises(urllib.error.HTTPError) as ctx:self.request('/../dados/test.sqlite3')
  self.assertEqual(ctx.exception.code,404)
 def test_private_content_upload_preview_and_servable_scope(self):
  material=json.load(self.request('/api/acervo',dict(action='upload',title='Material particular',text='1 Questão de teste')));aid=material['material']['assetId']
  with self.request('/acervo/'+aid+'/original.txt') as response:self.assertIn(b'Quest',response.read())
  with self.assertRaises(urllib.error.HTTPError):self.request('/acervo/'+aid+'/extraido.txt')
  with self.assertRaises(urllib.error.HTTPError):self.request('/acervo/'+aid+'/../../ia-config.json')
  self.assertTrue(any(x.get('assetId')==aid for x in json.load(self.request('/api/library'))))
  q=dict(number=1,prompt='Item de teste',type='ce',options={},answer=None,pages=[1],answerPages=[])
  draft=json.load(self.request('/api/acervo',dict(action='import-json',material=aid,first=1,last=1,questions=[q])))
  q=draft['questions'][0]|dict(answer='Certo',reviewed=True);tid=json.load(self.request('/api/state'))['data']['topics'][0]['id'];body=dict(action='save-questions',material=aid,draft=draft['id'],topic=tid,questions=[q]);saved=json.load(self.request('/api/acervo',body));self.assertEqual(saved['added'],1);self.assertEqual(json.load(self.request('/api/acervo',body))['added'],0);self.assertFalse(next(x for x in saved['data']['questions'] if x['id'] in saved['importedIds'])['official'])
 def test_contest_profile_and_mapping_require_review(self):
  import concursos,acervo
  p=json.load(self.request('/api/concursos',dict(action='save-profile',name='BNB teste',board='Cebraspe',institute='BNB',years=[2022],exams=[],sourcePaths=[],urls=[],hours=2,dailyQuestions=30)))
  detail=json.load(self.request('/api/concursos',dict(action='get',profile=p['id'])));self.assertGreater(detail['statistics']['total'],0)
  material=acervo.upload(mod.ROOT,dict(title='Edital particular de teste',text='Disciplina: Tecnologia. Assunto: SQL.'))['material'];jid='22222222-2222-2222-2222-222222222222'
  acervo.atomic(concursos.job_file(mod.ROOT,p['id'],jid),dict(id=jid,profile=p['id'],kind='map',status='completed',result=dict(disciplines=[dict(name='Tecnologia',topics=[dict(title='SQL',reference='D1:1',quote='Assunto: SQL.')])],sources=[dict(id='D1',path=material['path'])])))
  body=dict(action='apply-map',profile=p['id'],job=jid,topics=['Tecnologia\nSQL'],reviewed=False)
  with self.assertRaises(urllib.error.HTTPError):self.request('/api/concursos',body)
  body['reviewed']=True;one=json.load(self.request('/api/concursos',body));two=json.load(self.request('/api/concursos',body));self.assertEqual(one['topicIds'],two['topicIds']);self.assertTrue(one['topicIds'])
 def test_catalog_http_and_full_backup_preview(self):
  import base64
  health=json.load(self.request('/api/health'));self.assertEqual(health['version'],'0.5.1')
  result=json.load(self.request('/api/catalog',dict(action='save-contest',name='Teste universal',role='Desenvolvimento',year=2026)))
  plan=result['plan'];node=json.load(self.request('/api/catalog',dict(action='save-node',plan=plan,title='Tópico de teste',kind='topic')))['program'][0]
  detail=json.load(self.request('/api/catalog',dict(action='detail',plan=plan)));self.assertEqual(detail['program'][0]['id'],node['id'])
  payload=self.request('/api/backup/full').read();self.assertEqual(payload[:2],b'PK')
  preview=json.load(self.request('/api/backup/restore',dict(base64=base64.b64encode(payload).decode())))
  self.assertGreater(preview['questions'],500)
  with self.assertRaises(urllib.error.HTTPError) as ctx:self.request('/api/catalog',dict(action='list'),'https://externo.example')
  self.assertEqual(ctx.exception.code,403)
 def test_trail_http_preview_timer_and_private_snapshot(self):
  def post(body):
   with self.request('/api/trail',body) as response:return json.load(response)
  with self.request('/api/catalog',dict(action='save-contest',name='Trilha HTTP teste',role='TI',year=2026)) as response:plan=json.load(response)['plan']
  with self.request('/api/catalog',dict(action='save-node',plan=plan,title='SQL da trilha')) as response:node=json.load(response)['program'][0]['id']
  task=post(dict(action='add-task',plan=plan,node=node,minutes=25))['item'];post(dict(action='start',plan=plan,item=task));post(dict(action='pause',plan=plan,item=task));r=post(dict(action='complete',plan=plan,item=task,actualMinutes=20));self.assertTrue(any(s.get('trailItem')==task for s in r['state']['data']['sessions']));self.assertTrue(post(dict(action='complete',plan=plan,item=task))['alreadyCompleted'])
  d=post(dict(action='dashboard',plan=plan));p=post(dict(action='preview',plan=plan,**{k:v for k,v in d['settings'].items() if k!='revision'}))['proposal'];post(dict(action='apply',plan=plan,proposal=p['id'],reviewed=True));self.assertTrue(list((mod.ROOT/'dados/backups').glob('antes-trilha-*.sqlite3')))
  with self.assertRaises(urllib.error.HTTPError):post(dict(action='start',plan=plan,item='inexistente'))

 def test_chat_prepares_bnb_exam_and_statistics_without_paid_provider(self):
  from unittest.mock import patch
  body={'action':'assistant','instruction':'crie um simulado BNB desenvolvimento com 4 questões de cada área'}
  before=mod.read()['data']
  with patch('ai_routes.ai_service.complete') as model:
   with self.request('/api/ai',body) as response:result=json.load(response)
  model.assert_not_called();action=result['actions'][0];self.assertEqual(action['type'],'exam');lookup={q['id']:q for q in before['questions']}
  self.assertGreater(len(action['ids']),10)
  for qid in action['ids']:self.assertEqual(lookup[qid]['institute'],'BNB');self.assertNotIn('Infraestrutura',lookup[qid]['exam'])
  self.assertEqual(mod.read()['data']['exams'],before['exams'])
  with self.request('/api/ai',{'action':'assistant','instruction':'mostre minhas estatísticas nos últimos 30 dias'}) as response:report=json.load(response)
  self.assertEqual(report['actions'][0]['type'],'report');self.assertIn('tentativas',report['response'])

 def test_study_quality_http_report_and_evidence(self):
  contest=json.load(self.request('/api/catalog',dict(action='save-contest',name='BNB TI teste qualidade',role='Desenvolvimento',year=2022)));plan=contest['plan']
  node=json.load(self.request('/api/catalog',dict(action='save-node',plan=plan,title='Algoritmos do edital',kind='topic')))['program'][0]
  report=json.load(self.request('/api/catalog',dict(action='quality-report',plan=plan)));self.assertEqual(report['summary']['topics'],1);self.assertEqual(report['summary']['topicsFullyReviewed'],0)
  item=report['items'][0];body=dict(action='quality-save',plan=plan,target=item['id'],fingerprint=item['fingerprint'],reviewVersion=0,reviewer='Teste HTTP',confirmed=True,checks={key:dict(status='pass',evidence='Edital TI 2022, página 27: tópico conferido.') for key in ['alignment','depth']})
  saved=json.load(self.request('/api/catalog',body));self.assertTrue(saved['saved']);current=json.load(self.request('/api/catalog',dict(action='quality-report',plan=plan)));self.assertEqual(current['summary']['targetsWithReview'],1);self.assertEqual(current['summary']['topicsFullyReviewed'],0,'Sem material/questões não se converte revisão em cobertura')

if __name__=='__main__':unittest.main()
