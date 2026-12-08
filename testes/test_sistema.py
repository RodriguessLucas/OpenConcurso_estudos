import unittest, tempfile, importlib.util, json, threading, urllib.request, urllib.error
from pathlib import Path
spec=importlib.util.spec_from_file_location('server',Path(__file__).resolve().parents[1]/'sistema/servidor.py'); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
class SystemTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory(); cls.original_root=mod.ROOT
  mod.ROOT=Path(cls.tmp.name);(mod.ROOT/'dados').mkdir();(mod.ROOT/'sistema').mkdir()
  for f in ['conteudos.json','questoes.json','biblioteca.json']:(mod.ROOT/'dados'/f).write_bytes((cls.original_root/'dados'/f).read_bytes())
  (mod.ROOT/'sistema'/'index.html').write_text('painel');mod.DB=mod.ROOT/'dados/test.sqlite3'
  cls.server=mod.HTTPServer(('127.0.0.1',0),mod.Handler);cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start();cls.url=f'http://127.0.0.1:{cls.server.server_port}'
 @classmethod
 def tearDownClass(cls): cls.server.shutdown();cls.server.server_close();cls.tmp.cleanup()
 def request(self,path,data=None,origin=None):
  req=urllib.request.Request(self.url+path,data=json.dumps(data).encode() if data else None,headers={'Content-Type':'application/json',**({'Origin':origin} if origin else {})})
  return urllib.request.urlopen(req)
 def test_workflow_persistence_conflicts_backup(self):
  state=json.load(self.request('/api/state')); self.assertEqual(len(state['data']['topics']),47);self.assertGreater(len(state['data']['questions']),40)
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
if __name__=='__main__':unittest.main()
