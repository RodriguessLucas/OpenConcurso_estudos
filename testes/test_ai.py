import unittest,tempfile,sys,json,os
from pathlib import Path
from unittest.mock import patch,MagicMock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import ai_service
class AITest(unittest.TestCase):
 def setup_config(self,tmp,provider='compatible'):
  root=Path(tmp);(root/'dados').mkdir();ai_service.save_config(root,dict(provider=provider,model='test-model',key='secret-test',endpoint=ai_service.PRESETS[provider]));return root
 def test_secret_not_returned_and_config_private(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=self.setup_config(tmp);c=ai_service.public_config(root);self.assertNotIn('key',c);self.assertTrue(c['hasKey']);self.assertEqual(ai_service.config_path(root).stat().st_mode&0o777,0o600)
   ai_service.save_config(root,dict(provider='compatible',model='test-model',key=''));self.assertEqual(ai_service.read_config(root)['key'],'secret-test')
   ai_service.save_config(root,dict(provider='compatible',model='test-model',clearKey=True));self.assertFalse(ai_service.public_config(root)['hasKey'])
 def test_provider_change_does_not_reuse_secret(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=self.setup_config(tmp);ai_service.save_config(root,dict(provider='gemini',model='gemini-test'));self.assertFalse(ai_service.public_config(root)['hasKey'])
 def test_adapter_formats(self):
  examples={'compatible':{'choices':[{'message':{'content':'ok'}}]},'anthropic':{'content':[{'text':'ok'}]},'gemini':{'candidates':[{'content':{'parts':[{'text':'ok'}]}}]}}
  for provider,payload in examples.items():
   with self.subTest(provider=provider),tempfile.TemporaryDirectory() as tmp:
    root=self.setup_config(tmp,provider);response=MagicMock();response.__enter__.return_value.read.return_value=json.dumps(payload).encode();opener=MagicMock();opener.open.return_value=response
    with patch('ai_service.urllib.request.build_opener',return_value=opener):self.assertEqual(ai_service.complete(root,'prompt'),'ok')
    req=opener.open.call_args.args[0];self.assertEqual(json.loads(req.data).get('model','test-model'),'test-model');self.assertNotIn('secret-test',req.full_url)
 def test_generated_validation(self):
  q=dict(prompt='Qual é uma propriedade de uma transação?',options={x:'Alternativa '+x for x in 'ABCDE'},answer='A',explanation='Comentário',difficulty='Média',rationale={x:'Justificativa '+x for x in 'ABCDE'})
  self.assertEqual(len(ai_service.generated_questions(json.dumps({'questions':[q]}),1)),1)
  with self.assertRaises(ValueError):ai_service.generated_questions(json.dumps([q]),2)
  q['answer']='X'
  with self.assertRaises(ValueError):ai_service.generated_questions(json.dumps([q]),1)
 def test_quality_rejects_duplicate_options_and_missing_difficulty(self):
  q=dict(prompt='Qual propriedade caracteriza uma transação?',options={x:'Mesmo texto' for x in 'ABCDE'},answer='A',explanation='Solução',difficulty='Fácil',rationale={x:'Justificativa' for x in 'ABCDE'})
  with self.assertRaises(ValueError):ai_service.generated_questions(json.dumps([q]),1)
  q['options']={x:'Texto '+x for x in 'ABCDE'};q.pop('difficulty')
  with self.assertRaises(ValueError):ai_service.generated_questions(json.dumps([q]),1)
 def test_redirect_rejected(self):
  with self.assertRaises(ValueError):ai_service.NoRedirect().redirect_request(None,None,None,None,None,None)
if __name__=='__main__':unittest.main()
