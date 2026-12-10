import copy,json,sys,unittest,datetime,tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import assistant_intents as i,chat_actions as chat
class IntentTests(unittest.TestCase):
 def setUp(self):
  self.data={'topics':[{'id':'sql','title':'SQL','group':'Banco de dados'},{'id':'pt','title':'Textos','group':'Língua Portuguesa'},{'id':'infra','title':'Redes','group':'Redes'}], 'questions':[],'attempts':[],'sessions':[],'reviews':[],'exams':[]}
  for tid,exam,count in [('sql','Desenvolvimento de Sistemas',6),('pt','Conhecimentos gerais - cargos 1 e 2',2),('infra','Infraestrutura e Segurança da Informação',5)]:
   for n in range(count):self.data['questions'].append({'id':tid+str(n),'topic':tid,'prompt':tid+' exemplo','source':'BNB 2022 '+exam,'exam':exam,'institute':'BNB','board':'Cebraspe','year':2022,'official':True,'answer':'Certo'})
  self.data['questions'].append({**self.data['questions'][0],'id':'annulled','annulled':True});self.root=Path('/tmp')
 def handle(self,text,**b):return chat.handle(self.root,None,lambda:{'data':self.data},{'instruction':text,**b},8765)
 def test_exact_screenshot_request_distributed_existing_bnb(self):
  text='gostaria que com base nos dados que temos criasse um simulado de treino com questões do banco do nordeste para o cargo de desenvolvimento, como cai na banca oficial. Só que um número menor de questões, pode ser 4 questões de cada área.'
  with patch('ai_routes.ai_service.complete') as complete:r=self.handle(text)
  complete.assert_not_called();a=r['actions'][0];self.assertEqual(a['type'],'exam');self.assertEqual(len(a['ids']),6);self.assertEqual(len(set(a['ids'])),6);self.assertFalse(any(q.startswith('infra') for q in a['ids']));self.assertNotIn('annulled',a['ids']);self.assertEqual(a['criteria']['institute'],'BNB');self.assertEqual(a['setup']['count'],6);self.assertIn('2/4',r['response']);self.assertIn('não reproduz pesos',r['response']);self.assertEqual(len(self.data['exams']),0)
 def test_selection_does_not_search_entire_request(self):
  r=self.handle('Por favor quero cinco questões do Banco do Nordeste sobre SQL para estudar.');self.assertEqual(len(r['actions'][0]['ids']),5);self.assertEqual(r['actions'][0]['criteria']['institute'],'BNB')
 def test_generation_dispatches_existing_quality_flow(self):
  before=copy.deepcopy(self.data)
  with patch('ai_routes.handle',return_value={'questions':[{'prompt':'Rascunho'}],'qualityJob':{'id':'quality'}}) as call:r=self.handle('Crie 2 questões inéditas difíceis sobre SQL com base nos meus erros',material='acervo/referencia.txt')
  b=call.call_args.args[3];self.assertEqual(b['action'],'generate');self.assertEqual(b['count'],2);self.assertTrue(b['useErrors']);self.assertEqual(b['difficulty'],'Difícil');self.assertEqual(b['material'],'acervo/referencia.txt');self.assertEqual(r['actions'][0]['type'],'review_generated');self.assertIn('banco próprio',r['response']);self.assertEqual(self.data,before)
 def test_statistics_actual_repetitions_dates_and_scope(self):
  today=i.today().isoformat();self.data['attempts']=[{'question':'sql0','correct':False,'date':today},{'question':'sql0','correct':True,'guessed':True,'date':today},{'question':'infra0','correct':False,'date':today},{'question':'pt0','correct':True,'date':'2000-01-01'}];self.data['sessions']=[{'topic':'sql','minutes':25,'date':today},{'topic':'infra','minutes':10,'date':today}]
  r=self.handle('Mostre meu desempenho no Banco do Nordeste desenvolvimento nos últimos 30 dias');self.assertIn('2 tentativas em 1 questões distintas',r['response']);self.assertIn('50.0%',r['response']);self.assertIn('25 minutos',r['response']);a=r['actions'][0];self.assertEqual(a['type'],'report');self.assertNotIn('infra0',a['ids']);self.assertEqual(a['to'],today)
 def test_empty_stats_and_unknown_bank_are_honest(self):
  r=self.handle('Quais são minhas estatísticas hoje?');self.assertIn('sem tentativas',r['response']);self.assertIsNone(r['actions'][0]['ids']);r=i.selection(self.data,{'type':'exam','filters':{'institute':'Banco inexistente'}});self.assertEqual(r['actions'],[])
 def test_limits_and_schema(self):
  for p in [{'type':'exam','count':201},{'type':'generate','count':11},{'type':'exam','perArea':True},{'type':'exam','minutes':0},{'type':'stats','filters':{'sql':'DELETE'}},{'type':'stats','from':'2026-02-10','to':'2026-01-01'}]:
   with self.assertRaises(ValueError):i.validate(p)
 def test_oversized_distribution_and_mixed_penalty(self):
  data=copy.deepcopy(self.data);data['questions']=[{**data['questions'][0],'id':str(n),'subject':str(n)} for n in range(11)]
  with self.assertRaises(ValueError):i.selection(data,{'type':'exam','perArea':20})
  data['questions'][0]['answer']='A'
  with self.assertRaises(ValueError):i.selection(data,{'type':'exam','count':50,'scoreMode':'penalty'})
 def test_ai_proposal_ids_are_never_authoritative(self):
  proposal={'response':json.dumps({'actions':[{'type':'exam','count':3,'filters':{'institute':'BNB','role':'Desenvolvimento'},'ids':['fake']} ]})}
  with patch('ai_routes.handle',return_value=proposal):r=self.handle('prepare algo adequado para mim')
  self.assertEqual(len(r['actions'][0]['ids']),3);self.assertNotIn('fake',r['actions'][0]['ids'])
 def test_explanation_is_not_misrouted_to_selection(self):
  with patch('ai_routes.handle',return_value={'response':'Explicação'}) as model:r=self.handle('Quero que explique esta questão',question='sql0',baseAction='explain')
  self.assertEqual(model.call_args.args[3]['action'],'explain');self.assertEqual(r['response'],'Explicação')
 def test_official_seed_integration(self):
  root=Path(__file__).resolve().parents[1];data={**self.data,'questions':json.loads((root/'seeds/questoes.json').read_text()),'topics':json.loads((root/'seeds/conteudos.json').read_text())};p=i.parse('monte um simulado BNB desenvolvimento com 4 questões por área',data);r=i.selection(data,p);lookup={q['id']:q for q in data['questions']};self.assertGreater(len(r['actions'][0]['ids']),10)
  for qid in r['actions'][0]['ids']:self.assertEqual(lookup[qid]['institute'],'BNB');self.assertNotIn('Infraestrutura',lookup[qid]['exam'])

 def test_generation_based_on_performance_has_precedence_over_statistics(self):
  self.assertEqual(i.parse('Crie três questões inéditas com base no meu desempenho',self.data)['type'],'generate')
 def test_implicit_selected_plan_uses_actual_catalog(self):
  import sqlite3,contextlib,catalog_service as cat
  with tempfile.TemporaryDirectory() as folder:
   db=Path(folder)/'test.sqlite3'
   @contextlib.contextmanager
   def connect():
    c=sqlite3.connect(db);c.row_factory=sqlite3.Row
    try:yield c;c.commit()
    finally:c.close()
   with connect() as c:
    cat.setup(c);plan=cat.handle(c,{'action':'save-contest','name':'BNB teste','institute':'Banco do Nordeste do Brasil','role':'Analista de Sistemas · Desenvolvimento de Sistemas','year':2026},self.data,[])['plan']
   p=i.with_plan(i.parse('monte um simulado do meu concurso',self.data),{'plan':plan,'instruction':'monte um simulado do meu concurso'},connect);self.assertEqual(p['filters']['institute'],'BNB');self.assertEqual(p['filters']['role'],'Desenvolvimento')
