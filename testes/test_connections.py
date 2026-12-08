import unittest,tempfile,sys,json
from pathlib import Path
from unittest.mock import patch,MagicMock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import connections,ai_service as ai
class ConnectionsTest(unittest.TestCase):
 def test_detect_does_not_guess_ambiguous_keys(self):
  self.assertEqual(connections.identify('sk-ant-test'),'anthropic')
  with self.assertRaises(ValueError):connections.identify('sk-ambiguous')
 def test_multiple_toggle_select_and_no_secret_exposure(self):
  with tempfile.TemporaryDirectory() as d,patch('connections.discover',return_value=['chat-model']):
   root=Path(d)
   a=connections.handle(root,dict(action='connection-save',key='sk-ant-private'))
   first=a['selected'];b=connections.handle(root,dict(action='connection-save',key='AIzaPrivate'))
   self.assertEqual(len(b['connections']),2);self.assertNotIn('Private',json.dumps(b));self.assertNotIn('private',json.dumps(b))
   second=b['selected'];connections.handle(root,dict(action='connection-toggle',id=second,enabled=False))
   self.assertEqual(ai.read_config(root)['id'],first)
   with self.assertRaises(ValueError):connections.handle(root,dict(action='connection-select',id=second))
   connections.handle(root,dict(action='connection-toggle',id=first,enabled=False))
   self.assertEqual(ai.read_config(root)['model'],'')
 def test_failed_connection_not_saved(self):
  with tempfile.TemporaryDirectory() as d,patch('connections.discover',side_effect=ValueError('HTTP 401')):
   root=Path(d)
   with self.assertRaises(ValueError):connections.handle(root,dict(action='connection-save',key='AIzaPrivate'))
   self.assertFalse(ai.config_path(root).exists())
 def test_legacy_migrates_without_losing_key(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'dados').mkdir();ai.config_path(root).write_text(json.dumps(dict(provider='compatible',endpoint=ai.PRESETS['compatible'],key='old-secret',model='old-model',localKnowledge=True)))
   self.assertEqual(ai.read_config(root)['key'],'old-secret');self.assertTrue(ai.public_config(root)['localKnowledge']);self.assertEqual(len(ai.public_config(root)['connections']),1)
 def test_models_request_keeps_key_out_of_url(self):
  response=MagicMock();response.__enter__.return_value.read.return_value=b'{"data":[{"id":"chat-model"}]}'
  opener=MagicMock();opener.open.return_value=response
  row=connections.candidate(dict(kind='openai',key='private'))
  with patch('connections.urllib.request.build_opener',return_value=opener):self.assertEqual(connections.discover(row),['chat-model'])
  req=opener.open.call_args.args[0];self.assertNotIn('private',req.full_url);self.assertEqual(req.get_header('Authorization'),'Bearer private')
 def test_router_models_and_combos_require_explicit_selection(self):
  payload={'data':[{'id':'treino-ti','owned_by':'combo'},{'id':'embedding-conceitos','owned_by':'combo'},{'id':'nv/model-name','owned_by':'nvidia'},{'id':'web-search','owned_by':'combo','kind':'webSearch'},{'id':'embedding-model','owned_by':'openai'}]}
  response=MagicMock();response.__enter__.return_value.read.return_value=json.dumps(payload).encode();opener=MagicMock();opener.open.return_value=response
  with tempfile.TemporaryDirectory() as d,patch('connections.urllib.request.build_opener',return_value=opener):
   root=Path(d);body=dict(kind='9router',endpoint='http://127.0.0.1:20128',key='private-router')
   result=connections.handle(root,dict(action='connection-discover',**body));self.assertEqual(result['modelTypes']['treino-ti'],'combo');self.assertEqual(result['endpoint'],'http://127.0.0.1:20128/v1');self.assertIn('embedding-conceitos',result['models']);self.assertNotIn('embedding-model',result['models']);self.assertNotIn('web-search',result['models']);self.assertNotIn('private-router',json.dumps(result));self.assertFalse(ai.config_path(root).exists())
   with self.assertRaises(ValueError):connections.handle(root,dict(action='connection-save',**body))
   with self.assertRaises(ValueError):connections.handle(root,dict(action='connection-save',model='inexistent',**body))
   config=connections.handle(root,dict(action='connection-save',model='treino-ti',**body));self.assertEqual(config['model'],'treino-ti');self.assertEqual(config['modelTypes']['treino-ti'],'combo')
 def test_refresh_does_not_silently_replace_selected_combo(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   with patch('connections.discover',return_value=['meu-combo']):c=connections.handle(root,dict(action='connection-save',kind='9router',key='private-router',model='meu-combo'))
   with patch('connections.discover',return_value=['outro-combo']):c=connections.handle(root,dict(action='connection-test',id=c['selected']))
   self.assertEqual(c['model'],'meu-combo');self.assertTrue(c['modelUnavailable'])
   with self.assertRaises(ValueError):ai.complete(root,'não enviar')
   c=connections.handle(root,dict(action='connection-model',id=c['selected'],model='outro-combo'));self.assertFalse(c['modelUnavailable'])
 def test_router_dashboard_is_not_api_endpoint(self):
  with self.assertRaises(ValueError):connections.candidate(dict(kind='9router',endpoint='http://127.0.0.1:20128/dashboard',key='private'))
  c=connections.candidate(dict(kind='9router',endpoint='http://127.0.0.1:20128/v1/chat/completions',key='private'));self.assertEqual(c['endpoint'],'http://127.0.0.1:20128/v1')
 def test_router_completion_keeps_exact_combo_name(self):
  with tempfile.TemporaryDirectory() as d,patch('connections.discover',return_value=['concurso-ti']):
   root=Path(d);connections.handle(root,dict(action='connection-save',kind='9router',endpoint='http://127.0.0.1:20128/v1',key='private-router',model='concurso-ti'))
   response=MagicMock();response.__enter__.return_value.read.return_value=b'{"choices":[{"message":{"content":"OK"}}]}';opener=MagicMock();opener.open.return_value=response
   with patch('ai_service.urllib.request.build_opener',return_value=opener):self.assertEqual(ai.complete(root,'teste'),'OK')
   request=opener.open.call_args.args[0];self.assertEqual(json.loads(request.data)['model'],'concurso-ti');self.assertEqual(request.full_url,'http://127.0.0.1:20128/v1/chat/completions')
if __name__=='__main__':unittest.main()
