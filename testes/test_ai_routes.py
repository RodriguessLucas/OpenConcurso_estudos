import unittest,sys,tempfile,json,sqlite3
from pathlib import Path
from contextlib import contextmanager
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import ai_routes
class AIRoutesTest(unittest.TestCase):
 def test_prompt_preview_uses_reference_without_calling_provider(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'dados').mkdir();(root/'seeds').mkdir();(root/'materiais').mkdir();(root/'materiais/base.txt').write_text('Referência local: isolamento transacional.');(root/'seeds/biblioteca.json').write_text(json.dumps([dict(path='materiais/base.txt',status='baixado',title='Referência SQL')]))
   @contextmanager
   def connect():
    with sqlite3.connect(root/'dados/test.db') as c:yield c
   def read():return {'data':{'questions':[],'topics':[dict(id='t',title='Transações')]}}
   with patch('ai_routes.ai_service.complete') as complete:
    result=ai_routes.handle(root,connect,read,dict(action='generate',topic='t',count=2,material='materiais/base.txt',preview=True));complete.assert_not_called();self.assertIn('isolamento transacional',result['prompt']);self.assertIn('2 questões',result['prompt'])
 def test_invalid_generation_saved_without_modifying_bank(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'dados').mkdir()
   @contextmanager
   def connect():
    with sqlite3.connect(root/'dados/test.db') as c:yield c
   data={'questions':[],'topics':[]}
   with patch('ai_routes.ai_service.complete',return_value='Resposta sem JSON'),patch('ai_routes.ai_service.public_config',return_value=dict(provider='mock',model='mock')):
    result=ai_routes.handle(root,connect,lambda:{'data':data},dict(action='generate',count=1));self.assertIn('validationError',result);self.assertEqual(data['questions'],[]);self.assertEqual(len(ai_routes.history(connect)),1)
 def test_visual_question_preview_includes_context_and_honest_limit(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'dados').mkdir()
   q=dict(id='visual',prompt='Qual diagrama?',context='Conjuntos oficiais',options={x:'Imagem '+x for x in 'ABCDE'},answer='C',source='Prova oficial',optionImages={'A':[{'src':'/materiais/questoes/x/A.jpg'}]})
   data=dict(questions=[q],topics=[])
   with patch('ai_routes.ai_service.complete') as complete:
    result=ai_routes.handle(root,lambda:None,lambda:{'data':data},dict(action='explain',question='visual',preview=True));complete.assert_not_called();self.assertIn('Conjuntos oficiais',result['prompt']);self.assertIn('não as imagens',result['prompt']);self.assertIn('Não afirme ter visto diagramas',result['prompt'])
if __name__=='__main__':unittest.main()
