import base64,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'sistema'))
import acervo,content_locator as locator,pdf_markdown as md,study_guides as guides
class LocatorTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);(self.root/'seeds').mkdir();(self.root/'seeds/biblioteca.json').write_text('[]')
 def tearDown(self):
  with md.LOCK:pending=[f for (root,_),f in md.FUTURES.items() if root==str(self.root.resolve())]
  for f in pending:f.result(timeout=65)
  self.tmp.cleanup()
 def text(self,title,text):return acervo.upload(self.root,dict(title=title,text=text))['material']
 def test_text_search_filters_does_not_invent_pdf_page_and_invalidates_cache(self):
  a=self.text('Manual SQL','Normalização de dados e chave primária.');self.text('Prova oficial SQL','Normalização questões.')
  result=locator.search(self.root,dict(query='normalização'));self.assertEqual(result['total'],1);hit=result['results'][0];self.assertEqual(hit['path'],a['path']);self.assertIsNone(hit['page']);self.assertNotIn('#page',hit['href']);self.assertEqual(locator.search(self.root,dict(query='normalização',kind='exam'))['total'],1)
  acervo.resolve(self.root,a['path']).write_text('Outro assunto aqui.');self.assertEqual(locator.search(self.root,dict(query='normalização'))['total'],0)
  for b in [dict(query='SQL',offset=-1),dict(query='SQL',kind='private'),dict(query='de os e')]:
   with self.assertRaises(ValueError):locator.search(self.root,b)
 def test_toc_is_labeled_and_ranked_below_explanation(self):
  self.text('Índice SQL','Sumário\nNormalização ..................... 55');self.text('Aula SQL','1.2 Normalização\nNormalização organiza as tabelas. Normalização evita anomalias.')
  result=locator.search(self.root,dict(query='normalização'));self.assertEqual(result['results'][0]['title'],'Aula SQL');self.assertFalse(result['results'][0]['toc']);self.assertTrue(result['results'][1]['toc'])
 def test_pdf_search_and_read_return_the_actual_page_and_reject_out_of_range(self):
  pdf=next((ROOT/'materiais/provas').glob('bnb-2022-prova-objetiva-conhecimentos-gerais-*.pdf'));m=acervo.upload(self.root,dict(title='BNB prova',filename='a.pdf',base64=base64.b64encode(pdf.read_bytes()).decode()))['material'];md.wait(self.root,m)
  r=locator.search(self.root,dict(query='Gandhi',kind='exam',format='pdf'));hit=r['results'][0];self.assertEqual(hit['page'],1);self.assertTrue(hit['href'].endswith('#page=1'));page=locator.read(self.root,dict(path=m['path'],page=1));self.assertIn('Gandhi',page['markdown']);self.assertNotIn('## Página 2',page['markdown'])
  for n in [0,4,True,'1']:
   with self.assertRaises(ValueError):locator.read(self.root,dict(path=m['path'],page=n))
 def test_all_texts_get_markdown_and_private_paths_stay_private(self):
  m=self.text('Guia','## Conteúdo\n\nSQL de referência.');r=locator.convert_all(self.root);self.assertEqual(r['textConverted'],1);read=locator.read(self.root,dict(path=m['path']));self.assertTrue(acervo.resolve(self.root,read['path']).is_file());self.assertIn('SQL',read['markdown'])
  with self.assertRaises(ValueError):locator.read(self.root,dict(path='dados/ia-config.json'))
  with self.assertRaises(ValueError):acervo.resolve(self.root,'acervo/textos/'+'a'*64+'/../../ia-config.json')
 def test_guide_requires_consent_config_sources_and_citations(self):
  m=self.text('SQL','Normalização organiza os dados em relações.');body=dict(title='Normalização SQL',paths=[m['path']],consent=True)
  with patch('study_guides.ai_service.read_config',return_value=dict(model='teste')),patch('study_guides.ai_service.complete') as complete:
   with self.assertRaises(ValueError):guides.generate(self.root,{**body,'consent':False})
   complete.assert_not_called()
   with self.assertRaises(ValueError):guides.generate(self.root,{**body,'paths':[]})
   complete.return_value=json.dumps(dict(markdown='## Conceitos\n\n'+'Texto sustentado pela referência. '*3+' [R999]'))
   with self.assertRaises(ValueError):guides.generate(self.root,body)
   complete.return_value=json.dumps(dict(markdown='## Conceitos\n\n'+'Texto sustentado pela referência. '*3+' [R1] https://inventada.example'))
   with self.assertRaises(ValueError):guides.generate(self.root,body)
 def test_guide_has_reviewed_provenance_and_is_saved_through_acervo(self):
  m=self.text('SQL','Normalização organiza dados.');body=dict(title='Normalização',paths=[m['path']],consent=True)
  with patch('study_guides.ai_service.read_config',return_value=dict(model='teste')),patch('study_guides.ai_service.complete',return_value=json.dumps(dict(markdown='## Estudo\n\n'+'Leia os fundamentos e revise exemplos. '*3+' [R1]'))):draft=guides.generate(self.root,body)
  self.assertIn(m['path'],draft['markdown']);self.assertEqual(len(acervo.catalog(self.root)),1)
  with self.assertRaises(ValueError):guides.save(self.root,dict(draft=draft['id']))
  result=guides.save(self.root,dict(draft=draft['id'],reviewed=True));self.assertTrue(result['material']['aiGenerated']);self.assertTrue(result['material']['markdown']);self.assertEqual(result['material']['sourceReferences'][0]['id'],'R1');self.assertTrue(locator.read(self.root,dict(path=result['material']['path']))['generated']);self.assertEqual(len(acervo.catalog(self.root)),2)
 def test_online_source_fetch_is_bounded_and_not_invented(self):
  with patch('study_guides.web_sources.fetch',return_value=(b'<html><title>Fonte real</title><p>SQL base</p><script>segredo</script></html>','text/html','https://example.com/real')) as fetch:
   r=guides.remote('https://example.com/real');self.assertEqual(r['title'],'Fonte real');self.assertIn('SQL base',r['text']);self.assertNotIn('segredo',r['text']);fetch.assert_called_once_with('https://example.com/real',limit=4000000)
if __name__=='__main__':unittest.main()
