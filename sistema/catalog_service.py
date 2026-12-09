"""CRUD de programas universais. Estado de estudo legado continua em sua API.

As tabelas questions/activity da fundação são reservadas à migração futura; os
vínculos de treino usam IDs do estado vigente, sem copiar os seus payloads.
"""
import datetime,hashlib,json,sqlite3,uuid
import universal_store as store

def uid():return str(uuid.uuid4())
def text(v,n=300):return str(v or '').strip()[:n]
def rows(c,sql,args=()):return [dict(r) for r in c.execute(sql,args)]
def require(c,table,identifier):
 if table not in ['contests','editions','profiles','study_plans','contents','program_items','conversations']:raise ValueError('Entidade inválida.')
 r=c.execute('SELECT * FROM '+table+' WHERE id=?',(identifier,)).fetchone()
 if not r:raise ValueError('Registro não encontrado.')
 return dict(r)
def setup(c):
 store.initialize(c)
 with c:
  c.execute('CREATE TABLE IF NOT EXISTS catalog_question_links(content_id TEXT NOT NULL REFERENCES contents(id),question_id TEXT NOT NULL,PRIMARY KEY(content_id,question_id))')
  c.execute('CREATE TABLE IF NOT EXISTS catalog_settings(key TEXT PRIMARY KEY,value TEXT NOT NULL)')
  c.execute('CREATE TABLE IF NOT EXISTS catalog_proposals(id TEXT PRIMARY KEY,plan_id TEXT REFERENCES study_plans(id),json TEXT NOT NULL)')
def listing(c):
 return {'reusableContents':rows(c,'SELECT id,title,kind FROM contents ORDER BY title'),'contests':rows(c,'''SELECT c.*,e.id edition_id,e.year,e.status,e.source,p.id profile_id,p.name role,p.board,s.id plan_id FROM contests c JOIN editions e ON e.contest_id=c.id JOIN profiles p ON p.edition_id=e.id JOIN study_plans s ON s.profile_id=p.id ORDER BY c.rowid'''),'activePlan':(c.execute("SELECT value FROM catalog_settings WHERE key='activePlan'").fetchone() or [''])[0]}
def details(c,plan):
 require(c,'study_plans',plan)
 result=listing(c);result['program']=rows(c,'SELECT p.*,c.title,c.kind,c.payload FROM program_items p JOIN contents c ON c.id=p.content_id WHERE p.plan_id=? ORDER BY p.position,p.rowid',(plan,))
 for item in result['program']:
  item['meta']=json.loads(item.pop('payload'));item['materials']=rows(c,'SELECT m.* FROM materials m JOIN content_materials l ON m.id=l.material_id WHERE l.content_id=?',(item['content_id'],));item['questionIds']=[r[0] for r in c.execute('SELECT question_id FROM catalog_question_links WHERE content_id=?',(item['content_id'],))]
 result['grades']=rows(c,'SELECT id,source,source_hash FROM reference_grades WHERE plan_id=?',(plan,))
 result['gradeEntries']=rows(c,'SELECT e.* FROM grade_entries e JOIN reference_grades g ON g.id=e.grade_id WHERE g.plan_id=? ORDER BY e.rowid',(plan,))
 for e in result['gradeEntries']:e['meta']=json.loads(e.pop('payload'))
 return result

def handle(c,body,state,library):
 c.row_factory=sqlite3.Row;action=body.get('action');plan=text(body.get('plan'))
 if action=='list':return listing(c)
 if action=='detail':return details(c,plan)
 with c:
  if action=='save-contest':
   name=text(body.get('name'));role=text(body.get('role'));year=int(body.get('year') or datetime.date.today().year)
   if not name or not role or not 1900<=year<=2200:raise ValueError('Informe concurso, cargo e ano válidos.')
   cid=text(body.get('id'));status=text(body.get('status')) or 'pre_edital'
   if status not in ['pre_edital','publicado','encerrado']:raise ValueError('Situação inválida.')
   if cid:
    old=next((r for r in listing(c)['contests'] if r['id']==cid and (not body.get('profileId') or r['profile_id']==body['profileId'])),None)
    if not old:raise ValueError('Concurso não encontrado.')
    c.execute('UPDATE contests SET name=?,institute=?,revision=revision+1 WHERE id=?',(name,text(body.get('institute')),cid));c.execute('UPDATE editions SET year=?,status=?,source=? WHERE id=?',(year,status,text(body.get('source'),1500),old['edition_id']));c.execute('UPDATE profiles SET name=?,board=? WHERE id=?',(role,text(body.get('board')),old['profile_id']));plan=old['plan_id']
   else:
    cid,eid,pid,plan=uid(),uid(),uid(),uid();c.execute('INSERT INTO contests(id,name,institute) VALUES(?,?,?)',(cid,name,text(body.get('institute'))));c.execute('INSERT INTO editions(id,contest_id,year,status,source) VALUES(?,?,?,?,?)',(eid,cid,year,status,text(body.get('source'),1500)));c.execute('INSERT INTO profiles(id,edition_id,name,board) VALUES(?,?,?,?)',(pid,eid,role,text(body.get('board'))));c.execute('INSERT INTO study_plans(id,profile_id,name) VALUES(?,?,?)',(plan,pid,name+' · '+role))
   c.execute("INSERT INTO catalog_settings VALUES('activePlan',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",(plan,))
  elif action=='add-profile':
   contest=require(c,'contests',body['contest']);role=text(body.get('role'));year=int(body.get('year') or 2026)
   if not role or not 1900<=year<=2200:raise ValueError('Informe cargo e ano válidos.')
   edition=c.execute('SELECT id FROM editions WHERE contest_id=? AND year=?',(contest['id'],year)).fetchone()
   eid=edition[0] if edition else uid()
   if not edition:c.execute('INSERT INTO editions(id,contest_id,year,status) VALUES(?,?,?,?)',(eid,contest['id'],year,'pre_edital'))
   pid,plan=uid(),uid();c.execute('INSERT INTO profiles(id,edition_id,name,board) VALUES(?,?,?,?)',(pid,eid,role,text(body.get('board'))));c.execute('INSERT INTO study_plans(id,profile_id,name) VALUES(?,?,?)',(plan,pid,contest['name']+' · '+role));c.execute("INSERT INTO catalog_settings VALUES('activePlan',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",(plan,))
  elif action=='activate':
   require(c,'study_plans',plan);c.execute("INSERT INTO catalog_settings VALUES('activePlan',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",(plan,))
  elif action=='archive-contest':
   require(c,'contests',body['id']);c.execute('UPDATE contests SET archived_at=?,revision=revision+1 WHERE id=?',(None if body.get('restore') else store.timestamp(),body['id']))
  elif action=='save-node':
   require(c,'study_plans',plan);title=text(body.get('title'),1000);kind=body.get('kind','topic');parent=text(body.get('parent')) or None
   if not title or kind not in ['discipline','topic','subtopic']:raise ValueError('Título ou tipo inválido.')
   if parent:
    p=require(c,'program_items',parent)
    if p['plan_id']!=plan:raise ValueError('Pai pertence a outro plano.')
   nid=text(body.get('id'));position=int(body.get('position') or 0)
   if not 0<=position<=100000:raise ValueError('Ordem inválida.')
   weight=body.get('weight');weight=float(weight) if weight not in [None,''] else None
   import math
   if weight is not None and (not math.isfinite(weight) or not 0<=weight<=10000):raise ValueError('Peso inválido.')
   if nid:
    item=require(c,'program_items',nid)
    if item['plan_id']!=plan:raise ValueError('Item fora do plano.')
    cursor=parent;seen={nid}
    while cursor:
     if cursor in seen:raise ValueError('Não é permitido criar um ciclo.')
     seen.add(cursor);cursor=require(c,'program_items',cursor)['parent_id']
    c.execute('UPDATE contents SET title=?,kind=?,payload=? WHERE id=?',(title,kind,store.encode({**json.loads(require(c,'contents',item['content_id'])['payload']),'notes':text(body.get('notes'),12000)}),item['content_id']));c.execute('UPDATE program_items SET parent_id=?,position=?,weight=?,weight_confirmed=? WHERE id=?',(parent,position,weight,int(body.get('weightConfirmed') is True),nid))
   else:
    content=uid();nid=uid();c.execute('INSERT INTO contents(id,title,kind,payload) VALUES(?,?,?,?)',(content,title,kind,store.encode({'notes':text(body.get('notes'),12000)})));c.execute('INSERT INTO program_items(id,plan_id,content_id,parent_id,position,weight,weight_confirmed) VALUES(?,?,?,?,?,?,?)',(nid,plan,content,parent,position,weight,int(body.get('weightConfirmed') is True)))
  elif action=='reuse-content':
   require(c,'study_plans',plan);content=require(c,'contents',body['content'])
   c.execute('INSERT OR IGNORE INTO program_items(id,plan_id,content_id,position) VALUES(?,?,?,?)',(uid(),plan,content['id'],int(body.get('position') or 0)))
  elif action=='remove-node':
   item=require(c,'program_items',body['id'])
   if c.execute('SELECT 1 FROM program_items WHERE parent_id=?',(item['id'],)).fetchone():raise ValueError('Mova ou remova os subtópicos primeiro.')
   c.execute('DELETE FROM program_items WHERE id=?',(item['id'],));plan=item['plan_id']
  elif action in ['link-material','link-question','unlink-material','unlink-question']:
   item=require(c,'program_items',body['node']);plan=item['plan_id']
   if action.endswith('question'):
    qid=text(body.get('question'))
    if action.startswith('link') and qid not in {q['id'] for q in state['questions']}:raise ValueError('Questão inexistente.')
    if action.startswith('unlink'):c.execute('DELETE FROM catalog_question_links WHERE content_id=? AND question_id=?',(item['content_id'],qid))
    else:c.execute('INSERT OR IGNORE INTO catalog_question_links VALUES(?,?)',(item['content_id'],qid))
   else:
    path=text(body.get('path'),2000);mid=hashlib.sha256(path.encode()).hexdigest()
    if action.startswith('unlink'):c.execute('DELETE FROM content_materials WHERE content_id=? AND material_id=?',(item['content_id'],mid))
    else:
     m=next((m for m in library if m.get('path')==path),None)
     if not m:raise ValueError('Material fora da biblioteca.')
     c.execute('INSERT OR IGNORE INTO materials(id,title,path,payload) VALUES(?,?,?,?)',(mid,m['title'],path,store.encode(m)));c.execute('INSERT OR IGNORE INTO content_materials VALUES(?,?,?)',(item['content_id'],mid,'human_review'))
  else:raise ValueError('Ação de catálogo inválida.')
 return {'plan':plan,**(details(c,plan) if plan else listing(c))}
