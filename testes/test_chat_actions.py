import sys,unittest,json,tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import chat_actions as a
class ChatActionsTests(unittest.TestCase):
 def setUp(self):
  self.data={'topics':[{'id':'sql','title':'SQL','group':'Banco de dados'}],'questions':[{'id':str(n),'topic':'sql','prompt':'SQL SELECT tabelas','answer':'Certo','official':True,'board':'Cebraspe','year':2022} for n in range(7)]+[{'id':'no','prompt':'Redes TCP','answer':'Certo','topic':'redes'}],'attempts':[{'question':'0','correct':False},{'question':'1','correct':True,'guessed':True}]}
 def test_local_selection_no_provider(self):
  with patch('ai_routes.ai_service.complete') as complete:
   r=a.handle(Path('/tmp'),None,lambda:{'data':self.data},{'instruction':'quero que selecione 5 questões sobre SQL'},8765)
  complete.assert_not_called();self.assertEqual(len(r['actions'][0]['ids']),5);self.assertNotIn('no',r['actions'][0]['ids']);self.assertEqual(r['actions'][0]['ids'],r['actions'][0]['filters']['ids']);self.assertEqual(r['actions'][1]['ids'],r['actions'][0]['ids'])
 def test_words_filters_partial_and_empty(self):
  spec=a.interpret('Separe cinco questões sobre SQL por favor');self.assertEqual(spec['count'],5)
  self.data['questions'][0]['annulled']=True;r=a.select(self.data,{'query':'SQL','count':10});self.assertEqual(len(r['actions'][0]['ids']),6);self.assertIn('6 de 10',r['response'])
  self.assertEqual(a.select(self.data,{'query':'inexistente','count':5})['actions'],[])
  self.assertEqual(a.select(self.data,{'query':'SQL','count':5,'filters':{'status':'wrong'}})['actions'][0]['ids'],['1'])
 def test_validation_and_short_tokens(self):
  for count in [0,51,True,'5']:
   with self.assertRaises(ValueError):a.select(self.data,{'count':count})
  with self.assertRaises(ValueError):a.select(self.data,{'filters':{'unsafe':'value'}})
  self.assertEqual(a.select(self.data,{'query':'zz','count':5})['actions'],[])
 def test_generation_is_not_silently_treated_as_existing_questions(self):
  self.assertIsNone(a.interpret('Crie 5 questões inéditas sobre SQL'))
 def test_navigation_whitelist_and_model_ids_ignored(self):
  r=a.handle(Path('/tmp'),None,lambda:{'data':self.data},{'instruction':'abrir revisões'},8765);self.assertEqual(r['actions'][0]['destination'],'reviews')
  result={'response':json.dumps({'actions':[{'type':'select_questions','count':2,'query':'SQL','ids':['inventado']}]})}
  with patch('ai_routes.handle',return_value=result):r=a.handle(Path('/tmp'),None,lambda:{'data':self.data},{'instruction':'prepare meu estudo'},8765)
  self.assertEqual(r['actions'][0]['ids'],['0','1'])
  with patch('ai_routes.handle',return_value={'response':json.dumps({'message':'Não executado','actions':[{'type':'navigate','destination':'https://externo'}]})}):r=a.handle(Path('/tmp'),None,lambda:{'data':self.data},{'instruction':'outro pedido'},8765)
  self.assertEqual(r['actions'],[])
if __name__=='__main__':unittest.main()
