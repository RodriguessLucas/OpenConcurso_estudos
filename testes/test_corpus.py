import json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class CorpusTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.q=json.loads((ROOT/'dados/questoes.json').read_text());cls.byid={q['id']:q for q in cls.q}
 def test_unique_ids_and_official_provenance(self):
  self.assertEqual(len(self.q),len(self.byid))
  for q in self.q:
   self.assertTrue(q['official']);self.assertTrue((ROOT/q['pdf'].lstrip('/')).is_file(),q['id']);self.assertTrue((ROOT/q['answerPdf'].lstrip('/')).is_file(),q['id']);self.assertTrue(q['images'],q['id'])
   for img in q['images']:self.assertTrue((ROOT/img.lstrip('/')).is_file(),q['id'])
   if q['type']=='multiple':self.assertEqual(set(q['options']),set('ABCDE'),q['id'])
 def test_final_answer_changes_and_annulments(self):
  self.assertEqual(self.byid['bnb2022-dev-51']['answer'],'Errado');self.assertTrue(self.byid['bnb2022-dev-87']['annulled']);self.assertTrue(self.byid['bndes2024-dev-36']['annulled']);self.assertEqual(self.byid['bndes2024-dev-37']['answer'],'C')
 def test_out_of_order_pdf_does_not_mix_neighbour_questions(self):
  self.assertIn('fatores ambientais',self.byid['cnu2024-bloco2-9']['prompt'].lower());self.assertNotIn('fatores ambientais',self.byid['cnu2024-bloco2-5']['prompt'].lower());self.assertIn('nosql',self.byid['cnu2024-bloco2-36']['prompt'].lower());self.assertEqual({q['official_number'] for q in self.q if q['institute']=='CNU'},set(range(1,51)))
if __name__=='__main__':unittest.main()
