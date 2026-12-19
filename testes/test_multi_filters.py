import copy,sys,unittest,json
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import assistant_intents as i,chat_actions
class MultiFilterTests(unittest.TestCase):
 def setUp(self):
  self.data={'questions':[],'topics':[],'attempts':[],'sessions':[],'reviews':[],'exams':[]}
  for qid,official,inst,exam,subj,v in [('dev',True,'BNB','Desenvolvimento','Bancos de Dados',7),('port',True,'BNB','Conhecimentos gerais - cargos 1 e 2','Língua Portuguesa',1),('math',True,'BNB','Conhecimentos gerais - cargos 1 e 2','Raciocínio Lógico e Quantitativo',2),('infra',True,'BNB','Infraestrutura','Redes',12),('ownDev',False,'Banco próprio','BNB TI · hipótese','Bancos de Dados',7),('ownPort',False,'Banco próprio','BNB TI · hipótese','Língua Portuguesa',1),('ownMath',False,'Banco próprio','BNB TI · hipótese','Raciocínio Lógico e Quantitativo',2),('ownInfra',False,'Banco próprio','BNB TI · hipótese','Redes',12),('other',False,'Banco próprio','Outro concurso','Bancos de Dados',7)]:
   self.data['questions'].append(dict(id=qid,official=official,institute=inst,exam=exam,subject=subj,topic='t',prompt=subj+' questão '+qid,source=exam,board='Cebraspe' if official else 'Treino Cesgranrio (inédita)',year=2022 if official else '',answer='Certo' if official else 'A',aiGenerated=not official,trainingPack='bnb-cesgranrio-2027-v1' if not official and qid!='other' else '',references={'bookVolume':v}))
 def run_selection(self,text):return i.selection(self.data,i.parse(text,self.data))
 def test_bnb_mixed_origins_and_role_include_basics_exclude_other_profiles(self):
  before=copy.deepcopy(self.data);r=self.run_selection('Monte um simulado BNB desenvolvimento com 20 questões oficiais e próprias');a=r['actions'][0];self.assertEqual(set(a['ids']),{'dev','port','math','ownDev','ownPort','ownMath'});self.assertEqual(a['criteria']['origin'],['official','own']);self.assertEqual(self.data,before);self.assertEqual(a['setup']['scoreMode'],'simple')
 def test_math_and_portuguese_aliases_for_all_three_origins(self):
  r=self.run_selection('Monte simulado BNB de Português e matemática com oficiais e próprias');self.assertEqual(set(r['actions'][0]['ids']),{'port','math','ownPort','ownMath'})
  r=self.run_selection('Monte simulado BNB só com questões próprias de conhecimentos gerais');self.assertEqual(set(r['actions'][0]['ids']),{'ownPort','ownMath'})
 def test_union_within_field_intersection_between_fields(self):
  p={'type':'select','count':50,'filters':{'origin':['official','own'],'subject':['Língua Portuguesa','Raciocínio Lógico e Quantitativo'],'institute':['BNB'],'board':['Cebraspe','Cesgranrio']}}
  self.assertEqual(set(i.selection(self.data,p)['actions'][0]['ids']),{'port','math','ownPort','ownMath'})
  p['filters']['year']=['2022'];self.assertEqual(set(i.selection(self.data,p)['actions'][0]['ids']),{'port','math'})
 def test_parser_keeps_multiple_boards_and_query_alternatives(self):
  p=i.parse('Monte simulado BNB Cebraspe e Cesgranrio com oficiais e próprias',self.data);self.assertEqual(p['filters']['board'],['Cebraspe','Cesgranrio'])
  self.data['questions'][0]['prompt']='consulta SQL';self.data['questions'][4]['prompt']='script Python';p=i.parse('Selecione 10 questões BNB sobre SQL ou Python oficiais e próprias',self.data);self.assertEqual(set(i.selection(self.data,p)['actions'][0]['ids']),{'dev','ownDev'})
 def test_mixed_selection_includes_both_sources_when_possible(self):
  for _ in range(12):
   r=self.run_selection('Monte simulado BNB com 2 questões oficiais e próprias');ids=r['actions'][0]['ids'];chosen=[q for q in self.data['questions'] if q['id'] in ids];self.assertEqual({q['official'] for q in chosen},{True,False})
 def test_unavailable_origin_is_reported_without_inventing(self):
  self.data['questions']=[q for q in self.data['questions'] if q['official']];r=self.run_selection('Monte simulado BNB com 5 questões oficiais e próprias');self.assertIn('Não há questões próprias',r['response'])
 def test_no_origin_default_change_and_penalty_remains_ce_only(self):
  r=self.run_selection('Monte simulado BNB');self.assertTrue(all(q['official'] for q in self.data['questions'] if q['id'] in r['actions'][0]['ids']))
  with self.assertRaises(ValueError):self.run_selection('Monte simulado BNB com oficiais e próprias e penalidade')
 def test_invalid_lists_and_empty_lists(self):
  for f in [{'origin':['invented']},{'board':[{'x':1}]},{'year':list(map(str,range(31)))},{'origin':['official',None]}]:
   with self.assertRaises(ValueError):i.validate({'type':'exam','filters':f})
  p=i.validate({'type':'exam','filters':{'origin':[],'board':[]}});self.assertEqual(len(i.eligible(self.data,p)),9)
 def test_legacy_narrow_selection_and_statistics_accept_lists(self):
  r=chat_actions.select(self.data,{'filters':{'institute':['BNB'],'origin':['official','own'],'subject':['Língua Portuguesa']}});self.assertEqual(r['actions'][0]['ids'],['port','ownPort'])
  r=i.statistics(self.data,{'type':'stats','filters':{'institute':['BNB'],'origin':['official','own']}});self.assertIn('BNB',r['actions'][0]['scope'])
 def test_local_chat_does_not_need_provider_for_mixed_exam(self):
  with patch('ai_routes.ai_service.complete') as complete:r=chat_actions.handle(Path('/tmp'),None,lambda:{'data':self.data},{'instruction':'Monte simulado BNB desenvolvimento com oficiais e próprias'},8765)
  complete.assert_not_called();self.assertIn('ownMath',r['actions'][0]['ids'])
