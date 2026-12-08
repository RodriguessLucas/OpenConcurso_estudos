import unittest,tempfile,sys,json
from pathlib import Path
from unittest.mock import patch,MagicMock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import study_resources as sr,ai_service,knowledge
class StudyResourcesTest(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);(self.root/'dados').mkdir();self.read=lambda:{'data':{'topics':[dict(id='ti',title='Transações e isolamento SQL')]}}
 def tearDown(self):self.tmp.cleanup()
 def test_catalog_never_calls_external_ai(self):
  with patch('study_resources.knowledge.search',return_value=[dict(reference='R1',title='SQL',path='materiais/sql.txt',chunk=2,page=None,text='Trecho real')]),patch('study_resources.ai_service.complete') as call:
   result=sr.handle(self.root,self.read,dict(topic='ti',mode='catalog'));call.assert_not_called();self.assertEqual(result['references'][0]['chunk'],2)
 def test_local_permission_is_respected(self):
  with patch('study_resources.knowledge.search',return_value=[dict(reference='R1')]),patch('study_resources.ai_service.complete') as call:
   result=sr.handle(self.root,self.read,dict(topic='ti',mode='citations'));self.assertTrue(result['permissionRequired']);call.assert_not_called()
 def test_citations_reject_invented_reference(self):
  with patch('study_resources.knowledge.search',return_value=[dict(reference='R1',text='Trecho')]),patch('study_resources.ai_service.read_config',return_value=dict(localKnowledge=True,model='mock',provider='mock')),patch('study_resources.ai_service.complete',return_value=json.dumps(dict(summary='ler',recommendations=[dict(reference='R999',reason='inexistente')]))):
   result=sr.handle(self.root,self.read,dict(topic='ti',mode='citations'));self.assertTrue(result['aiFailed']);self.assertEqual(result['references'][0]['reference'],'R1');self.assertNotIn('recommendations',result)
 def test_no_youtube_key_is_search_not_invented_video(self):
  result=sr.handle(self.root,self.read,dict(topic='ti',mode='videos'));self.assertEqual(result['videos'],[]);self.assertTrue(result['needsYoutubeKey']);self.assertTrue(result['searchUrl'].startswith('https://www.youtube.com/results?'))
 def test_youtube_key_is_private_and_separate(self):
  public=sr.configure(self.root,dict(key='youtube-private-key'));self.assertTrue(public['youtubeConfigured']);self.assertNotIn('youtube-private-key',json.dumps(public));self.assertEqual(ai_service.read_store(self.root)['connections'],[]);sr.configure(self.root,dict(clear=True));self.assertFalse(ai_service.public_config(self.root)['youtubeConfigured'])
 def test_youtube_metadata_and_header_without_key_in_url(self):
  data={'items':[dict(id={'videoId':'abcdefghijk'},snippet=dict(title='Aula &amp; SQL',channelTitle='Canal',description='Sobre SQL')),dict(id={'videoId':'bad-id'},snippet={})]};response=MagicMock();response.__enter__.return_value.read.return_value=json.dumps(data).encode();opener=MagicMock();opener.open.return_value=response
  with patch('study_resources.urllib.request.build_opener',return_value=opener):rows=sr.youtube_search('SQL','private-key')
  self.assertEqual(len(rows),1);self.assertEqual(rows[0]['title'],'Aula & SQL');req=opener.open.call_args.args[0];self.assertNotIn('private-key',req.full_url);self.assertEqual(req.get_header('X-goog-api-key'),'private-key')
 def test_model_cannot_invent_video_id(self):
  sr.configure(self.root,dict(key='youtube-private-key'))
  with patch('study_resources.youtube_search',return_value=[dict(id='abcdefghijk',url='https://www.youtube.com/watch?v=abcdefghijk',title='Vídeo real')]),patch('study_resources.ai_service.read_config',return_value=dict(model='mock',provider='mock')),patch('study_resources.ai_service.complete',return_value=json.dumps(dict(recommendations=[dict(id='fakefake123',reason='inventado')]))):
   result=sr.handle(self.root,self.read,dict(topic='ti',mode='videos'));self.assertEqual(result['videos'][0]['id'],'abcdefghijk');self.assertIn('originais',result['summary'])
 def test_pdf_page_comes_from_form_feed_not_model(self):
  (self.root/'seeds').mkdir();(self.root/'materiais').mkdir();(self.root/'conteudos/extraidos').mkdir(parents=True);(self.root/'materiais/sql.pdf').write_bytes(b'placeholder');(self.root/'conteudos/extraidos/sql.txt').write_text('primeira pagina\f'+'isolamento serializable '*60);(self.root/'seeds/biblioteca.json').write_text(json.dumps([dict(title='SQL',status='baixado',path='materiais/sql.pdf',url='https://example.com/sql.pdf')]))
  rows=knowledge.search(self.root,'isolamento serializable');self.assertTrue(rows);self.assertEqual(rows[0]['page'],1)
if __name__=='__main__':unittest.main()
