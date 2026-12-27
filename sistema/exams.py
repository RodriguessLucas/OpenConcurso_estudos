"""Regras de simulado executadas no servidor, com relógio e correção persistentes."""
import time,uuid,copy
from datetime import date,timedelta,datetime,timezone
def local_date():return datetime.now(timezone(timedelta(hours=-3))).date()
CHOICES=['A','B','C','D','E','Certo','Errado']
def now_ms():return int(time.time()*1000)
def grade(exam):
 correct=wrong=blank=0
 for q in exam['questions']:
  a=exam['answers'].get(q['id'])
  if a is None:blank+=1
  elif a==q['answer']:correct+=1
  else:wrong+=1
 total=len(exam['questions']);result=dict(correct=correct,wrong=wrong,blank=blank,total=total,points=correct-wrong if exam['scoreMode']=='penalty' else correct,maxPoints=total,accuracy=round(correct/total*100,1) if total else 0)
 if 'bnb' in exam:result.update(bnb_score(exam))
 return result
def finish(state,exam,now=None,reason='manual'):
 if exam['status']=='completed':return
 now=now if now is not None else now_ms();exam.update(status='completed',finishedAt=min(now,exam['deadlineAt']),reason=reason,result=grade(exam))
 existing={a['id'] for a in state['attempts']}
 for q in exam['questions']:
  answer=exam['answers'].get(q['id']);aid=exam['id']+'-'+q['id']
  if answer is None or aid in existing:continue
  correct=answer==q['answer'];state['attempts'].append(dict(id=aid,question=q['id'],correct=correct,guessed=q['id'] in exam['guessed'],kind='Simulado',note='',date=local_date().isoformat(),exam=exam['id'],selected=answer))
  if not correct or q['id'] in exam['guessed']:
   due=(local_date()+timedelta(days=1)).isoformat()
   if not any(r['topic']==q['topic'] and r['due']==due and not r['done'] for r in state['reviews']):state['reviews'].append(dict(id=str(uuid.uuid4()),topic=q['topic'],due=due,done=False))
def expire(state,now=None):
 now=now if now is not None else now_ms();changed=False
 for exam in state['exams']:
  if exam['status']=='active' and now>=exam['deadlineAt']:finish(state,exam,now,'time');changed=True
 return changed
def action(state,body,now=None):
 now=now if now is not None else now_ms();expire(state,now);kind=body.get('action')
 if kind=='start':
  if any(x['status']=='active' for x in state['exams']):raise ValueError('Finalize o simulado em andamento antes de iniciar outro.')
  ids=body.get('ids');minutes=body.get('minutes');mode=body.get('scoreMode','simple')
  if not isinstance(ids,list) or not 1<=len(ids)<=200 or len(set(ids))!=len(ids):raise ValueError('Selecione entre 1 e 200 questões únicas.')
  if not isinstance(minutes,int) or not 1<=minutes<=600:raise ValueError('Duração entre 1 e 600 minutos.')
  lookup={q['id']:q for q in state['questions']};qs=[]
  for qid in ids:
   q=lookup.get(qid)
   if not q or q.get('annulled') or q.get('answer') not in CHOICES:raise ValueError('Questão inexistente, anulada ou sem gabarito.')
   qs.append(copy.deepcopy(q))
  if mode not in ['simple','penalty'] or mode=='penalty' and any(q['answer'] not in ['Certo','Errado'] for q in qs):raise ValueError('Correção com penalidade exige apenas itens Certo/Errado.')
  exam=dict(id=str(uuid.uuid4()),title=str(body.get('title') or 'Simulado de TI')[:150],questions=qs,answers={},flagged=[],guessed=[],index=0,scoreMode=mode,startedAt=now,deadlineAt=now+minutes*60000,status='active')
  if 'bnb' in body:
   exam['bnb']=body['bnb']
   bnb_score(exam)
   if 'importAnswers' in body:
    if exam['bnb']['code']!='D':raise ValueError('Importação apenas para diagnóstico.')
    exam.update(answers=body['importAnswers'],guessed=body.get('importGuessed',[]))
    validate(exam)
    if len(exam['answers'])!=27 or any(a not in CHOICES[:5] for a in exam['answers'].values()):raise ValueError('Diagnóstico incompleto.')
    if any(e.get('bnb',{}).get('code')=='D' and e['answers']==exam['answers'] for e in state['exams']):raise ValueError('Estas respostas já estão registradas.')
    finish(state,exam,now,'import')
  state['exams'].append(exam);return exam['id']
 exam=next((e for e in state['exams'] if e['id']==body.get('id')),None)
 if not exam:raise ValueError('Simulado não encontrado.')
 if exam['status']=='completed':return exam['id']
 if kind=='finish':finish(state,exam,now);return exam['id']
 if kind=='answer':
  qid=body.get('question');q=next((q for q in exam['questions'] if q['id']==qid),None);choice=body.get('choice')
  if not q:raise ValueError('Questão não pertence ao simulado.')
  allowed=['Certo','Errado'] if q['answer'] in ['Certo','Errado'] else ['A','B','C','D','E']
  if choice is not None and choice not in allowed:raise ValueError('Alternativa inválida.')
  if choice is None:exam['answers'].pop(qid,None)
  else:exam['answers'][qid]=choice
 elif kind in ['flag','guess']:
  qid=body.get('question')
  if qid not in {q['id'] for q in exam['questions']}:raise ValueError('Questão inválida.')
  key='flagged' if kind=='flag' else 'guessed'
  if qid in exam[key]:exam[key].remove(qid)
  else:exam[key].append(qid)
 elif kind=='navigate':
  index=body.get('index')
  if not isinstance(index,int) or not 0<=index<len(exam['questions']):raise ValueError('Posição inválida.')
  exam['index']=index
 else:raise ValueError('Ação inválida.')
 return exam['id']
def validate(exam):
 if exam.get('status') not in ['active','completed'] or exam.get('scoreMode') not in ['simple','penalty']:raise ValueError('Simulado inválido.')
 if not isinstance(exam.get('questions'),list) or not 1<=len(exam['questions'])<=200:raise ValueError('Questões do simulado inválidas.')
 if not isinstance(exam.get('answers'),dict) or not all(isinstance(exam.get(k),list) for k in ['flagged','guessed']):raise ValueError('Respostas do simulado inválidas.')
 ids={q.get('id') for q in exam['questions']}
 if len(ids)!=len(exam['questions']) or not set(exam['answers']).issubset(ids):raise ValueError('Questões duplicadas ou respostas desconhecidas.')
 for q in exam['questions']:
  if q.get('answer') not in CHOICES or not isinstance(q.get('prompt'),str):raise ValueError('Questão do simulado inválida.')
  a=exam['answers'].get(q['id']);allowed=['Certo','Errado'] if q['answer'] in ['Certo','Errado'] else ['A','B','C','D','E']
  if a is not None and a not in allowed:raise ValueError('Resposta inválida.')
 if not all(isinstance(exam.get(k),int) for k in ['startedAt','deadlineAt','index']) or not exam['startedAt']<exam['deadlineAt'] or not 0<=exam['index']<len(exam['questions']):raise ValueError('Relógio ou posição inválidos.')
 if 'bnb' in exam and exam['status']=='active':bnb_score(exam)
 if exam['status']=='completed':exam['result']=grade(exam)

# Cenários de treino. A configuração faz parte do snapshot da tentativa.
def bnb_area(q):
 import re
 match=re.fullmatch(r't(\d+)',q.get('topic',''))
 n=int(match[1]) if match else 0
 return 0 if 1<=n<=6 else 1 if 7<=n<=10 else 2 if 11<=n<=42 else 3

def bnb_score(exam):
 cfg=exam['bnb']
 if not isinstance(cfg,dict) or cfg.get('code') not in ('A','B','C','D'):
  raise ValueError('Cenário inválido.')
 size=4 if cfg['code']=='D' else 3
 for field,lo,hi in [('weights',0.1,10),('minimum',0,100)]:
  values=cfg.get(field)
  if not isinstance(values,list) or len(values)!=size or any(type(x) not in (int,float) or not lo<=x<=hi for x in values):
   raise ValueError('Pesos ou metas inválidos.')
 rows=[dict(total=0,correct=0,safe=0) for _ in range(size)]
 for q in exam['questions']:
  area=bnb_area(q)
  if area>=size or q['answer'] not in 'ABCDE':raise ValueError('Questão fora do perfil de treino.')
  row=rows[area];row['total']+=1
  if exam['answers'].get(q['id'])==q['answer']:
   row['correct']+=1
   row['safe']+=int(q['id'] not in exam.get('guessed',[]))
 expected={'A':[15,15,40],'B':[15,15,40],'C':[10,10,40],'D':[3,3,18,3]}
 if [r['total'] for r in rows]!=expected[cfg['code']]:raise ValueError('Distribuição incompatível com o cenário.')
 for r,w,m in zip(rows,cfg['weights'],cfg['minimum']):
  r.update(points=round(r['correct']*w,3),lost=round((r['total']-r['correct'])*w,3),met=r['correct']*100>=m*r['total'])
 points=round(sum(r['points'] for r in rows),3)
 maximum=round(sum(r['total']*w for r,w in zip(rows,cfg['weights'])),3)
 return dict(areas=rows,points=points,maxPoints=maximum,weighted=round(100*points/maximum,1))
