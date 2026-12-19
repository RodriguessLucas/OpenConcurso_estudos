import unittest,tempfile,json,sys,sqlite3
from pathlib import Path
from contextlib import contextmanager
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import quality,ai_routes
Q=dict(prompt='Qual propriedade protege uma transação confirmada?',options={a:'Texto '+a for a in 'ABCDE'},answer='A',explanation='Solução',difficulty='Média',rationale={a:'Justificativa '+a for a in 'ABCDE'},topic='ti',references=[])
def response(answer='A'):
 return dict(solvedAnswer=answer,difficulty='Média',summary='Revisão técnica',checks=[dict(id=k,status='pass',reason='Critério verificado por raciocínio.',evidence=[]) for k,*_ in quality.CRITERIA],suggestions=[])
class QualityTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);(self.root/'dados').mkdir()
  @contextmanager
  def connect():
   c=sqlite3.connect(self.root/'dados/test.sqlite3')
   try:yield c;c.commit()
   finally:c.close()
  self.connect=connect
 def tearDown(self):self.tmp.cleanup()
 def test_scores_and_critical_divergence_override_model_claims(self):
  official=[dict(reference='O1')];report=quality.parse_report(json.dumps(response()),Q,official,[],False)
  self.assertEqual(report['score'],100);self.assertEqual(report['verdict'],'ready')
  report=quality.parse_report(json.dumps(response('B')),Q,official,[],False);self.assertEqual(report['verdict'],'needs_changes');self.assertEqual(report['checks'][0]['status'],'fail')
  report=quality.parse_report(json.dumps(response()),Q,official,[],True);self.assertEqual(report['verdict'],'needs_changes');self.assertEqual(report['checks'][-1]['status'],'fail')
 def test_missing_criterion_or_invented_source_rejected(self):
  r=response();r['checks'].pop()
  with self.assertRaises(ValueError):quality.parse_report(json.dumps(r),Q,[],[],False)
  r=response();r['checks'][0]['evidence']=['O999']
  with self.assertRaises(ValueError):quality.parse_report(json.dumps(r),Q,[],[],False)
 def test_failed_noncritical_check_still_requires_changes(self):
  r=response();r['checks'][3]['status']='fail';report=quality.parse_report(json.dumps(r),Q,[dict(reference='O1')],[],False);self.assertGreaterEqual(report['score'],85);self.assertEqual(report['verdict'],'needs_changes')
 def test_clean_conversation_pinned_model_and_no_chat_history(self):
  config=dict(provider='mock',model='review-model',key='private-key',localKnowledge=False)
  with patch('quality.examples',return_value=[dict(reference='O1',prompt='Exemplo oficial',source='Prova')]),patch('quality.seeding.official_questions',return_value=[]),patch('quality.ai_service.complete',return_value=json.dumps(response())) as complete:
   result=quality.evaluate(self.root,{**Q,'messages':['histórico privado não solicitado'],'personalNotes':'nota-privada-nao-enviar'},config)
  prompt=complete.call_args.args[1];self.assertIn('conversa nova',prompt);self.assertIn('Exemplo oficial',prompt);self.assertNotIn('private-key',prompt);self.assertNotIn('messages',prompt);self.assertNotIn('histórico privado não solicitado',prompt);self.assertNotIn('nota-privada-nao-enviar',prompt);self.assertEqual(complete.call_args.kwargs['connection']['model'],'review-model');self.assertEqual(result['verdict'],'ready')
 def test_background_job_does_not_store_secrets_and_survives_restart_as_interrupted(self):
  with patch('quality.ai_service.read_config',return_value=dict(provider='mock',model='review-model',key='private-key')),patch.object(quality.EXECUTOR,'submit'):
   job=quality.start(self.root,self.connect,[Q])
  self.assertEqual(job['status'],'queued');self.assertNotIn('private-key',json.dumps(job));self.assertNotIn('questions',job)
  stored=quality.get(self.connect,job['id']);stored['instance']='previous-process';quality.put(self.connect,stored)
  result=quality.get(self.connect,job['id']);self.assertEqual(result['status'],'interrupted')
  with quality.LOCK:quality.ACTIVE.discard(job['id'])
 def test_worker_partial_failure_never_auto_imports(self):
  config=dict(provider='mock',model='review-model',key='private-key');job=dict(id='test-job',instance=quality.INSTANCE,status='queued',questions=[Q,Q],total=2,completed=0,reports=[],fingerprint=quality.fingerprint([Q,Q]))
  with patch('quality.evaluate',side_effect=[dict(verdict='ready'),ValueError('resposta inválida')]):quality.worker(self.root,self.connect,job,config,'')
  saved=quality.get(self.connect,'test-job');self.assertEqual(saved['status'],'completed');self.assertEqual(saved['completed'],2);self.assertEqual(saved['reports'][1]['status'],'error');self.assertNotIn('private-key',json.dumps(saved))
  with self.connect() as c:self.assertIsNone(c.execute("SELECT name FROM sqlite_master WHERE name='estado'").fetchone())
 def test_pausing_pinned_connection_stops_following_calls(self):
  job=dict(id='paused-job',instance=quality.INSTANCE,status='queued',questions=[Q],total=1,completed=0,reports=[])
  config=dict(id='connection-id',provider='mock',model='review-model')
  with patch('quality.ai_service.read_store',return_value={'connections':[dict(id='connection-id',enabled=False)]}),patch('quality.evaluate') as evaluate:quality.worker(self.root,self.connect,job,config,'');evaluate.assert_not_called()
  self.assertEqual(quality.get(self.connect,'paused-job')['reports'][0]['status'],'error')
 def test_valid_generation_starts_review_without_history_or_extra_blocking_call(self):
  config=dict(provider='mock',model='generator',key='private-key')
  with patch('ai_routes.ai_service.read_config',return_value=config),patch('ai_routes.ai_service.public_config',return_value=dict(provider='mock',model='generator')),patch('ai_routes.ai_service.complete',return_value=json.dumps([Q])) as complete,patch.object(quality.EXECUTOR,'submit'):
   result=ai_routes.handle(self.root,self.connect,lambda:{'data':{'questions':[],'topics':[dict(id='ti',title='TI')]}},dict(action='generate',count=1))
  self.assertIn('qualityJob',result);self.assertEqual(complete.call_count,1);self.assertEqual(result['qualityJob']['status'],'queued');self.assertNotIn('private-key',json.dumps(result))
  with quality.LOCK:quality.ACTIVE.discard(result['qualityJob']['id'])
 def test_general_subjects_have_explicit_acceptance_criteria(self):
  criterion=next(c for c in quality.CRITERIA if c[0]=='syllabus');self.assertIn('Língua Portuguesa',criterion[4]);self.assertIn('Raciocínio Lógico',criterion[4]);self.assertIn('Não exigir conteúdo técnico',criterion[4])
  report=quality.parse_report(json.dumps(response('B')),Q,[dict(reference='O1')],[],False);self.assertEqual(report['verdict'],'needs_changes')
if __name__=='__main__':unittest.main()
