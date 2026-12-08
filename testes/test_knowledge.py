import unittest,tempfile,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import knowledge
class KnowledgeTest(unittest.TestCase):
 def test_search_finds_middle_of_document_and_has_references(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'dados').mkdir();(root/'seeds').mkdir();(root/'materiais').mkdir();(root/'materiais/base.txt').write_text('introdução irrelevante '*300+'Isolamento transacional e serializable evitam anomalias de concorrência.'+' fim '*300)
   (root/'seeds/biblioteca.json').write_text(json.dumps([dict(status='baixado',path='materiais/base.txt',title='Banco de dados',url='https://example.com')]))
   rows=knowledge.search(root,'isolamento serializable');self.assertTrue(rows);self.assertIn('serializable',rows[0]['text']);self.assertEqual(rows[0]['reference'],'R1');self.assertLessEqual(len(rows),5)
 def test_weaknesses_ignore_correct_answers_without_guesses(self):
  data=dict(questions=[dict(id='q',topic='t')],topics=[dict(id='t',title='SQL')],attempts=[dict(question='q',correct=True),dict(question='q',correct=False),dict(question='q',correct=True,guessed=True)])
  self.assertEqual(knowledge.weaknesses(data)[0]['mistakes'],2)
 def test_no_matches_does_not_invent_sources(self):
  with tempfile.TemporaryDirectory() as tmp:self.assertEqual(knowledge.search(Path(tmp),'unknown'),[])
if __name__=='__main__':unittest.main()
