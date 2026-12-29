import sys, unittest
from pathlib import Path
from unittest.mock import Mock, patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import mobile_link as link, mobile_proxy as proxy

class MobileTest(unittest.TestCase):
 def test_remote_permissions(self):
  for path in ['/api/backup/full','/api/backup','/auth/result','/api/mobile-link','/materiais/%2e%2e/private.pdf']:
   self.assertFalse(proxy.allowed('GET',path,None))
  for path,action in [('/api/mobile-link','reveal'),('/api/ai','connection-add'),('/api/ai','oauth-start'),('/api/backup/restore','restore'),('/api/catalog','import-grade')]:
   self.assertFalse(proxy.allowed('POST',path,dict(action=action)))
  self.assertTrue(proxy.allowed('POST','/api/ai',dict(action='assistant')))
  self.assertTrue(proxy.allowed('POST','/api/catalog',dict(action='chat-get')))
  self.assertTrue(proxy.allowed('GET','/materiais/a%20b.pdf',None))
 def test_local_only(self):
  for ip,h,o in [('10.0.0.1','localhost:8765','http://localhost:8765'),('127.0.0.1','localhost:8765','https://example.com'),('127.0.0.1','example.com','http://example.com')]:
   req=Mock(client_address=(ip,123),headers={'Origin':o,'Host':h,'X-Local-Settings':'1'})
   with patch.object(link,'control') as c:
    link.handle(req)
    c.assert_not_called()
    self.assertEqual(req.response.call_args.args[1],403)
 def test_status_does_not_read_password(self):
  state=dict(Running=True,StartedAt='2026-12-01T00:00:00Z')
  with patch.object(link,'inspect_pair',return_value=(state,state)),patch.object(link,'docker',return_value='https://test.trycloudflare.com') as d:
   self.assertNotIn('password',link.control('status'))
   self.assertEqual(d.call_count,1)
   self.assertEqual(d.call_args.args[0],'logs')
 def test_stop_both(self):
  with patch.object(link,'docker') as d:
   self.assertFalse(link.control('stop')['active'])
   d.assert_called_once_with('stop','-t','2','bnb-auth','bnb-link')
