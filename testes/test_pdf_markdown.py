import base64,json,sqlite3,sys,tempfile,unittest,threading,hashlib
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'sistema'))
import pdf_markdown as md,acervo,knowledge,backup_service
class MarkdownTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);(self.root/'seeds').mkdir();(self.root/'seeds/biblioteca.json').write_text('[]');self.pdf=next((ROOT/'materiais/provas').glob('bnb-2022-prova-objetiva-conhecimentos-gerais-*.pdf'))
 def tearDown(self):
  with md.LOCK:futures=[f for (root,digest),f in md.FUTURES.items() if root==str(self.root.resolve())]
  for f in futures:f.result(timeout=65)
  self.tmp.cleanup()
 def upload(self):return acervo.upload(self.root,{'title':'Prova BNB para Markdown','filename':'prova.pdf','base64':base64.b64encode(self.pdf.read_bytes()).decode()})['material']
 def test_original_preserved_pages_citations_and_dedup(self):
  item=self.upload();job=md.wait(self.root,item);self.assertEqual(job['status'],'completed');self.assertEqual(acervo.resolve(self.root,item['path']).read_bytes(),self.pdf.read_bytes());file=acervo.resolve(self.root,job['path']);self.assertTrue(file.is_file());text=file.read_text();self.assertIn('## Página 1',text);self.assertIn('## Página 3',text);self.assertIn('Gandhi',text);self.assertEqual(job['id'],hashlib.sha256(self.pdf.read_bytes()).hexdigest());self.assertEqual(md.ensure(self.root,item)['id'],job['id']);self.assertEqual(len(list((self.root/'dados/acervo/markdown').glob('*'))),1)
  refs=knowledge.search(self.root,'Gandhi');self.assertTrue(refs);self.assertEqual(refs[0]['path'],item['path']);self.assertEqual(refs[0]['page'],1);self.assertIn('Gandhi',md.content(self.root,item))
  (acervo.resolve(self.root,item['path']).parent/'extraido.txt').unlink()
  self.assertIn('Gandhi',acervo.page_text(self.root,item,1,1)[0]['text'])
  preview=acervo.handle(self.root,{'action':'markdown-preview','path':item['path']});self.assertEqual(preview['path'],job['path']);self.assertFalse(preview['truncated'])
 def test_upload_returns_while_conversion_is_blocked_and_backup_blocks(self):
  gate=threading.Event();entered=threading.Event();original=acervo.run
  def run(command,timeout=45):
   if command[0]=='pdftotext':entered.set();gate.wait(8)
   return original(command,timeout)
  with patch('acervo.run',side_effect=run):
   item=self.upload();self.assertTrue(entered.wait(3));self.assertTrue(md.active(self.root));self.assertIn(md.ensure(self.root,item)['status'],['queued','running']);self.assertFalse((acervo.resolve(self.root,item['path']).parent/'extraido.txt').exists())
   with self.assertRaises(ValueError):backup_service.export(self.root,self.root/'dados/no.sqlite3')
   with self.assertRaises(ValueError):backup_service.restore(self.root,self.root/'dados/no.sqlite3',b'',True)
   gate.set();md.wait(self.root,item)
  self.assertFalse(md.active(self.root))
 def test_failed_conversion_can_retry_without_reupload(self):
  original=acervo.run
  def run(command,timeout=45):
   if command[0]=='pdftotext':raise ValueError('Falha simulada')
   return original(command,timeout)
  with patch('acervo.run',side_effect=run):item=self.upload();self.assertEqual(md.wait(self.root,item)['status'],'error')
  acervo.handle(self.root,{'action':'markdown-retry','path':item['path']});self.assertEqual(md.wait(self.root,item)['status'],'completed');self.assertEqual(len(acervo.catalog(self.root)),1)
 def test_empty_pdf_marked_for_ocr_and_not_fabricated(self):
  original=acervo.run
  def run(command,timeout=45):
   if command[0]=='pdftotext':Path(command[-1]).write_text('\f\f\f');return b''
   return original(command,timeout)
  with patch('acervo.run',side_effect=run):item=self.upload();job=md.wait(self.root,item)
  self.assertEqual(job['status'],'needs_ocr');self.assertEqual(job['emptyPages'],[1,2,3]);self.assertFalse(job['textAvailable'])
  with self.assertRaises(ValueError):md.content(self.root,item)
  self.assertIn('sem texto selecionável',acervo.resolve(self.root,job['path']).read_text())
 def test_restart_resumes_queued_job_and_missing_output(self):
  item=self.upload();job=md.wait(self.root,item);file=md.directory(self.root,job['id'])/'status.json';saved=json.loads(file.read_text());saved['status']='running';acervo.atomic(file,saved);self.assertEqual(md.wait(self.root,item)['status'],'completed');acervo.resolve(self.root,job['path']).unlink();self.assertEqual(md.wait(self.root,item)['status'],'completed')
 def test_code_tables_and_boundaries_are_not_invented(self):
  text='SELECT nome\nFROM clientes;\n\nNome     Idade\nAna      20\nJoão     30\n\nTexto de uma li-\nnhagem.';out=md.page_markdown(text);self.assertIn('```text\nSELECT nome\nFROM clientes;',out);self.assertIn('Nome     Idade',out);self.assertIn('linhagem.',out)
 def test_paths_cannot_access_credentials_and_unknown_retry_is_rejected(self):
  item=self.upload();md.wait(self.root,item)
  for path in ['acervo/markdown/'+'a'*64+'/../../ia-config.json','acervo/markdown/../../ia-config.json']:
   with self.assertRaises(ValueError):acervo.resolve(self.root,path)
  with self.assertRaises(ValueError):acervo.handle(self.root,{'action':'markdown-retry','path':'materiais/unknown.pdf'})
 def test_legacy_pdf_is_enqueued_without_moving_original(self):
  (self.root/'materiais').mkdir();file=self.root/'materiais/existente.pdf';file.write_bytes(self.pdf.read_bytes());item={'title':'PDF legado','path':'materiais/existente.pdf','format':'pdf','status':'baixado'};(self.root/'seeds/biblioteca.json').write_text(json.dumps([item]));rows=acervo.library(self.root);self.assertIn('conversion',rows[0]);md.wait(self.root,item);self.assertIn('Gandhi',md.content(self.root,item));self.assertTrue(file.exists())
