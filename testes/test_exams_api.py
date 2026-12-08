import unittest,sys,json,threading,tempfile,urllib.request,sqlite3
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import servidor as mod
class ExamsAPITest(unittest.TestCase):
 def test_exam_api_saves_grade_and_enforces_timeout(self):
  with tempfile.TemporaryDirectory() as tmp:
   original_root,original_db=mod.ROOT,mod.DB;mod.ROOT=Path(tmp);mod.DB=mod.ROOT/'dados/test.sqlite3';(mod.ROOT/'dados').mkdir();(mod.ROOT/'seeds').mkdir()
   for f in ['conteudos.json','questoes.json','biblioteca.json']:(mod.ROOT/'seeds'/f).write_bytes((original_root/'seeds'/f).read_bytes())
   server=mod.HTTPServer(('127.0.0.1',0),mod.Handler);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();url=f'http://127.0.0.1:{server.server_port}'
   def call(path,body=None):
    req=urllib.request.Request(url+path,data=json.dumps(body).encode() if body else None,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req) as r:return json.load(r)
   try:
    initial=call('/api/state');q=next(q for q in initial['data']['questions'] if q['answer'] in ['Certo','Errado']);started=call('/api/exams',dict(action='start',ids=[q['id']],minutes=1,scoreMode='penalty'));eid=started['examId']
    call('/api/exams',dict(action='answer',id=eid,question=q['id'],choice=q['answer']));self.assertEqual(call('/api/state')['data']['exams'][0]['answers'][q['id']],q['answer'])
    finished=call('/api/exams',dict(action='finish',id=eid));self.assertEqual(finished['data']['exams'][0]['result']['points'],1)
    second=call('/api/exams',dict(action='start',ids=[q['id']],minutes=1,scoreMode='penalty'));eid=second['examId']
    with mod.connect() as c:
     row=c.execute('SELECT json FROM estado WHERE id=1').fetchone();d=json.loads(row[0]);d['exams'][-1]['startedAt']=1;d['exams'][-1]['deadlineAt']=2;c.execute('UPDATE estado SET json=? WHERE id=1',(json.dumps(d),))
    expired=call('/api/exams',dict(action='answer',id=eid,question=q['id'],choice=q['answer']));last=expired['data']['exams'][-1];self.assertEqual(last['reason'],'time');self.assertEqual(last['answers'],{});self.assertEqual(last['result']['blank'],1)
   finally:server.shutdown();server.server_close();mod.ROOT,mod.DB=original_root,original_db
if __name__=='__main__':unittest.main()
