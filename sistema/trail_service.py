"""Trilha vinculada ao programa; atividades e revisões compatíveis com o estado atual."""
import datetime,hashlib,json,math,sqlite3,uuid
import catalog_service as cat,universal_store as store
TZ=datetime.timezone(datetime.timedelta(hours=-3))
KINDS={'study','questions','review','video'}

def now():return datetime.datetime.now(datetime.timezone.utc)
def today():return now().astimezone(TZ).date()
def date(value):
 try:return datetime.date.fromisoformat(str(value))
 except (ValueError,TypeError):raise ValueError('Data inválida (AAAA-MM-DD).') from None

def integer(value,low,high,label):
 if isinstance(value,bool):raise ValueError(label+' inválido.')
 try:n=int(value)
 except (TypeError,ValueError,OverflowError):raise ValueError(label+' inválido.') from None
 if str(value).strip()!=str(n) and not isinstance(value,int):raise ValueError(label+' deve ser inteiro.')
 if not low<=n<=high:raise ValueError(label+' fora dos limites.')
 return n

def setup(c):
 with c:
  c.execute('CREATE TABLE IF NOT EXISTS trail_settings(plan_id TEXT PRIMARY KEY REFERENCES study_plans(id),revision INTEGER NOT NULL,json TEXT NOT NULL)')
  c.execute('''CREATE TABLE IF NOT EXISTS trail_items(id TEXT PRIMARY KEY,plan_id TEXT NOT NULL REFERENCES study_plans(id),node_id TEXT REFERENCES program_items(id) ON DELETE SET NULL,content_id TEXT NOT NULL REFERENCES contents(id),title TEXT NOT NULL,kind TEXT NOT NULL CHECK(kind IN ('study','questions','review','video')),scheduled_date TEXT NOT NULL,due_date TEXT,status TEXT NOT NULL CHECK(status IN ('pending','running','done','archived')),estimated_minutes INTEGER NOT NULL,actual_minutes INTEGER,started_at TEXT,elapsed_seconds INTEGER NOT NULL DEFAULT 0,completed_at TEXT,source TEXT NOT NULL,note TEXT NOT NULL DEFAULT '',payload TEXT NOT NULL DEFAULT '{}',UNIQUE(plan_id,source))''')
  c.execute('CREATE INDEX IF NOT EXISTS trail_day ON trail_items(plan_id,status,scheduled_date)')
  c.execute("CREATE UNIQUE INDEX IF NOT EXISTS trail_single_timer ON trail_items((1)) WHERE status='running'")
  c.execute('CREATE TABLE IF NOT EXISTS trail_proposals(id TEXT PRIMARY KEY,plan_id TEXT NOT NULL REFERENCES study_plans(id),base_revision INTEGER NOT NULL,fingerprint TEXT NOT NULL,json TEXT NOT NULL,applied_at TEXT)')
  c.execute('CREATE TABLE IF NOT EXISTS trail_diagnostics(id TEXT PRIMARY KEY,plan_id TEXT NOT NULL REFERENCES study_plans(id),node_id TEXT REFERENCES program_items(id) ON DELETE SET NULL,attempt_id TEXT NOT NULL,question_id TEXT NOT NULL,json TEXT NOT NULL,reviewed INTEGER NOT NULL DEFAULT 0,created_at TEXT NOT NULL)')
  c.execute('CREATE TABLE IF NOT EXISTS trail_videos(id TEXT PRIMARY KEY,plan_id TEXT NOT NULL REFERENCES study_plans(id),node_id TEXT REFERENCES program_items(id) ON DELETE SET NULL,url TEXT NOT NULL,json TEXT NOT NULL,UNIQUE(plan_id,node_id,url))')
  c.execute('CREATE TABLE IF NOT EXISTS trail_video_searches(id TEXT PRIMARY KEY,plan_id TEXT NOT NULL REFERENCES study_plans(id),node_id TEXT REFERENCES program_items(id) ON DELETE SET NULL,json TEXT NOT NULL)')

def state(c,fallback=None):
 row=c.execute('SELECT json FROM estado WHERE id=1').fetchone()
 return json.loads(row[0]) if row else fallback

def save_state(c,data,validate,backup):
 validate(data);backup(c);row=c.execute('SELECT revision FROM estado WHERE id=1').fetchone();revision=row[0]+1
 c.execute('UPDATE estado SET revision=?,json=? WHERE id=1',(revision,store.encode(data)))
 return {'data':data,'revision':revision}

def scenario_gaps(data):
 import exams
 latest=next((e for e in reversed(data.get('exams',[])) if e.get('bnb') and e.get('status')=='completed'),None)
 if not latest:return {}
 gaps={}
 for q in latest['questions']:
  correct=latest['answers'].get(q['id'])==q['answer']
  if not correct or q['id'] in latest['guessed']:
   gaps[q['id']]=latest['bnb']['weights'][exams.bnb_area(q)]*(0.5 if correct else 1)
 return gaps

def program(c,plan,data):
 gaps=scenario_gaps(data)
 cat.require(c,'study_plans',plan);detail=cat.details(c,plan);nodes=detail['program'];lookup={n['id']:n for n in nodes};last={a['question']:a for a in data['attempts']}
 for n in nodes:
  aliases={n['content_id'],n['meta'].get('legacyTopic')};ids=set(n['questionIds'])|{q['id'] for q in data['questions'] if (q.get('topicOverride') or q.get('topic')) in aliases}
  n['questionIds']=[q['id'] for q in data['questions'] if q['id'] in ids and not q.get('annulled') and q.get('answer')!='Anulada']
  attempts=[last[qid] for qid in n['questionIds'] if qid in last];wrong=sum(not a.get('correct') or a.get('guessed') for a in attempts)
  n['metrics']={'attempted':len(attempts),'gaps':wrong,'accuracy':round(100*sum(a.get('correct',False) for a in attempts)/len(attempts)) if attempts else None}
  cursor=n;seen=set();weight=None
  while cursor and cursor['id'] not in seen:
   seen.add(cursor['id'])
   if cursor.get('weight_confirmed') and cursor.get('weight') is not None:weight=cursor['weight'];break
   cursor=lookup.get(cursor.get('parent_id'))
  n['confirmedWeight']=weight;n['priority']=(weight if weight is not None else 1)*(1+wrong/max(1,len(attempts))+(0.2 if not attempts else 0))
  # Only affect linked topics. A later secure answer clears the bonus.
  bonus=sum(gaps[qid] for qid in n['questionIds'] if qid in gaps and
            (qid not in last or not last[qid].get('correct') or last[qid].get('guessed')))
  n['priority']*=1+min(1,bonus/5)
 return nodes

def node(c,plan,nid,data):
 n=next((n for n in program(c,plan,data) if n['id']==nid),None)
 if not n:raise ValueError('Conteúdo não pertence ao plano selecionado.')
 return n

def settings(c,plan):
 row=c.execute('SELECT revision,json FROM trail_settings WHERE plan_id=?',(plan,)).fetchone()
 return {'revision':row[0] if row else 0,**(json.loads(row[1]) if row else {'weeklyMinutes':[60,60,60,60,60,90,0],'targetDate':(today()+datetime.timedelta(days=42)).isoformat(),'targetType':'personal','targetSource':'','blockMinutes':25,'effortPerTopic':60,'practiceMinutes':15})}

def item(c,iid,plan=None):
 row=c.execute('SELECT * FROM trail_items WHERE id=?',(iid,)).fetchone()
 if not row or plan and row['plan_id']!=plan:raise ValueError('Atividade não encontrada neste plano.')
 return dict(row)

def add_item(c,plan,n,kind,scheduled,minutes,source,note='',payload=None,due=None):
 if kind not in KINDS:raise ValueError('Tipo de atividade inválido.')
 scheduled=date(scheduled).isoformat();minutes=integer(minutes,1,240,'Duração');iid=str(uuid.uuid4())
 c.execute('INSERT OR IGNORE INTO trail_items(id,plan_id,node_id,content_id,title,kind,scheduled_date,due_date,status,estimated_minutes,source,note,payload) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',(iid,plan,n['id'],n['content_id'],n['title'],kind,scheduled,due or scheduled,'pending',minutes,source,cat.text(note,6000),store.encode(payload or {})))
 return c.execute('SELECT id FROM trail_items WHERE plan_id=? AND source=?',(plan,source)).fetchone()[0]

def sync_reviews(c,plan,nodes,data):
 aliases={}
 for n in nodes:
  for alias in [n['content_id'],n['meta'].get('legacyTopic')]:
   if alias:aliases.setdefault(alias,n)
 for r in data['reviews']:
  n=next((n for n in nodes if n['id']==r.get('trailNode')),None) if r.get('trailPlan')==plan else aliases.get(r['topic'])
  if not n or r.get('trailPlan') not in [None,plan]:continue
  source='legacy-review:'+r['id'];existing=c.execute('SELECT id,status FROM trail_items WHERE plan_id=? AND source=?',(plan,source)).fetchone()
  if r['done']:
   if existing and existing['status']!='done':c.execute("UPDATE trail_items SET status='done',completed_at=?,started_at=NULL WHERE id=?",(r.get('completed') or now().isoformat(),existing['id']))
  elif not existing:add_item(c,plan,n,'review',r['due'],10,source,payload={'reviewId':r['id']},due=r['due'])

def project_topic(data,n,plan):
 tid=n['meta'].get('legacyTopic') or n['content_id']
 if not any(t['id']==tid for t in data['topics']):data['topics'].append({'id':tid,'title':n['title'],'group':'Trilha de estudos','notes':'','status':'estudando','personal':True,'materialPaths':[m['path'] for m in n['materials'] if m.get('path')]})
 for topic in data['topics']:
  if topic['id']==tid and topic.get('status')=='pendente':topic['status']='estudando'
 return tid

def reviews(data,n,plan,source,days):
 tid=project_topic(data,n,plan)
 for offset in days:
  rid='trail-'+source+'-'+str(offset)
  if not any(r['id']==rid for r in data['reviews']):data['reviews'].append({'id':rid,'topic':tid,'due':(today()+datetime.timedelta(days=offset)).isoformat(),'done':False,'trailPlan':plan,'trailNode':n['id']})

def elapsed(row):
 seconds=row['elapsed_seconds']
 if row['status']=='running' and row['started_at']:seconds+=max(0,int((now()-datetime.datetime.fromisoformat(row['started_at'])).total_seconds()))
 return seconds

def dashboard(c,plan,data):
 nodes=program(c,plan,data)
 with c:sync_reviews(c,plan,nodes,data)
 rows=cat.rows(c,'SELECT * FROM trail_items WHERE plan_id=? ORDER BY scheduled_date,rowid',(plan,))
 for r in rows:r['meta']=json.loads(r.pop('payload'));r['elapsedSeconds']=elapsed(r)
 due=[r for r in rows if (r['status']=='running' or r['status']=='pending' and r['scheduled_date']<=today().isoformat())]
 aliases={v for n in nodes for v in [n['content_id'],n['meta'].get('legacyTopic')] if v}
 sessions=[s for s in data['sessions'] if s.get('trailPlan')==plan or not s.get('trailPlan') and s['topic'] in aliases]
 config=settings(c,plan)
 return {'plan':plan,'today':today().isoformat(),'settings':config,'nodes':nodes,'items':rows,'todayItems':due,'capacityMinutes':config['weeklyMinutes'][today().weekday()],'studiedMinutesToday':sum(s['minutes'] for s in sessions if s.get('date')==today().isoformat()),'completed':sum(r['status']=='done' for r in rows),'overdue':sum(r['scheduled_date']<today().isoformat() for r in due),'diagnostics':[{**json.loads(r['json']),'reviewed':bool(r['reviewed'])} for r in t_diagnostics(c,plan)],'videos':[{**r,'meta':json.loads(r['json'])} for r in cat.rows(c,'SELECT * FROM trail_videos WHERE plan_id=? ORDER BY rowid DESC',(plan,))]}

def operate(c,body,data,validate,backup):
 plan=body['plan'];action=body['action'];cat.require(c,'study_plans',plan);result={}
 with c:
  c.execute('BEGIN IMMEDIATE');data=state(c,data)
  if action=='add-task':
   n=node(c,plan,body.get('node'),data);iid=add_item(c,plan,n,body.get('kind','study'),body.get('date') or today().isoformat(),body.get('minutes',25),'manual:'+str(uuid.uuid4()),body.get('note',''));result={'item':iid}
  else:
   row=item(c,body.get('item'),plan);n=next((n for n in program(c,plan,data) if n['content_id']==row['content_id']),None)
   if not n:raise ValueError('O conteúdo foi retirado do programa; restaure o vínculo antes de registrar estudo.')
   if action=='start':
    if row['status']=='done':raise ValueError('Atividade já concluída.')
    if row['status']=='archived':raise ValueError('Atividade substituída pelo cronograma.')
    other=c.execute("SELECT id FROM trail_items WHERE status='running' AND id<>?",(row['id'],)).fetchone()
    if other:raise ValueError('Pause a atividade em andamento antes de iniciar outra, inclusive em outro plano.')
    if row['status']!='running':c.execute("UPDATE trail_items SET status='running',started_at=? WHERE id=?",(now().isoformat(),row['id']))
   elif action=='pause':
    if row['status']=='running':c.execute("UPDATE trail_items SET status='pending',elapsed_seconds=?,started_at=NULL WHERE id=?",(elapsed(row),row['id']))
   elif action=='complete':
    if row['status']=='done':return {'alreadyCompleted':True}
    if row['status']=='archived':raise ValueError('Atividade substituída pelo cronograma.')
    minutes=integer(body.get('actualMinutes',max(1,round(elapsed(row)/60))),1,1440,'Tempo estudado');payload=json.loads(row['payload'])
    if row['kind']=='review':
     recall=cat.text(body.get('recall'),6000);rating=body.get('rating')
     if len(recall)<3 or rating not in ['good','partial','forgot']:raise ValueError('Registre sua lembrança e avalie a revisão antes de concluir.')
     payload.update(recall=recall,rating=rating)
     for r in data['reviews']:
      if r['id']==payload.get('reviewId'):r.update(done=True,completed=today().isoformat(),rating=rating)
     reviews(data,n,plan,row['id'],[{'good':7,'partial':3,'forgot':1}[rating]])
    elif row['kind'] in ['study','video']:reviews(data,n,plan,row['id'],[1,3,7])
    tid=project_topic(data,n,plan);sid='trail-session-'+row['id']
    if not any(s['id']==sid for s in data['sessions']):data['sessions'].append({'id':sid,'topic':tid,'minutes':minutes,'date':today().isoformat(),'notes':cat.text(body.get('note'),6000),'trailPlan':plan,'trailItem':row['id']})
    c.execute("UPDATE trail_items SET status='done',actual_minutes=?,elapsed_seconds=?,started_at=NULL,completed_at=?,note=?,payload=? WHERE id=?",(minutes,elapsed(row),now().isoformat(),cat.text(body.get('note'),6000),store.encode(payload),row['id']))
    result['state']=save_state(c,data,validate,backup)
   else:raise ValueError('Ação de atividade inválida.')
 return result

def t_diagnostics(c,plan):
 return cat.rows(c,'SELECT json,reviewed FROM trail_diagnostics WHERE plan_id=? ORDER BY rowid DESC LIMIT 100',(plan,))
