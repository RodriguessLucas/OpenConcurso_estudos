import base64,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'sistema'))
import acervo,web_sources,knowledge
class AcervoTest(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);(self.root/'seeds').mkdir();(self.root/'seeds/biblioteca.json').write_text('[]')
 def upload(self,text='1 Questão de SQL\n(A) A\n(B) B\n(C) C\n(D) D\n(E) E'):
  return acervo.upload(self.root,dict(title='Prova de referência SQL',text=text))['material']
 def test_upload_deduplicates_and_knowledge_reads_private_material(self):
  one=self.upload();two=self.upload();self.assertEqual(one['assetId'],two['assetId']);self.assertEqual(len(acervo.catalog(self.root)),1);self.assertTrue(acervo.resolve(self.root,one['path']).is_file());self.assertTrue(knowledge.search(self.root,'SQL'));self.assertEqual(json.loads((self.root/'seeds/biblioteca.json').read_text()),[])
  with self.assertRaises(ValueError):acervo.resolve(self.root,'acervo/'+one['assetId']+'/../../ia-config.json')
 def test_extraction_cannot_infer_answer_without_key_and_requires_review(self):
  item=self.upload();q=dict(number=1,prompt='Qual alternativa?',context='Contexto',type='multiple',options={x:'Opção '+x for x in 'ABCDE'},answer='A',pages=[1],answerPages=[])
  draft=acervo.draft(self.root,item,None,[q],[1],[],'IA: teste');self.assertEqual(draft['questions'][0]['answer'],'');edit=draft['questions'][0]|dict(answer='B',official=True);body=dict(material=item['assetId'],draft=draft['id'],topic='t',questions=[edit]);state=dict(topics=[dict(id='t')])
  with self.assertRaises(ValueError):acervo.prepared_questions(self.root,body,state)
  edit['reviewed']=True;rows=acervo.prepared_questions(self.root,body,state);self.assertFalse(rows[0]['official']);self.assertTrue(rows[0]['imported']);self.assertFalse(rows[0].get('aiGenerated',False));self.assertEqual(rows[0]['answer'],'B')
 def test_out_of_range_source_and_answer_pages_rejected(self):
  item=self.upload();q=dict(prompt='Questão',type='ce',answer='Certo',pages=[999])
  with self.assertRaises(ValueError):acervo.draft(self.root,item,None,[q],[1],[],'manual')
  q.update(pages=[1],answerPages=[2])
  with self.assertRaises(ValueError):acervo.draft(self.root,item,item,[q],[1],[1],'manual')
 def test_ai_receives_only_selected_source_and_key_pages(self):
  item=self.upload();key=self.upload('Gabarito: 1 - C');row=dict(number=1,prompt='Qual alternativa SQL?',type='multiple',options={x:'Opção '+x for x in 'ABCDE'},answer='C',pages=[1],answerPages=[1],evidence='1 - C')
  with patch('acervo.ai_service.read_config',return_value={'model':'mock'}),patch('acervo.ai_service.complete',return_value=json.dumps({'questions':[row]})) as complete:
   result=acervo.extract(self.root,dict(material=item['assetId'],answerMaterial=key['assetId'],first=1,last=1,answerFirst=1,answerLast=1));self.assertEqual(result['questions'][0]['answer'],'C');self.assertIn('NÃO pixels',complete.call_args.args[1]);self.assertIn('NÃO crie questões',complete.call_args.args[1])
 def test_pdf_text_and_images_preserve_source(self):
  pdf=next((ROOT/'materiais/provas').glob('bnb-2022-prova-objetiva-conhecimentos-gerais-*.pdf'));item=acervo.upload(self.root,dict(title='BNB geral',filename='prova.pdf',base64=base64.b64encode(pdf.read_bytes()).decode()))['material'];self.assertEqual(item['pages'],3);__import__('pdf_markdown').wait(self.root,item);item=acervo.library(self.root)[0];self.assertTrue(item['textAvailable']);preview=acervo.handle(self.root,dict(action='preview',material=item['assetId'],first=1,last=1));self.assertIn('Gandhi',preview['pages'][0]['text']);self.assertTrue(acervo.resolve(self.root,preview['images'][0].lstrip('/')).exists())
 def test_rejects_binary_invalid_base64_and_active_upload_formats(self):
  for body in [dict(title='X',filename='a.html',base64='YQ=='),dict(title='X',filename='a.pdf',base64='!!!'),dict(title='X',text='\0binary')]:
   with self.assertRaises(ValueError):acervo.upload(self.root,body)
class PublicWebTest(unittest.TestCase):
 def test_internal_targets_and_credentials_rejected(self):
  for url in ['file:///etc/passwd','http://127.0.0.1/x','https://user:pass@example.org/x','https://example.org:8765/x']:
   with self.assertRaises(ValueError):web_sources.public_target(url)
  with patch('web_sources.socket.getaddrinfo',return_value=[(2,1,6,'',('127.0.0.1',443))]):
   with self.assertRaises(ValueError):web_sources.public_target('https://example.org/x')
 def test_search_exposes_only_real_feed_links(self):
  feed=b'<rss><channel><item><title>Prova original</title><link>https://official.example/prova.pdf</link></item><item><title>Bad</title><link>javascript:alert(1)</link></item></channel></rss>'
  with patch('web_sources.fetch',return_value=(feed,'application/xml','https://www.bing.com/search')):
   r=web_sources.search(Path('/tmp'),'Prova BNB TI');self.assertEqual(len(r['results']),1);self.assertEqual(r['results'][0]['url'],'https://official.example/prova.pdf')
 def test_search_failure_returns_honest_browser_fallback(self):
  with patch('web_sources.fetch',side_effect=ValueError('Falha')):r=web_sources.search(Path('/tmp'),'Prova BNB');self.assertTrue(r['unavailable']);self.assertEqual(r['results'],[])
