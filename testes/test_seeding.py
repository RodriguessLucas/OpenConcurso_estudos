import unittest,json,tempfile,sys
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'sistema'))
import seeding,servidor
class SeedTest(unittest.TestCase):
 def test_public_seeds_have_no_user_data(self):
  qs=seeding.official_questions(ROOT);self.assertEqual(len(qs),555)
  self.assertTrue(all(q['official'] is True for q in qs));self.assertTrue(all(set(q)<=seeding.QUESTION_FIELDS for q in qs))
  self.assertTrue(all(t['status']=='pendente' and not t['notes'] for t in seeding.topics(ROOT)))
 def test_rejects_own_questions_and_private_fields(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'seeds').mkdir();file=root/'seeds/questoes.json'
   for rows in [[{'id':'own','official':False}],[{'id':'official','official':True,'personalNotes':'private'}]]:
    file.write_text(json.dumps(rows))
    with self.assertRaises(ValueError):seeding.official_questions(root)
 def test_fresh_database_and_existing_personal_state_are_preserved(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'seeds').mkdir()
   for name in ['questoes.json','conteudos.json','biblioteca.json']:(root/'seeds'/name).write_bytes((ROOT/'seeds'/name).read_bytes())
   with patch.object(servidor,'ROOT',root),patch.object(servidor,'DB',root/'dados/estudos.sqlite3'):
    initial=servidor.read();data=initial['data'];self.assertEqual(len(data['questions']),555);self.assertEqual(data['attempts'],[]);self.assertEqual(data['sessions'],[])
    data['questions'][0]['favorite']=True;data['questions'][0]['personalNotes']='private';data['questions'].append(dict(id='own-private',official=False,prompt='Questão própria'))
    data['attempts'].append(dict(id='attempt-private',question=data['questions'][0]['id'],correct=False,date='2026-12-08'));data['topics'][0]['notes']='Notas particulares';data['topics'][0]['status']='estudando'
    with servidor.connect() as db:db.execute('UPDATE estado SET json=? WHERE id=1',(json.dumps(data),))
    again=servidor.read()['data'];self.assertEqual(len(again['questions']),556);self.assertTrue(again['questions'][0]['favorite']);self.assertEqual(again['questions'][0]['personalNotes'],'private');self.assertEqual(again['topics'][0]['notes'],'Notas particulares');self.assertEqual(again['topics'][0]['status'],'estudando');self.assertEqual(len(again['attempts']),1)
    
    for name in ['questoes.json','conteudos.json','biblioteca.json']:self.assertEqual((root/'seeds'/name).read_bytes(),(ROOT/'seeds'/name).read_bytes())
if __name__=='__main__':unittest.main()
