import copy,json,sys,tempfile,time,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'sistema'))
import concursos,acervo
class ConcursosTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);(self.root/'seeds').mkdir();(self.root/'seeds/biblioteca.json').write_text('[]');skill=self.root/'sistema/skills/engenharia-reversa';skill.mkdir(parents=True);(skill/'SKILL.md').write_text((ROOT/'sistema/skills/engenharia-reversa/SKILL.md').read_text())
  self.data=dict(topics=[dict(id='sql',title='SQL',group='TI',notes='minha nota',status='estudando')],questions=[dict(id='q1',topic='sql',prompt='Uma transação deve preservar a consistência dos dados.',answer='Errado',options={},official=True,board='Cebraspe',institute='BNB',year='2022',exam='TI',source='BNB 2022 · q1',type='ce')],attempts=[dict(id='a1',question='q1',correct=False,date='2026-12-09')],reviews=[],sessions=[],exams=[])
 def create(self,**extra):
  body=dict(name='Concurso TI',role='TI',board='Cebraspe',institute='BNB',years=[2022],sourcePaths=[],urls=[],exams=[],hours=2,dailyQuestions=30);body.update(extra);return concursos.save_profile(self.root,body)
 def test_profiles_weights_and_sample_are_not_guessed(self):
  p=self.create(weights={'TI':4});self.assertEqual(p['weights'],{});s=concursos.statistics(self.data,p);self.assertEqual(s['total'],1);self.assertIsNone(s['subjects'][0]['priority'])
  p=self.create(weights={'TI':4},weightsConfirmed=True);s=concursos.statistics(self.data,p);self.assertEqual(s['subjects'][0]['priority'],4);self.assertEqual(s['errors'],['q1'])
  data=copy.deepcopy(self.data);q=data['questions'][0]
  for changes in [dict(id='annulled',annulled=True),dict(id='ai',official=False,aiGenerated=True),dict(id='other',board='Outra'),dict(id='year',year='2020')]:data['questions'].append(q|changes)
  self.assertEqual(concursos.statistics(data,p)['total'],1)
 def test_zero_is_missing_sample_not_fake_incidence(self):
  p=self.create(board='FGV');s=concursos.statistics(self.data,p);self.assertEqual(s['total'],0);self.assertEqual(s['errors'],[])
  with self.assertRaises(ValueError):self.create(weights={'TI':float('nan')},weightsConfirmed=True)
  with self.assertRaises(ValueError):self.create(urls=['https://user:secret@example.org/x'])
 def test_mapping_requires_literal_page_evidence(self):
  pages=[dict(reference='D1:1',text='Banca: Cebraspe. Conteúdo: Banco de dados. Linguagem SQL e transações.')]
  raw=dict(facts=[dict(field='banca',value='Cebraspe',reference='D1:1',quote='Banca: Cebraspe.'),dict(field='vagas',value='999',reference='D1:1',quote='Banca: Cebraspe.')],disciplines=[dict(name='Banco de dados',reference='D1:1',quote='Conteúdo: Banco de dados.',topics=[dict(title='Linguagem SQL',reference='D1:1',quote='Linguagem SQL e transações.'),dict(title='Tema inventado',reference='D1:99',quote='Linguagem SQL e transações.')])])
  facts,ds,rejected=concursos.validate_mapping(raw,pages);self.assertEqual(len(facts),1);self.assertEqual(len(ds[0]['topics']),1);self.assertEqual(rejected,2)
 def test_reverse_count_uses_valid_unique_questions_and_zero_topics(self):
  targets=[dict(key='T1',subject='TI',title='Transações',reference='D1:1'),dict(key='T2',subject='TI',title='Redes',reference='D1:1')];qs=self.data['questions'];rows=[dict(questionId='q1',topicKey='T1',quote='preservar a consistência dos dados'),dict(questionId='q1',topicKey='T2',quote='preservar a consistência dos dados')]
  with self.assertRaises(ValueError):concursos.validate_assignments(rows,qs,targets)
  assignments=concursos.validate_assignments(rows[:1],qs,targets);result=concursos.reverse_statistics(assignments,qs,targets,self.create(),5);self.assertEqual(result['assigned'],1);self.assertEqual(result['rows'][1]['questions'],0);self.assertEqual(result['rows'][0]['share'],100);self.assertEqual(result['totalAvailable'],5)
 def wait(self,pid,jid):
  deadline=time.monotonic()+5
  while (str(self.root),pid,jid) in concursos.ACTIVE and time.monotonic()<deadline:time.sleep(.01)
  self.assertNotIn((str(self.root),pid,jid),concursos.ACTIVE);return concursos.get_job(self.root,pid,jid)
 def test_background_map_apply_preserves_existing_progress(self):
  material=acervo.upload(self.root,dict(title='Edital de teste',text='Banca: Cebraspe. Conteúdo: Banco de dados. Linguagem SQL e transações.'))['material'];p=self.create(sourcePaths=[material['path']])
  extracted=dict(facts=[dict(field='banca',value='Cebraspe',reference='D1:1',quote='Banca: Cebraspe.')],disciplines=[dict(name='Banco de dados',reference='D1:1',quote='Conteúdo: Banco de dados.',topics=[dict(title='Linguagem SQL',reference='D1:1',quote='Linguagem SQL e transações.')])]);strategy=dict(summary='Amostra pequena: conferir o mapa.',actions=[dict(title='Treinar',details='Revisar transações.',references=['D1:1'])],traps=[],assignments=[dict(questionId='q1',topicKey='T1',quote='preservar a consistência dos dados')])
  with patch('concursos.ai_service.read_config',return_value=dict(provider='compatible',model='mock',key='private-not-saved')),patch('concursos.ai_service.complete',side_effect=[json.dumps(extracted),json.dumps(strategy)]) as complete:
   job=concursos.launch(self.root,p['id'],'map',lambda:{'data':self.data},{});job=self.wait(p['id'],job['id']);self.assertEqual(job['status'],'completed',job);self.assertEqual(complete.call_count,2)
  self.assertNotIn('private-not-saved',json.dumps(job));self.assertEqual(job['result']['reverseMap']['assigned'],1)
  body=dict(profile=p['id'],job=job['id'],topics=['Banco de dados\nLinguagem SQL'],reviewed=False)
  with self.assertRaises(ValueError):concursos.apply_mapping(self.root,body,self.data)
  body['reviewed']=True;ids=concursos.apply_mapping(self.root,body,self.data);again=concursos.apply_mapping(self.root,body,self.data);self.assertEqual(ids,again);self.assertEqual(len(self.data['topics']),2);self.assertEqual(self.data['topics'][0]['notes'],'minha nota');self.assertEqual(len(self.data['attempts']),1)
 def test_restart_marks_job_interrupted_without_api_calls(self):
  p=self.create();jid='11111111-1111-1111-1111-111111111111';acervo.atomic(concursos.job_file(self.root,p['id'],jid),dict(id=jid,profile=p['id'],kind='map',status='running',message='x'))
  with patch('concursos.ai_service.complete') as complete:self.assertEqual(concursos.get_job(self.root,p['id'],jid)['status'],'interrupted');complete.assert_not_called()
 def test_wrong_item_needs_correct_excerpt_and_export_requires_review(self):
  p=self.create();inputs,skipped=concursos.card_inputs(self.data,p,dict(items=[dict(questionId='q1',excerpt='')]));self.assertFalse(inputs);self.assertEqual(len(skipped),1)
  excerpt='As transações preservam a consistência quando as regras de integridade são respeitadas.';response=dict(cards=[dict(questionId='q1',front='O que a consistência exige?',back='Respeitar as regras de integridade.',quote='regras de integridade são respeitadas')])
  with patch('concursos.ai_service.read_config',return_value=dict(provider='compatible',model='mock')),patch('concursos.ai_service.complete',return_value=json.dumps(response)):
   j=concursos.launch(self.root,p['id'],'cards',lambda:{'data':self.data},dict(items=[dict(questionId='q1',excerpt=excerpt)]));j=self.wait(p['id'],j['id'])
  self.assertEqual(j['status'],'completed');card=j['result']['cards'][0];body=dict(profile=p['id'],job=j['id'],cards=[dict(id=card['id'],front=card['front'],back=card['back'],reviewed=False)])
  with self.assertRaises(ValueError):concursos.save_cards(self.root,body)
  body['cards'][0].update(reviewed=True,back='<script>alert(1)</script>\nTexto conferido');concursos.save_cards(self.root,body);concursos.save_cards(self.root,body);export=concursos.export_cards(self.root,p['id']);self.assertEqual(export['count'],1);self.assertNotIn('<script>',export['content']);self.assertIn('&lt;script&gt;',export['content']);self.assertEqual(len(export['content'].strip().split('\t')),3)
 def test_missing_model_does_not_create_task(self):
  p=self.create()
  with patch('concursos.ai_service.read_config',return_value={'model':''}):
   with self.assertRaises(ValueError):concursos.launch(self.root,p['id'],'map',lambda:{'data':self.data},{})
  self.assertEqual(list((concursos.directory(self.root)/p['id']).glob('tarefa-*')),[])
 def test_packaged_method_and_external_catalog_are_attributed(self):
  m=concursos.method(ROOT);self.assertEqual(m['license'],'CC BY 4.0');self.assertIn('Valter Rodrigues',m['protocol']);refs=concursos.references(ROOT);self.assertEqual(len(refs['items']),50);self.assertTrue(any(x['commercial'] for x in refs['items']));self.assertTrue(all('redir_token' not in x['url'] for x in refs['items']));self.assertTrue(all(x['source']=='https://github.com/programacaodinamica/edital-bb' for x in refs['items']))
