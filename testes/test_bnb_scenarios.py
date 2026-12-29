import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import exams

class Bnb(unittest.TestCase):
 def build(self,code,counts):
  qs=[dict(id=str(i)+'-'+str(j),topic=t,prompt='Item',answer='A') for i,(t,n) in enumerate(zip(['t1','t7','t11','t43'],counts)) for j in range(n)]
  s=dict(questions=qs,exams=[],attempts=[],reviews=[])
  return s,dict(action='start',ids=[q['id'] for q in qs],minutes=54,bnb=dict(code=code,weights=[1,1,2 if code!='A' else 1,1][:len(counts)],minimum=[50]*len(counts)))
 def test_points(self):
  for code,n,total in [('A',15,70),('B',15,110),('C',10,100)]:
   s,b=self.build(code,[n,n,40])
   exams.action(s,b,100)
   e=s['exams'][0]
   e['answers']={q['id']:'A' for q in e['questions'] if q['id']!='2-0'}
   exams.finish(s,e,200)
   exams.validate(e)
   self.assertEqual(e['result']['maxPoints'],total)
   self.assertEqual(e['result']['points'],total-b['bnb']['weights'][2])
   self.assertEqual(e['result']['blank'],1)
 def test_import(self):
  s,b=self.build('D',[3,3,18,3])
  b.update(importAnswers=dict.fromkeys(b['ids'],'A'),importGuessed=['0-0'])
  exams.action(s,b)
  self.assertEqual(len(s['attempts']),27)
  self.assertEqual(s['exams'][0]['result']['areas'][0]['safe'],2)
  with self.assertRaises(ValueError):exams.action(s,b)
 def test_invalid(self):
  s,b=self.build('B',[15,15,40])
  b['bnb']['weights'][0]=-1
  with self.assertRaises(ValueError):exams.action(s,b)
  self.assertFalse(s['exams'])
