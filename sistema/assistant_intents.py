"""Planos limitados para ações do chat; execução lê apenas dados do aplicativo."""
import collections,datetime,json,re,random,unicodedata,uuid

def norm(v):return ''.join(c for c in unicodedata.normalize('NFD',str(v).lower()) if unicodedata.category(c)!='Mn')
WORDS={'um':1,'uma':1,'dois':2,'duas':2,'tres':3,'quatro':4,'cinco':5,'seis':6,'sete':7,'oito':8,'nove':9,'dez':10,'vinte':20,'trinta':30,'quarenta':40,'cinquenta':50}
NUMBER=r'(\d+|'+ '|'.join(WORDS)+r')'
NAV={'workspace','reviews','errors','ingest','settings','reports','trail','history','library','exams','questions'}
def today():return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).date()
def number(token):return int(token) if token.isdigit() else WORDS.get(token)
def subject(q,data):
 topic=next((t for t in data.get('topics',[]) if t['id']==(q.get('topicOverride') or q.get('topic'))),{})
 return q.get('subject') or topic.get('group') or q.get('analysisClassification',{}).get('subject') or 'Sem classificação'

def parse(text,data):
 s=norm(text);kind=None
 if re.search(r'\b(expli\w*|justifi\w*|classifi\w*)\b',s) and not re.search(r'estatistic|desempenho|eficiencia|evolucao',s):return None
 if re.search(r'\b(estatistic\w*|desempenho|eficiencia|evolucao|rendimento)\b|taxa de acerto|quantas.*(?:acertei|errei)|quanto.*estudei|como (?:eu )?(?:estou|to|vou|tenho ido)',s):kind='stats'
 if 'simulado' in s and re.search(r'cri|mont|prepar|quero|gostaria|preciso|faca|fazer|gere|gerar',s) and not re.search(r'resultado|estatistic|desempenho',s):kind='exam'
 new=re.search(r'\b(?:ger(?:e|ar|asse|ando)|cri(?:e|ar|asse|ando)|elabor\w*|produz\w*)\b',s) and re.search(r'quest(?:oes|ao)',s) and kind!='exam'
 if new and not re.search(r'\b(selecion\w*|busc\w*|separ\w*)\b',s):kind='generate'
 if not kind and re.search(r'quest(?:oes|ao)|\bitens\b',s) and re.search(r'selecion|separ|busc|encontr|mostr|trag|escolh|quero|preciso|trein|pratic',s):kind='select'
 if not kind:return None
 p={'type':kind,'count':20 if kind=='exam' else 3 if kind=='generate' else 5,'filters':{},'query':''}
 match=re.search(NUMBER+r'\s*(?:questoes|questao|itens)',s)
 if match:p['count']=number(match[1])
 each=re.search(NUMBER+r'\s*(?:questoes|questao|itens)?\s*(?:de|por|em)\s+cada\s+(?:area|disciplina|assunto)',s)
 if not each:each=re.search(NUMBER+r'\s*(?:questoes|questao|itens)?\s*por\s+(?:area|disciplina|assunto)',s)
 if each:p['perArea']=number(each[1])
 f=p['filters']
 if re.search(r'\bbnb\b|banco\s+(?:do\s+)?nordeste',s):f['institute']='BNB'
 else:
  for org in sorted({str(q.get('institute','')) for q in data['questions']} - {''},key=len,reverse=True):
   if re.search(r'(?<!\w)'+re.escape(norm(org))+r'(?!\w)',s):f['institute']=org;break
 for board in ['Cebraspe','Cesgranrio','FGV','FCC']:
  if norm(board) in s:f['board']=board
 if re.search(r'\bdesenvolvimento\b',s):f['role']='Desenvolvimento'
 elif 'infraestrutura' in s and re.search(r'cargo|area de|perfil',s):f['role']='Infraestrutura'
 year=re.search(r'\b(?:prova de |ano de |edicao de |em )(20\d{2})\b',s)
 if year:f['year']=year[1]
 if 'oficia' in s or kind=='exam':f['origin']='official'
 if re.search(r'meus erros|minhas erradas|que errei',s):f['status']='wrong'
 elif 'nao respondid' in s:f['status']='new'
 elif 'favorit' in s:f['status']='favorite'
 topic=re.search(r'\bsobre\s+(.+?)(?=[.!?;]|\s+(?:por favor|pf|com quest|basead|usando|nos ultimos|nas ultimas)|$)',s)
 if topic and not re.search(r'^(mim|min|meu|nos|os dados)',topic[1]):p['query']=re.split(r'\s+(?:para (?:estudar|treinar|praticar|o cargo|concurso)|da banca|do orgao|com duracao|com \d+ minutos)',topic[1])[0].strip()
 # Without an explicit subject, use only a known short technology name, never the whole request.
 if not p['query']:
  for name in ['SQL','DevOps','Python','Java','JavaScript','Docker','Linux','Redes','Português','Inglês']:
   if re.search(r'\b'+re.escape(norm(name))+r'\b',s):p['query']=name;break
 if kind=='exam':
  minutes=re.search(r'\b(\d+)\s*(?:minutos|min)\b',s);p['minutes']=int(minutes[1]) if minutes else 60
  if re.search(r'\bpenalidade\b|errada.*anula|erro.*anula',s):p['scoreMode']='penalty'
 if kind=='generate':
  p['useErrors']=bool(re.search(r'erros|errei|chutes',s));p['difficulty']='Difícil' if 'difice' in s or 'dificil' in s else 'Fácil' if 'faceis' in s or 'facil' in s else 'Média' if 'medias' in s or 'media' in s else 'Mista'
 if kind=='stats':
  days=re.search(r'ultim[oa]s?\s+'+NUMBER+r'\s+dias',s)
  if days:
   if not 1<=number(days[1])<=3650:raise ValueError('Escolha um período de 1 a 3650 dias.')
   p['from']=(today()-datetime.timedelta(days=number(days[1])-1)).isoformat();p['to']=today().isoformat()
  elif 'ultima semana' in s:p['from']=(today()-datetime.timedelta(days=6)).isoformat();p['to']=today().isoformat()
  elif 'ultimo mes' in s:p['from']=(today()-datetime.timedelta(days=29)).isoformat();p['to']=today().isoformat()
  elif 'hoje' in s:p['from']=p['to']=today().isoformat()
  dates=re.findall(r'\b\d{4}-\d{2}-\d{2}\b',s)
  if dates:p['from']=dates[0];p['to']=dates[1] if len(dates)>1 else today().isoformat()
 return p

def with_plan(p,body,connect):
 # Only infer a plan's institution when the user requests a simulated exam or refers to that plan.
 if not connect or not body.get('plan') or p['filters'].get('institute'):return p
 text=norm(body.get('instruction',''))
 if p['type']!='exam' and not re.search(r'(meu|deste|desse|do|no) concurso|concurso (atual|selecionado)',text):return p
 with connect() as c:
  if not c.execute("SELECT 1 FROM sqlite_master WHERE name='study_plans'").fetchone():return p
  row=c.execute('SELECT c.name,c.institute,p.name FROM study_plans s JOIN profiles p ON p.id=s.profile_id JOIN editions e ON e.id=p.edition_id JOIN contests c ON c.id=e.contest_id WHERE s.id=?',(body['plan'],)).fetchone()
 if not row:raise ValueError('O plano desta conversa não existe mais. Selecione outro concurso.')
 label=norm(' '.join(str(x) for x in row));f=dict(p['filters'])
 if 'nordeste' in label or re.search(r'\bbnb\b',label):f['institute']='BNB'
 elif row[1]:f['institute']=row[1]
 if 'desenvolvimento' in label:f.setdefault('role','Desenvolvimento')
 elif 'infraestrutura' in label:f.setdefault('role','Infraestrutura')
 return {**p,'filters':f}

def validate(p):
 if not isinstance(p,dict) or p.get('type') not in ['exam','select','stats','generate','navigate']:raise ValueError('Ação não suportada.')
 kind=p['type'];limit=200 if kind=='exam' else 10 if kind=='generate' else 50
 count=p.get('count',20 if kind=='exam' else 3 if kind=='generate' else 5)
 if not isinstance(count,int) or isinstance(count,bool) or not 1<=count<=limit:raise ValueError(f'Quantidade deve ser de 1 a {limit}.')
 f=p.get('filters',{})
 if not isinstance(f,dict) or set(f)-{'institute','board','year','role','origin','status','subject'} or any(not isinstance(v,str) or len(v)>200 for v in f.values()):raise ValueError('Filtros inválidos para esta ação.')
 if f.get('origin') not in [None,'','official'] or f.get('status') not in [None,'','wrong','new','favorite']:raise ValueError('Origem ou situação inválida.')
 if p.get('perArea') and kind=='generate':raise ValueError('Para gerar inéditas, informe um assunto e uma quantidade total de até 10. A distribuição por área está disponível na seleção de questões existentes.')
 if kind=='exam' and p.get('scoreMode','simple') not in ['simple','penalty']:raise ValueError('Modo de correção inválido.')
 if kind=='generate' and (p.get('difficulty','Mista') not in ['Fácil','Média','Difícil','Mista'] or not isinstance(p.get('useErrors',False),bool)):raise ValueError('Parâmetros de geração inválidos.')
 if 'perArea' in p and (not isinstance(p['perArea'],int) or isinstance(p['perArea'],bool) or not 1<=p['perArea']<=20):raise ValueError('Use de 1 a 20 questões por área.')
 if not isinstance(p.get('query',''),str) or len(p.get('query',''))>500:raise ValueError('Assunto inválido.')
 if kind=='exam' and (not isinstance(p.get('minutes',60),int) or isinstance(p.get('minutes',60),bool) or not 1<=p.get('minutes',60)<=600):raise ValueError('Duração deve ser de 1 a 600 minutos.')
 for key in ['from','to']:
  if p.get(key):datetime.date.fromisoformat(p[key])
 if p.get('from') and p.get('to') and p['from']>p['to']:raise ValueError('Período invertido.')
 return {**p,'count':count,'filters':f,'query':p.get('query','')}

def eligible(data,p):
 f=p['filters'];last={a['question']:a for a in data.get('attempts',[])};topics={t['id']:t.get('title','')+' '+t.get('group','') for t in data.get('topics',[])};rows=[]
 for q in data['questions']:
  if q.get('annulled') or q.get('answer') not in ['A','B','C','D','E','Certo','Errado']:continue
  if any(norm(q.get(k,''))!=norm(f[k]) for k in ['institute','board','year'] if f.get(k)):continue
  if f.get('origin')=='official' and not q.get('official'):continue
  if f.get('role'):
   role=norm(f['role']);exam=norm(q.get('exam',''));common='conhecimentos gerais' in exam and f.get('institute')=='BNB'
   if role not in exam and not common:continue
  if f.get('subject') and norm(f['subject'])!=norm(subject(q,data)):continue
  a=last.get(q['id']);status=f.get('status')
  if status=='wrong' and (not a or a.get('correct') and not a.get('guessed')):continue
  if status=='new' and a:continue
  if status=='favorite' and not q.get('favorite'):continue
  query=norm(p['query']).strip()
  hay=norm(' '.join(str(q.get(k,'')) for k in ['prompt','context','source','subject'])+' '+topics.get(q.get('topicOverride') or q.get('topic'),'')+' '+subject(q,data))
  words=[w for w in re.findall(r'\w+',query) if w not in {'de','da','do','e','a','o','sobre','questoes','assunto'}]
  if words and not all(re.search(r'(?<!\w)'+re.escape(w)+r'(?!\w)',hay) for w in words):continue
  rows.append(q)
 return rows

def selection(data,p):
 p=validate(p);pool=eligible(data,p);random.SystemRandom().shuffle(pool);groups=collections.defaultdict(list)
 for q in pool:groups[subject(q,data)].append(q)
 chosen=[];distribution=[]
 if p.get('perArea'):
  if len(groups)*p['perArea']>200:raise ValueError('Esta distribuição ultrapassa 200 questões. Reduza a quantidade por área ou delimite uma disciplina.')
  for area,qs in sorted(groups.items()):
   take=qs[:p['perArea']];chosen.extend(take);distribution.append({'area':area,'requested':p['perArea'],'selected':len(take),'available':len(qs)})
 else:chosen=pool[:p['count']]
 ids=[q['id'] for q in chosen];scope=' · '.join(str(x) for x in [p['filters'].get('institute'),p['filters'].get('role'),p['filters'].get('board'),p['query']] if x) or 'banco atual';response=f'Preparei {len(ids)} questões existentes para '+('seu simulado' if p['type']=='exam' else 'treino')+' · '+scope+'.' if ids else 'Não encontrei questões válidas para '+scope+'. Nenhuma questão foi criada ou substituída. Ajuste o órgão, cargo ou assunto.'
 if distribution:response+='\n\nDistribuição por área cadastrada:\n'+'\n'.join(f'- {d["area"]}: {d["selected"]}/{d["requested"]} solicitadas ({d["available"]} disponíveis).'+(' Faltam questões nesta área.' if d['selected']<d['requested'] else '') for d in distribution)
 elif ids and len(ids)<p['count']:response+=f' Encontrei {len(ids)} de {p["count"]} solicitadas.'
 if p['filters'].get('role') and p['filters'].get('institute')=='BNB':response+='\n\nIncluí conhecimentos gerais compartilhados dos cargos 1 e 2 e a área específica de '+p['filters']['role']+'.'
 if ids and p['type']=='exam':response+='\n\nSimulado de treino: a distribuição usa as áreas do cadastro (classificação temática pode ser inferida), não reproduz pesos/cortes oficiais. O relógio só começa ao clicar em Iniciar simulado.'
 action={'type':'exam' if p['type']=='exam' else 'questions','label':'Abrir simulado preparado' if p['type']=='exam' else f'Ir para as {len(ids)} questões','ids':ids,'filters':{'annulled':'no','ids':ids},'query':scope,'criteria':p['filters'],'distribution':distribution,'requested':p.get('perArea',p['count']),'available':len(pool),'setup':{'title':'Treino · '+scope,'minutes':p.get('minutes',60),'scoreMode':p.get('scoreMode','simple'),'count':len(ids)}}
 if p['type']=='exam' and action['setup']['scoreMode']=='penalty' and any(q['answer'] not in ['Certo','Errado'] for q in chosen):raise ValueError('Penalidade exige apenas questões Certo/Errado. Peça correção por acertos ou selecione outro conjunto.')
 return {'id':str(uuid.uuid4()),'response':response,'actions':([action,{**action,'type':'exam','label':'Preparar simulado com estas questões'}] if p['type']=='select' else [action]) if ids else []}

def statistics(data,p):
 p=validate(p);scoped=bool(p['filters'] or p['query']);qs=eligible(data,p) if scoped else data['questions'];ids={q['id'] for q in qs};topics={q.get('topicOverride') or q.get('topic') for q in qs}
 def period(d):return (not p.get('from') or str(d or '')[:10]>=p['from']) and (not p.get('to') or str(d or '')[:10]<=p['to'])
 attempts=[a for a in data.get('attempts',[]) if period(a.get('date')) and (not scoped or a['question'] in ids)]
 sessions=[s for s in data.get('sessions',[]) if period(s.get('date')) and (not scoped or s['topic'] in topics)]
 def exam_date(e):return datetime.datetime.fromtimestamp(e.get('finishedAt',0)/1000,datetime.timezone(datetime.timedelta(hours=-3))).date().isoformat()
 reviews=[r for r in data.get('reviews',[]) if r.get('done') and period(r.get('completed')) and (not scoped or r['topic'] in topics)]
 exams=[e for e in data.get('exams',[]) if e.get('status')=='completed' and period(exam_date(e)) and (not scoped or all(q['id'] in ids for q in e['questions']))]
 correct=sum(bool(a.get('correct')) for a in attempts);n=len(attempts);minutes=sum(s['minutes'] for s in sessions);groups=collections.defaultdict(lambda:{'n':0,'c':0});lookup={q['id']:q for q in data['questions']}
 for a in attempts:
  area=subject(lookup[a['question']],data) if a['question'] in lookup else 'Sem classificação';groups[area]['n']+=1;groups[area]['c']+=bool(a.get('correct'))
 response='Seu desempenho registrado · '+(p.get('from','início do histórico')+' a '+p.get('to','hoje'))+'\n\n'
 response+=f'- {n} tentativas em {len({a["question"] for a in attempts})} questões distintas.\n- {correct} acertos e {n-correct} erros; '+(f'{round(correct/n*100,1)}% de acerto nas tentativas.' if n else 'sem tentativas para calcular acerto.')+f'\n- {sum(bool(a.get("guessed")) for a in attempts)} chutes registrados.\n- {minutes} minutos de estudo de conteúdos em {len(sessions)} sessões.\n- {len(exams)} simulados concluídos.\n- {len(reviews)} revisões realizadas.'
 if groups:response+='\n\nPor área:\n'+'\n'.join(f'- {g}: {v["c"]}/{v["n"]} acertos.' for g,v in sorted(groups.items()))
 response+='\n\nRepetições e chutes estão incluídos. Esses índices não estimam probabilidade de aprovação.'
 if scoped:response+=' O tempo de conteúdo considera tópicos associados às questões do recorte; simulados mistos ficam fora da contagem de simulados desse recorte.'
 return {'id':str(uuid.uuid4()),'response':response,'actions':[{'type':'report','label':'Abrir relatório com este recorte','from':p.get('from',''),'to':p.get('to',''),'ids':sorted(ids) if scoped else None,'scope':' · '.join(p['filters'].values())+(' · '+p['query'] if p['query'] else '') if scoped else ''}]}
