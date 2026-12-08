import unittest,sys,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import exams
class ExamsTest(unittest.TestCase):
 def state(self):return dict(questions=[dict(id='q1',answer='Certo',prompt='Item 1',topic='t'),dict(id='q2',answer='Errado',prompt='Item 2',topic='t'),dict(id='q3',answer='Certo',prompt='Item 3',topic='t'),dict(id='x',answer='Anulada',annulled=True)],exams=[],attempts=[],reviews=[])
 def start(self,s,mode='penalty'):
  exams.action(s,dict(action='start',ids=['q1','q2','q3'],minutes=1,scoreMode=mode),1000);return s['exams'][0]
 def test_scoring_blank_penalty_and_idempotence(self):
  s=self.state();e=self.start(s);exams.action(s,dict(action='answer',id=e['id'],question='q1',choice='Certo'),2000);exams.action(s,dict(action='answer',id=e['id'],question='q2',choice='Certo'),3000);exams.action(s,dict(action='finish',id=e['id']),4000)
  self.assertEqual(e['result'],dict(correct=1,wrong=1,blank=1,total=3,points=0,maxPoints=3,accuracy=33.3));self.assertEqual(len(s['attempts']),2);self.assertEqual(len(s['reviews']),1)
  exams.action(s,dict(action='finish',id=e['id']),5000);self.assertEqual(len(s['attempts']),2)
 def test_expiration_rejects_late_answer_and_survives_reload(self):
  s=self.state();e=self.start(s);eid=e['id'];deadline=e['deadlineAt'];saved=copy.deepcopy(s);exams.action(saved,dict(action='answer',id=eid,question='q1',choice='Certo'),deadline+1)
  e=saved['exams'][0];self.assertEqual(e['status'],'completed');self.assertEqual(e['answers'],{});self.assertEqual(e['finishedAt'],deadline);self.assertEqual(e['reason'],'time')
 def test_invalid_selection_and_mixed_penalty(self):
  s=self.state()
  for ids in [['q1','q1'],['x'],['unknown']]:
   with self.assertRaises(ValueError):exams.action(s,dict(action='start',ids=ids,minutes=1),1000)
  s['questions'][0]['answer']='A'
  with self.assertRaises(ValueError):self.start(s)
 def test_snapshot_and_clear(self):
  s=self.state();e=self.start(s,'simple');s['questions'][0]['answer']='Errado';self.assertEqual(e['questions'][0]['answer'],'Certo')
  exams.action(s,dict(action='answer',id=e['id'],question='q1',choice='Certo'),2000);exams.action(s,dict(action='answer',id=e['id'],question='q1',choice=None),3000);self.assertNotIn('q1',e['answers'])
 def test_validation_rejects_invalid_answers(self):
  s=self.state();e=self.start(s);e['answers']['q1']='A'
  with self.assertRaises(ValueError):exams.validate(e)
if __name__=='__main__':unittest.main()
