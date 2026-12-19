"""Diagnóstico local de evidências de estudo; não certifica exatidão pedagógica."""
import collections,datetime,hashlib,json,re,uuid
import acervo,catalog_service
RUBRIC='BNB TI · evidências v1'
CRITERIA={
 'topic':[('alignment','Vínculo ao item do edital',True),('depth','Profundidade e detalhes do item',True)],
 'material':[('technical','Precisão técnica e limites',True),('alignment','Aderência ao conteúdo do edital',True),('didactic','Explicações e exemplos verificáveis',False),('sources','Fontes, edições e atualização',True),('organization','Sequência e conexões didáticas',False)],
 'question':[('technical','Correção técnica',True),('unique','Gabarito único resolvido à parte',True),('context','Contexto e premissas suficientes',True),('distractors','Distratores plausíveis e distintos',False),('rationale','Comentários de todas as alternativas',False),('alignment','Aderência ao item do edital',True),('style','Comparação com exemplos Cesgranrio',False)]}
STATUSES={'pass','partial','fail','unknown'}
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def clean(value,limit=300):return value.strip()[:limit] if isinstance(value,str) else ''
def has_table(c):return bool(c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='study_quality_reviews'").fetchone())
def latest(c,plan):
 result={}
 if has_table(c):
  for r in c.execute('SELECT target,version,payload FROM study_quality_reviews WHERE plan=? ORDER BY version',(plan,)):
   result[r['target']]={**json.loads(r['payload']),'version':r['version']}
 return result
def file_info(root,m):
 try:
  p=acervo.resolve(root,m.get('path',''))
  if not p.is_file():return None
  h=hashlib.sha256()
  with p.open('rb') as f:
   for chunk in iter(lambda:f.read(65536),b''):h.update(chunk)
  return h.hexdigest()
 except (ValueError,OSError):return None

def inventory(root,c,plan,data,library):
 listing=catalog_service.listing(c);plans=[p for p in listing['contests'] if re.search(r'\bbnb\b|nordeste',p['name']+' '+p['institute'],re.I)]
 if not plan:
  baseline=[p for p in plans if '2022' in (p['name']+' '+(p.get('source') or ''))]
  candidates=baseline or plans
  plan=next((p['plan_id'] for p in candidates if p['plan_id']==listing['activePlan']),candidates[0]['plan_id'] if candidates else '')
 selected=next((p for p in plans if p['plan_id']==plan),None)
 if not selected:
  if plan:raise ValueError('Selecione um perfil BNB cadastrado.')
  return plans,None,[]
 details=catalog_service.details(c,plan);program=details['program'];parents={n['parent_id'] for n in program};leaves=[n for n in program if n['id'] not in parents];materials={m['path']:m for m in library if m.get('path')};questions={q['id']:q for q in data['questions']};items=[];mids=set();qids=set()
 context=digest([{k:selected.get(k) for k in ['id','edition_id','profile_id','year','source','role']},[(n['id'],n['title'],n['meta']) for n in leaves]])
 node_by_id={n['id']:n for n in program}
 for n in leaves:
  ancestor=n
  while ancestor['parent_id'] in node_by_id:ancestor=node_by_id[ancestor['parent_id']]
  linked_m=[m['path'] for m in n['materials'] if m['path'] in materials];linked_q=[qid for qid in n['questionIds'] if qid in questions];mids.update(linked_m);qids.update(linked_q)
  items.append(dict(id='topic:'+n['id'],kind='topic',title=n['title'],area=ancestor['title'],fingerprint=digest([context,n['title'],n['meta'],sorted(linked_m),sorted(linked_q)]),issues=([] if linked_m else ['Sem material vinculado'])+([] if linked_q else ['Sem questões vinculadas']),materialPaths=linked_m,questionIds=linked_q))
 file_hashes={}
 for path in sorted(mids):
  m=materials[path];sha=file_info(root,m);file_hashes[path]=sha;items.append(dict(id='material:'+path,kind='material',title=m['title'],path=path,href='/'+path if sha else '',fingerprint=digest([context,path,m['title'],sha]),issues=[] if sha else ['Arquivo local não disponível'],conversion=(m.get('conversion') or {}).get('status',''),questionIds=[]))
 duplicates=collections.Counter(re.sub(r'\W+','',clean(q.get('prompt'),50000).casefold()) for q in questions.values())
 for qid in sorted(qids):
  q=questions[qid]
  if q.get('official'):continue
  opts=q.get('options');ce=q.get('type')=='ce' or q.get('answer') in ['Certo','Errado'];keys=['Certo','Errado'] if ce else list('ABCDE');issues=[]
  if not ce and (not isinstance(opts,dict) or set(opts)!=set(keys) or any(not clean(v,10000) for v in opts.values())):issues.append('Alternativas A–E incompletas')
  if q.get('answer') not in keys:issues.append('Gabarito não corresponde ao formato')
  if isinstance(opts,dict) and len({clean(v,10000).casefold() for v in opts.values()})!=len(opts):issues.append('Alternativas textualmente repetidas')
  if not clean(q.get('explanation'),20000):issues.append('Sem explicação textual')
  rationale=q.get('rationale');explanation=q.get('explanation','');comments=isinstance(rationale,dict) and all(clean(rationale.get(k),12000) for k in keys)
  comments=comments or all(re.search(r'(?:^|\n)\s*'+re.escape(k)+r'[):.]',explanation) for k in keys)
  if not comments:issues.append('Comentários de todas as alternativas não identificados')
  if q.get('requiresOriginal'):issues.append('Depende de original: conferir figuras e contexto')
  if duplicates[re.sub(r'\W+','',q['prompt'].casefold())]>1:issues.append('Enunciado repetido no acervo: conferir duplicidade')
  if q.get('annulled'):issues.append('Marcada como anulada')
  fields={k:q.get(k) for k in ['prompt','context','options','answer','explanation','rationale','references','images','optionImages','requiresOriginal','topic','topicOverride','subject','pdf','pdfPages']}
  ai=q.get('qualityReview');ai=ai if isinstance(ai,dict) else {};assessment=ai.get('assessment');assessment=assessment if isinstance(assessment,dict) else {}
  items.append(dict(id='question:'+qid,kind='question',title=q['prompt'][:220],questionIds=[qid],fingerprint=digest([context,fields,file_hashes.get(str(q.get('pdf','')).lstrip('/'))]),issues=issues,aiAssessment=bool(assessment),aiVerdict=assessment.get('verdict'),questionId=qid))
 fingerprints={i['id']:i['fingerprint'] for i in items}
 for i in items:
  if i['kind']=='topic':i['fingerprint']=digest([i['fingerprint'],[fingerprints.get('material:'+p) for p in i['materialPaths']],[fingerprints.get('question:'+qid) for qid in i['questionIds']]])
 return plans,selected,items

def report(root,c,body,data,library):
 plans,selected,items=inventory(root,c,body.get('plan',''),data,library);reviews=latest(c,selected['plan_id']) if selected else {};counts=collections.Counter();passed=partial=failed=unknown=critical=stale=reviewed=0
 for item in items:
  saved=reviews.get(item['id']);valid=bool(saved and saved['fingerprint']==item['fingerprint'] and saved.get('rubric')==RUBRIC);item['review']=saved;item['reviewState']='current' if valid else 'stale' if saved else 'pending'
  checks=saved['checks'] if valid else {};stale+=bool(saved and not valid);reviewed+=valid
  for key,title,essential in CRITERIA[item['kind']]:
   status=checks.get(key,{}).get('status','unknown');counts[status]+=1
   critical+=essential and status=='fail'
  item['criticalFailure']=valid and any(essential and checks.get(key,{}).get('status')=='fail' for key,_,essential in CRITERIA[item['kind']])
  item['reviewComplete']=valid and all(checks.get(key,{}).get('status')=='pass' for key,_,_ in CRITERIA[item['kind']])
 topics=[x for x in items if x['kind']=='topic'];own=[x for x in items if x['kind']=='question'];mats=[x for x in items if x['kind']=='material']
 summary=dict(topics=len(topics),materials=len(mats),ownQuestions=len(own),topicsWithMaterials=sum(bool(x['materialPaths']) for x in topics),topicsWithQuestions=sum(bool(x['questionIds']) for x in topics),targetsWithReview=reviewed,targets=len(items),staleReviews=stale,criticalFailures=critical,criteria=dict(counts),structuralAlerts=sum(bool(x['issues']) for x in items),questionsWithoutStructuralAlerts=sum(not x['issues'] for x in own),aiAssessments=sum(x['aiAssessment'] for x in own),topicsFullyReviewed=sum(x['reviewComplete'] and bool(x['materialPaths']) and bool(x['questionIds']) for x in topics))
 areas=[]
 for name in dict.fromkeys(x['area'] for x in topics):
  rows=[x for x in topics if x['area']==name];areas.append(dict(title=name,topics=len(rows),withMaterial=sum(bool(x['materialPaths']) for x in rows),withQuestions=sum(bool(x['questionIds']) for x in rows),reviewed=sum(x['reviewComplete'] for x in rows)))
 return dict(areas=areas,rubric=RUBRIC,generatedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),baseline='BNB TI 2022 · conferir o programa cadastrado contra o edital oficial',source='https://cdn.cebraspe.org.br/concursos/banco_do_nordeste_22/arquivos/ED_1_2022_BNB_ABERTURA.PDF#page=27',notice='Vínculo não comprova profundidade. Integridade estrutural não comprova correção técnica. Revisões são declarações humanas com evidências, não certificação independente. O denominador é o programa cadastrado, que pode agrupar ou omitir detalhes do edital. Revisões editoriais anteriores não são aprovadas automaticamente nesta rubrica. Não há previsão de banca futura.',plans=[{k:p[k] for k in ['plan_id','name','role','year']} for p in plans],selected=selected['plan_id'] if selected else '',summary=summary,criteria={kind:[dict(id=k,title=t,critical=crit) for k,t,crit in rows] for kind,rows in CRITERIA.items()},items=items)

def save(root,c,body,data,library):
 plans,selected,items=inventory(root,c,body.get('plan',''),data,library)
 if not selected:raise ValueError('Selecione o perfil BNB.')
 item=next((x for x in items if x['id']==body.get('target')),None)
 if not item:raise ValueError('Item fora do perfil escolhido.')
 if body.get('fingerprint')!=item['fingerprint']:raise ValueError('O item mudou. Atualize o diagnóstico antes de revisar.')
 reviewer=clean(body.get('reviewer'),120);checks=body.get('checks');allowed=CRITERIA[item['kind']]
 if body.get('confirmed') is not True or len(reviewer)<2 or not isinstance(checks,dict) or set(checks)!={x[0] for x in allowed}:raise ValueError('Identifique o revisor, confira os critérios e confirme a revisão.')
 normalized={}
 for key,_,_ in allowed:
  row=checks[key]
  if not isinstance(row,dict) or row.get('status') not in STATUSES:raise ValueError('Situação de critério inválida.')
  evidence=clean(row.get('evidence'),2500)
  if row['status']!='unknown' and len(evidence)<12:raise ValueError('Informe evidência por critério: fonte, página, trecho ou teste conferido.')
  normalized[key]=dict(status=row['status'],evidence=evidence)
 if all(x['status']=='unknown' for x in normalized.values()):raise ValueError('Confira ao menos um critério com evidência.')
 plan=selected['plan_id'];payload=dict(fingerprint=item['fingerprint'],rubric=RUBRIC,reviewer=reviewer,checks=normalized,createdAt=datetime.datetime.now(datetime.timezone.utc).isoformat())
 with c:
  c.execute('CREATE TABLE IF NOT EXISTS study_quality_reviews(id TEXT PRIMARY KEY,plan TEXT NOT NULL,target TEXT NOT NULL,version INTEGER NOT NULL,payload TEXT NOT NULL,UNIQUE(plan,target,version))')
  c.execute('BEGIN IMMEDIATE')
  old=latest(c,plan).get(item['id']);version=old['version'] if old else 0
  if body.get('reviewVersion',0)!=version:raise ValueError('Outra revisão foi salva. Atualize o diagnóstico.')
  c.execute('INSERT INTO study_quality_reviews VALUES(?,?,?,?,?)',(str(uuid.uuid4()),plan,item['id'],version+1,json.dumps(payload,ensure_ascii=False)))
 return dict(saved=True,version=version+1)

def handle(root,c,body,data,library):
 if body.get('action')=='quality-report':return report(root,c,body,data,library)
 if body.get('action')=='quality-save':return save(root,c,body,data,library)
 raise ValueError('Ação de qualidade inválida.')
