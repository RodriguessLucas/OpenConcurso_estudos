"""Agenda por capacidade, com prévia, revisão e proteção contra propostas obsoletas."""
import datetime,hashlib,json,uuid,urllib.parse
import trail_service as t

def config(b):
 weekly=b.get('weeklyMinutes')
 if not isinstance(weekly,list) or len(weekly)!=7:raise ValueError('Informe os sete dias da semana.')
 weekly=[t.integer(x,0,480,'Disponibilidade diária') for x in weekly]
 target=t.date(b.get('targetDate'))
 if not t.today()<=target<=t.today()+datetime.timedelta(days=365):raise ValueError('Escolha uma data entre hoje e os próximos 365 dias.')
 typ=b.get('targetType','personal');source=t.cat.text(b.get('targetSource'),1500)
 if typ not in ['personal','exam']:raise ValueError('Tipo de data inválido.')
 if typ=='exam':
  url=urllib.parse.urlsplit(source)
  if url.scheme!='https' or not url.hostname or url.username or url.password:raise ValueError('Informe o link HTTPS da fonte da data da prova. Confira a data no edital.')
 return {'weeklyMinutes':weekly,'targetDate':target.isoformat(),'targetType':typ,'targetSource':source,'blockMinutes':t.integer(b.get('blockMinutes',25),5,120,'Bloco de estudo'),'effortPerTopic':t.integer(b.get('effortPerTopic',60),10,1440,'Esforço por tópico'),'practiceMinutes':t.integer(b.get('practiceMinutes',15),0,60,'Prática por tópico')}

def fingerprint(c,plan,data):
 payload={'nodes':t.program(c,plan,data),'settings':t.settings(c,plan),'items':t.cat.rows(c,'SELECT * FROM trail_items WHERE plan_id=? ORDER BY id',(plan,)),'attempts':data['attempts'],'sessions':data['sessions'],'reviews':data['reviews']}
 return hashlib.sha256(t.store.encode(payload).encode()).hexdigest()

def preview(c,b,data):
 plan=b['plan'];cfg=config(b);nodes=t.program(c,plan,data)
 if not nodes:raise ValueError('Cadastre conteúdos no programa antes de montar a trilha.')
 with c:t.sync_reviews(c,plan,nodes,data)
 existing=t.cat.rows(c,'SELECT * FROM trail_items WHERE plan_id=? ORDER BY scheduled_date,rowid',(plan,));byid={n['id']:n for n in nodes};parents={n['parent_id'] for n in nodes}
 leaves=[n for n in nodes if n['id'] not in parents and n['kind']!='discipline']
 if not leaves:leaves=[n for n in nodes if n['id'] not in parents]
 aliases={v for n in nodes for v in [n['content_id'],n['meta'].get('legacyTopic')] if v}
 legacy_sessions=[s for s in data['sessions'] if not s.get('trailItem') and (s.get('trailPlan')==plan or not s.get('trailPlan') and s['topic'] in aliases)]
 days=[];cursor=t.today();target=t.date(cfg['targetDate'])
 while cursor<=target:
  ds=cursor.isoformat();reserved=sum(r['estimated_minutes'] if r['status']=='running' else r.get('actual_minutes') or r['estimated_minutes'] for r in existing if r['scheduled_date']==ds and (r['status'] in ['running','done'] or r['status']=='pending' and (r['source'].startswith('manual:') or r['elapsed_seconds']>0)))
  reserved+=sum(s['minutes'] for s in legacy_sessions if s.get('date')==ds)
  capacity=cfg['weeklyMinutes'][cursor.weekday()];days.append({'date':ds,'capacity':capacity,'reserved':reserved,'remaining':max(0,capacity-reserved),'items':[]});cursor+=datetime.timedelta(days=1)
 proposed=[];unscheduled=[]
 def allocate(n,kind,minutes,source=None,due=None):
  remaining=minutes
  for d in days:
   if due and d['date']<due:continue
   while remaining and d['remaining']:
    take=min(remaining,cfg['blockMinutes'],d['remaining'])
    task={'node':n['id'],'title':n['title'],'kind':kind,'minutes':take,'date':d['date'],'existing':source,'due':due,'priority':round(n['priority'],2),'weightConfirmed':n['confirmedWeight'] is not None}
    if source:
     # Existing review/manual task must remain a single activity, not be duplicated.
     if d['remaining']<remaining:break
     take=remaining;task['minutes']=take
    d['remaining']-=take;remaining-=take;d['items'].append(task);proposed.append(task)
   if not remaining:break
  if remaining:unscheduled.append({'node':n['id'],'title':n['title'],'kind':kind,'minutes':remaining,'existing':source})
 # Reviews retain their original due dates; overdue ones may be placed today.
 for r in existing:
  if r['status']=='pending' and not r['elapsed_seconds'] and r['kind']=='review' and r['scheduled_date']<=target.isoformat() and r['node_id'] in byid:allocate(byid[r['node_id']],'review',r['estimated_minutes'],r['id'],r['due_date'])
 # Round-robin blocks, priority order: every topic gets a turn before the next round.
 queue=[]
 for n in sorted(leaves,key=lambda n:-n['priority']):
  finished=sum(r.get('actual_minutes') or r['estimated_minutes'] for r in existing if r['content_id']==n['content_id'] and r['status'] in ['done','running'] and r['kind'] in ['study','video'])
  reserved=sum(r['estimated_minutes'] for r in existing if r['content_id']==n['content_id'] and r['status']=='pending' and (r['source'].startswith('manual:') or r['elapsed_seconds']>0) and r['kind'] in ['study','video'])
  queue.append([n,max(0,cfg['effortPerTopic']-finished-reserved)])
 while any(x[1]>0 for x in queue):
  for entry in queue:
   if entry[1]>0:
    take=min(entry[1],cfg['blockMinutes']);allocate(entry[0],'study',take);entry[1]-=take
 for n in sorted(leaves,key=lambda n:-n['priority']):
  if n['questionIds'] and cfg['practiceMinutes']:
   done=sum(r.get('actual_minutes') or r['estimated_minutes'] for r in existing if r['content_id']==n['content_id'] and r['status'] in ['done','running'] and r['kind']=='questions')
   if done<cfg['practiceMinutes']:allocate(n,'questions',cfg['practiceMinutes']-done)
 result={'id':str(uuid.uuid4()),'plan':plan,'settings':cfg,'days':days,'items':proposed,'unscheduled':unscheduled,'replaced':sum(r['status']=='pending' and not r['elapsed_seconds'] and r['source'].startswith('calendar:') for r in existing),'summary':{'plannedMinutes':sum(x['minutes'] for x in proposed),'missingMinutes':sum(x['minutes'] for x in unscheduled),'overCapacityDays':sum(d['reserved']>d['capacity'] for d in days)},'notice':'Pesos só são usados quando confirmados no programa. Sem peso confirmado, os tópicos têm peso 1. Prioridade considera os últimos erros/chutes, não probabilidade de cair na prova. Esforço por tópico é uma estimativa editável. Datas de prova são informadas e conferidas por você.'}
 with c:c.execute('INSERT INTO trail_proposals VALUES(?,?,?,?,?,NULL)',(result['id'],plan,t.settings(c,plan)['revision'],fingerprint(c,plan,data),t.store.encode(result)))
 return {'proposal':result}

def apply(c,b,data):
 if b.get('reviewed') is not True:raise ValueError('Confira a prévia e confirme antes de aplicar.')
 with c:
  c.execute('BEGIN IMMEDIATE');data=t.state(c,data);row=c.execute('SELECT * FROM trail_proposals WHERE id=? AND plan_id=?',(b.get('proposal'),b['plan'])).fetchone()
  if not row:raise ValueError('Prévia não encontrada.')
  if row['applied_at']:return {'alreadyApplied':True}
  if row['fingerprint']!=fingerprint(c,b['plan'],data):raise ValueError('Seu progresso ou programa mudou. Gere uma nova prévia antes de aplicar.')
  p=json.loads(row['json']);cfg=p['settings'];revision=row['base_revision']+1
  c.execute('INSERT INTO trail_settings VALUES(?,?,?) ON CONFLICT(plan_id) DO UPDATE SET revision=excluded.revision,json=excluded.json',(b['plan'],revision,t.store.encode(cfg)))
  c.execute("UPDATE trail_items SET status='archived' WHERE plan_id=? AND status='pending' AND elapsed_seconds=0 AND source LIKE 'calendar:%'",(b['plan'],))
  nodes={n['id']:n for n in t.program(c,b['plan'],data)}
  for index,x in enumerate(p['items']):
   if x['existing']:c.execute("UPDATE trail_items SET scheduled_date=? WHERE id=? AND plan_id=? AND status='pending'",(x['date'],x['existing'],b['plan']))
   else:t.add_item(c,b['plan'],nodes[x['node']],x['kind'],x['date'],x['minutes'],'calendar:'+p['id']+':'+str(index),due=x.get('due'))
  c.execute('UPDATE trail_proposals SET applied_at=? WHERE id=?',(t.now().isoformat(),p['id']))
 return {'applied':len(p['items']),'missingMinutes':p['summary']['missingMinutes']}
