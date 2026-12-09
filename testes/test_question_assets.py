import unittest,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT/'sistema'))
import limpar_paginacao,exams
class QuestionAssetsTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.qs=json.loads((ROOT/'seeds/questoes.json').read_text());cls.lookup={q['id']:q for q in cls.qs}
 def test_bnb_full_objective_booklets_and_shared_context(self):
  for key,numbers in [('bnb2022-gerais',range(1,51)),('bnb2022-dev',range(51,121)),('bnb2022-infra',range(51,121))]:
   rows=[q for q in self.qs if q['id'].startswith(key+'-')];self.assertEqual(sorted(q['official_number'] for q in rows),list(numbers));self.assertTrue(all(q['official'] and q['answerPdf'] for q in rows))
  rows=[q for q in self.qs if q['id'].startswith('bnb2022-gerais-')];self.assertEqual(sum(q['subject']=='Língua Portuguesa' for q in rows),30);self.assertTrue(all(q['context'] and 'Espaço livre' not in q['prompt'] for q in rows));self.assertNotIn('Certo banco dispõe',self.lookup['bnb2022-gerais-34']['prompt']);self.assertIn('12 analistas',self.lookup['bnb2022-gerais-35']['context'])
 def test_all_image_alternatives_exist_and_refer_to_official_page(self):
  for qid in ['cnu2024-bloco2-39','bb2023-ti-67']:
   q=self.lookup[qid];self.assertEqual(set(q['optionImages']),set('ABCDE'));self.assertIn('conferido visualmente',q['visualReview']['status'])
   for assets in q['optionImages'].values():
    self.assertTrue(assets)
    for asset in assets:self.assertTrue((ROOT/asset['src'].lstrip('/')).is_file());self.assertIn(asset['page'],q['pdfPages']);self.assertGreater(asset['box'][3],asset['box'][1])
  # Os rótulos do BB estão no meio das figuras: a árvore C não atravessa a página.
  self.assertEqual([x['page'] for x in self.lookup['bb2023-ti-67']['optionImages']['C']],[22])
 def test_no_blank_alternatives_or_known_page_furniture(self):
  for q in self.qs:
   if q['type']=='multiple':self.assertEqual(set(q['options']),set('ABCDE'));self.assertTrue(all(q['options'].values()))
   for text in [q['prompt'],*q['options'].values()]:self.assertNotRegex(text,r'CONCURSO PÚBLICO\nNACIONAL UNIFICADO|\f\d+\nBANCO DO BRASIL|BLOCO 2 - TARDE|Espaço livre')
 def test_cleaning_preserves_numeric_answers_and_code(self):
  self.assertEqual(limpar_paginacao.clean('75\f16\nCONCURSO PÚBLICO\nNACIONAL UNIFICADO\nDADOS E INFORMAÇÃO\nBLOCO 2 - TARDE\nEIXO 5'),'75');self.assertEqual(limpar_paginacao.clean('20'),'20');self.assertEqual(limpar_paginacao.clean('return 80;'),'return 80;')
 def test_simulation_keeps_image_snapshot_and_official_answer(self):
  q=json.loads(json.dumps(self.lookup['cnu2024-bloco2-39']));state=dict(questions=[q],exams=[],attempts=[],reviews=[]);eid=exams.action(state,dict(action='start',ids=[q['id']],minutes=5),now=1000);q['optionImages']['A']=[];exam=state['exams'][0];self.assertTrue(exam['questions'][0]['optionImages']['A']);exams.action(state,dict(action='answer',id=eid,question=q['id'],choice='C'),now=2000);exams.action(state,dict(action='finish',id=eid),now=3000);self.assertEqual(exam['result']['correct'],1)
