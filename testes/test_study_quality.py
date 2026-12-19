import copy,json,sqlite3,tempfile,unittest,sys,zipfile,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import study_quality as sq,catalog_service as cat,backup_service
class StudyQualityTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);(self.root/'dados').mkdir();(self.root/'materiais').mkdir();self.file=self.root/'materiais/livro.txt';self.file.write_text('Conceito, exemplo e fonte.');self.db=self.root/'dados/estudos.sqlite3';self.c=sqlite3.connect(self.db);self.c.row_factory=sqlite3.Row;cat.setup(self.c)
  self.q=dict(id='q1',prompt='Uma questão com contexto claro.',options={k:'Opção '+k for k in 'ABCDE'},answer='A',type='multiple',explanation='\n\n'.join(k+') justificativa' for k in 'ABCDE'),official=False,topic='t',pdf='/materiais/livro.txt')
  self.data=dict(questions=[self.q],attempts=[dict(id='a',question='q1',correct=False)]);self.original=copy.deepcopy(self.data);self.lib=[dict(path='materiais/livro.txt',title='Livro',format='txt',status='baixado')]
  a=cat.handle(self.c,dict(action='save-contest',name='BNB TI base 2022',role='Desenvolvimento',year=2022),self.data,self.lib);self.plan=a['plan'];self.cid=a['contests'][0]['id'];b=cat.handle(self.c,dict(action='save-node',plan=self.plan,title='SQL e integridade',kind='topic'),self.data,self.lib);self.node=b['program'][0]['id']
  cat.handle(self.c,dict(action='link-material',node=self.node,path='materiais/livro.txt'),self.data,self.lib);cat.handle(self.c,dict(action='link-question',node=self.node,question='q1'),self.data,self.lib)
  self.other=cat.handle(self.c,dict(action='add-profile',contest=self.cid,role='Infraestrutura',year=2022),self.data,self.lib)['plan']
 def tearDown(self):self.c.close();self.tmp.cleanup()
 def report(self,plan=None):return sq.report(self.root,self.c,{'plan':plan or self.plan},self.data,self.lib)
 def payload(self,kind='question'):
  item=next(x for x in self.report()['items'] if x['kind']==kind);return dict(plan=self.plan,target=item['id'],fingerprint=item['fingerprint'],confirmed=True,reviewer='Revisor de teste',reviewVersion=0,checks={key:dict(status='pass',evidence='Documento fonte, página 4, exemplo conferido.') for key,_,_ in sq.CRITERIA[kind]})
 def save(self,b):return sq.save(self.root,self.c,b,self.data,self.lib)
 def test_links_and_structural_validity_do_not_become_quality(self):
  r=self.report();s=r['summary'];self.assertEqual(s['topicsWithMaterials'],1);self.assertEqual(s['ownQuestions'],1);self.assertEqual(s['questionsWithoutStructuralAlerts'],1);self.assertEqual(s['topicsFullyReviewed'],0);self.assertEqual(s['targetsWithReview'],0);self.assertEqual(s['criteria']['unknown'],14);self.assertFalse(sq.has_table(self.c));self.assertEqual(self.data,self.original)
 def test_profiles_and_empty_program(self):
  r=self.report(self.other);self.assertEqual(r['items'],[]);self.assertEqual(r['summary']['targets'],0)
  with self.assertRaises(ValueError):self.report('invalid')
 def test_evidence_critical_failure_and_revision_history(self):
  b=self.payload();b['checks']['technical']['status']='fail';self.save(b);r=self.report();self.assertEqual(r['summary']['criticalFailures'],1);self.assertEqual(r['summary']['targetsWithReview'],1);self.assertFalse(next(x for x in r['items'] if x['kind']=='question')['reviewComplete'])
  with self.assertRaises(ValueError):self.save(b)
  b['reviewVersion']=1;b['checks']['technical']['status']='pass';self.save(b);self.assertEqual(self.c.execute('SELECT COUNT(*) FROM study_quality_reviews').fetchone()[0],2);self.assertEqual(self.report()['summary']['criticalFailures'],0);self.assertEqual(self.data,self.original)
 def test_unknown_and_missing_evidence_are_not_passed(self):
  b=self.payload();b['checks']['technical']['evidence']='';
  with self.assertRaises(ValueError):self.save(b)
  b=self.payload();b['checks']['technical']=dict(status='unknown',evidence='');self.save(b);q=next(x for x in self.report()['items'] if x['kind']=='question');self.assertFalse(q['reviewComplete'])
 def test_edited_question_invalidates_old_review_and_old_save(self):
  b=self.payload();self.save(b);self.q['options']['B']='Outra opção';r=self.report();self.assertEqual(r['summary']['staleReviews'],1);self.assertEqual(r['summary']['targetsWithReview'],0)
  b['reviewVersion']=1
  with self.assertRaises(ValueError):self.save(b)
 def test_file_and_program_changes_invalidate_reviews(self):
  self.save(self.payload('material'));self.save(self.payload('topic'));self.file.write_text('Texto alterado');self.assertEqual(self.report()['summary']['staleReviews'],2)
  b=self.payload('question');self.save(b);cat.handle(self.c,dict(action='save-node',plan=self.plan,id=self.node,title='SQL modificado',kind='topic'),self.data,self.lib);self.assertEqual(self.report()['summary']['staleReviews'],3)
 def test_actual_file_hash_not_only_catalog_metadata(self):
  self.save(self.payload());self.file.write_text('Mudança da referência');self.assertEqual(self.report()['summary']['staleReviews'],1)
 def test_invalid_alternatives_and_non_map_rationale(self):
  self.q['options']['B']=self.q['options']['A'];self.q['explanation']='Explicação geral';self.q['rationale']='Texto comum';q=next(x for x in self.report()['items'] if x['kind']=='question');self.assertIn('Alternativas textualmente repetidas',q['issues']);self.assertIn('Comentários de todas as alternativas não identificados',q['issues'])
 def test_target_outside_plan_and_missing_confirmation(self):
  b=self.payload();b['plan']=self.other
  with self.assertRaises(ValueError):self.save(b)
  b=self.payload();b['confirmed']=False
  with self.assertRaises(ValueError):self.save(b)
 def test_default_prefers_baseline_without_switching_active_plan(self):
  active=cat.handle(self.c,dict(action='save-contest',name='BNB planejamento futuro',role='Desenvolvimento',year=2026),self.data,self.lib)['plan']
  r=sq.report(self.root,self.c,{},self.data,self.lib);self.assertEqual(r['selected'],self.plan);self.assertEqual(cat.listing(self.c)['activePlan'],active)
 def test_full_backup_contains_review_table(self):
  self.save(self.payload());payload=backup_service.export(self.root,self.db)
  with zipfile.ZipFile(io.BytesIO(payload)) as z:(self.root/'restored.sqlite3').write_bytes(z.read('estudos.sqlite3'))
  with sqlite3.connect(self.root/'restored.sqlite3') as c:self.assertEqual(c.execute('SELECT COUNT(*) FROM study_quality_reviews').fetchone()[0],1)
