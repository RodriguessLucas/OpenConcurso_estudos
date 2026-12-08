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
if __name__=='__main__':unittest.main()
