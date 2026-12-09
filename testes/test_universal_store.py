import copy,json,sqlite3,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import universal_store as store

class UniversalStoreTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.path=Path(self.temp.name)/'db.sqlite3';self.c=store.connect(self.path);store.initialize(self.c)
  self.data={'topics':[{'id':'t','title':'SQL','notes':'minhas notas','status':'estudando'}],'questions':[{'id':'q','topic':'t','official':False,'prompt':'Privada','options':{'A':'Imagem'},'optionImages':{'A':'/arquivo.jpg'}}],'attempts':[{'id':'a','question':'q','correct':True,'date':'2026-12-09'}],'sessions':[{'id':'s','topic':'desconhecido','minutes':12}],'reviews':[],'exams':[]}
 def tearDown(self):self.c.close();self.temp.cleanup()
 def test_preserve_and_repeat(self):
  self.assertTrue(store.import_legacy(self.c,self.data));self.assertFalse(store.import_legacy(self.c,self.data));store.initialize(self.c)
  self.assertEqual(json.loads(self.c.execute('SELECT payload FROM questions').fetchone()[0]),self.data['questions'][0])
  self.assertEqual(json.loads(self.c.execute('SELECT payload FROM contents').fetchone()[0]),self.data['topics'][0])
  self.assertEqual(self.c.execute("SELECT content_id FROM activity WHERE kind='session'").fetchone(),(None,))
  self.assertEqual(self.c.execute('SELECT count(*) FROM activity').fetchone()[0],2)
  changed=copy.deepcopy(self.data);changed['topics'][0]['notes']='nova'
  with self.assertRaises(ValueError):store.import_legacy(self.c,changed)
 def test_duplicates_rollback(self):
  bad=copy.deepcopy(self.data);bad['topics']*=2
  with self.assertRaises(ValueError):store.import_legacy(self.c,bad)
  self.assertEqual(self.c.execute('SELECT count(*) FROM contents').fetchone()[0],0)
 def test_database_failure_rollback(self):
  self.c.execute("INSERT INTO contents(id,title,kind) VALUES('t','existente','topic')");self.c.commit()
  with self.assertRaises(sqlite3.IntegrityError):store.import_legacy(self.c,self.data)
  self.assertEqual(self.c.execute('SELECT count(*) FROM study_plans').fetchone()[0],0)
 def test_constraints_and_cycle(self):
  with self.c:
   self.c.execute("INSERT INTO contents(id,title,kind) VALUES('a','A','topic')")
   self.c.execute("INSERT INTO contents(id,parent_id,title,kind) VALUES('b','a','B','subtopic')")
  with self.assertRaises(sqlite3.IntegrityError),self.c:self.c.execute("UPDATE contents SET parent_id='b' WHERE id='a'")
  with self.assertRaises(sqlite3.IntegrityError),self.c:self.c.execute("INSERT INTO editions(id,contest_id) VALUES('e','missing')")
 def test_snapshot_recoverable_and_no_overwrite(self):
  store.import_legacy(self.c,self.data);out=Path(self.temp.name)/'backup.sqlite3';store.snapshot(self.c,out)
  with sqlite3.connect(out) as backup:self.assertEqual(backup.execute('SELECT count(*) FROM questions').fetchone()[0],1)
  self.assertEqual(out.stat().st_mode&0o777,0o600)
  with self.assertRaises(FileExistsError):store.snapshot(self.c,out)

if __name__=='__main__':unittest.main()
