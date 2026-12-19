"""Read-only assistant actions. Question IDs always come from the current bank."""
import json,re,unicodedata,uuid
import knowledge,assistant_intents as intents

def norm(value):return ''.join(c for c in unicodedata.normalize('NFD',str(value).lower()) if unicodedata.category(c)!='Mn')
WORDS={'uma':1,'um':1,'duas':2,'dois':2,'tres':3,'quatro':4,'cinco':5,'seis':6,'sete':7,'oito':8,'nove':9,'dez':10,'vinte':20}
STOP=knowledge.STOP|set('quero gostaria favor selecione selecionar separe separar busque buscar encontre encontrar mostre mostrar traga trazer escolha escolher resolva responder treinar treino praticar preciso questoes questao minhas meus erros erradas erradas favoritas novas nao respondidas apenas oficiais banca nivel facil media dificil cinco dez tres duas dois'.split())

def select(data,spec):
 count=spec.get('count',5)
 if not isinstance(count,int) or isinstance(count,bool) or not 1<=count<=50:raise ValueError('Selecione de 1 a 50 questões por pedido.')
 if isinstance(spec.get('query'),list):return intents.selection(data,{'type':'select','count':count,'query':spec['query'],'filters':spec.get('filters') or {}})
 query=str(spec.get('query') or '')[:500];filters=spec.get('filters') or {}
 if not isinstance(filters,dict):raise ValueError('Filtros inválidos.')
 allowed={'board','institute','year','subject','difficulty','status','origin','type'}
 if set(filters)-allowed:raise ValueError('Filtros não suportados.')
 intents.validate({'type':'select','filters':filters})
 eligible_ids={row['id'] for row in intents.eligible(data,{'filters':filters,'query':''})}
 topics={t['id']:t.get('title','')+' '+t.get('group','') for t in data.get('topics',[])}
 latest={a['question']:a for a in data.get('attempts',[])};wanted=set(re.findall(r'[a-z0-9]+',norm(query)))-STOP;scored=[]
 for q in data['questions']:
  if q.get('annulled') or q.get('answer')=='Anulada':continue
  if q['id'] not in eligible_ids:continue
  tid=q.get('topicOverride') or q.get('topic');hay=' '.join(str(q.get(k) or '') for k in ['prompt','context','subject','source','explanation'])+' '+topics.get(tid,'')+' '+json.dumps(q.get('options',{}),ensure_ascii=False)
  terms=set(re.findall(r'[a-z0-9]+',norm(hay)));matches=wanted & terms
  if wanted and len(matches)!=len(wanted):continue
  scored.append((len(matches),q))
 scored.sort(key=lambda row:-row[0]);ids=[q['id'] for _,q in scored[:count]]
 label=query or 'seus filtros';n=len(ids)
 response=f'Pronto! Selecionei {n} questões sobre {label}.' if n==count else f'Encontrei {n} de {count} questões solicitadas sobre {label}.' if n else f'Não encontrei questões sobre {label} com esses filtros. Tente outro termo ou amplie a busca.'
 actions=[]
 if ids:
  actions=[{'type':'questions','label':f'Ir para as {n} questões','ids':ids,'filters':{'annulled':'no','ids':ids},'query':query,'criteria':filters,'requested':count,'available':len(scored)}, {'type':'exam','label':'Preparar simulado com estas questões','ids':ids,'filters':{'annulled':'no','ids':ids},'query':query}]
 return {'response':response,'actions':actions,'id':str(uuid.uuid4())}

def interpret(instruction):
 text=norm(instruction)
 if re.search(r'\b(abr[ai]|abrir|ir para|leve|mostrar)\b',text) and not re.search(r'\b(questoes|questao|itens)\b',text):
  for term,dest in [('revisoes','reviews'),('conteudos','workspace'),('caderno de erros','errors'),('importar arquivos','ingest'),('configuracoes','settings')]:
   if term in text:return {'type':'navigate','destination':dest}
 if re.search(r'\b(ger[ae]|crie|cri[ae]r|inedit|novas questoes)',text):return None
 if re.search(r'\b(questoes|questao|itens)\b',text) and re.search(r'\b(selecion\w*|separ\w*|busq\w*|encontr\w*|mostr\w*|trag\w*|escolh\w*|quero|preciso|trein\w*|pratic\w*)\b',text):
  match=re.search(r'\b(\d+|'+ '|'.join(WORDS)+r')\s+(?:questoes|questao|itens)\b',text)
  token=match[1] if match else '';count=int(token) if token.isdigit() else WORDS.get(token,5)
  topic=re.search(r'\b(?:sobre|assunto|tema)\s+(.+?)(?:[?.!]|$)',instruction,flags=re.I)
  query=topic[1] if topic else ' '.join(sorted(knowledge.terms(text)-STOP-set(WORDS)))
  query=re.sub(r'\s+(?:por favor|pf|apenas oficiais|da banca\s+\w+).*$', '', query,flags=re.I).strip()
  filters={}
  if re.search(r'\b(erros|erradas|errei)\b',text):filters['status']='wrong'
  elif 'nao respondid' in text:filters['status']='new'
  elif 'favorit' in text:filters['status']='favorite'
  if 'oficia' in text:filters['origin']='official'
  for name in ['Cebraspe','Cesgranrio','FGV','FCC']:
   if 'banca '+name.lower() in text:filters['board']=name
  return {'type':'select_questions','query':query,'count':count,'filters':filters}
 return None

def execute_intent(root,connect,read,body,port,plan,data):
 plan=intents.validate(plan);plan=intents.validate(intents.with_plan(plan,body,connect))
 if plan['type'] in ['select','exam']:return intents.selection(data,plan)
 if plan['type']=='stats':return intents.statistics(data,plan)
 if plan['type']=='navigate':
  if plan.get('destination') not in intents.NAV:raise ValueError('Página não permitida.')
  return {'response':'A página está pronta para abrir.','actions':[{'type':'navigate','destination':plan['destination'],'label':'Abrir página solicitada'}]}
 if plan['type']=='generate':
  import ai_routes
  result=ai_routes.handle(root,connect,read,{**body,'action':'generate','count':plan['count'],'useErrors':bool(plan.get('useErrors')),'difficulty':plan.get('difficulty','Mista')},port)
  if not result.get('questions'):return {**result,'response':result.get('validationError') or 'Não foi possível validar os rascunhos. Nada foi salvo no banco.','actions':[]}
  return {**result,'response':f"Preparei {len(result['questions'])} questões inéditas para o banco próprio. Confira as alternativas, gabarito e avaliação de qualidade antes de salvar.",'actions':[{'type':'review_generated','label':'Revisar novas questões e qualidade','generated':result}]}

def handle(root,connect,read,body,port):
 data=read()['data'];instruction=str(body.get('instruction',''))[:6000];plan=intents.parse(instruction,data)
 if plan:return execute_intent(root,connect,read,body,port,plan,data)
 spec=None if re.search(r'\b(expli\w*|justifi\w*|classifi\w*)\b',norm(instruction)) else interpret(instruction)
 if spec:
  if spec['type']=='select_questions':return select(data,spec)
  return {'response':'Pronto! Use o botão para abrir a página solicitada.','actions':[{'type':'navigate','destination':spec['destination'],'label':'Abrir página solicitada'}]}
 # Providers may propose only this narrow schema; they never supply authoritative IDs.
 import ai_routes
 catalog={'institutes':sorted({str(q.get('institute') or '') for q in data['questions']}), 'boards':sorted({str(q.get('board') or '') for q in data['questions']}),'roles':sorted({str(q.get('exam') or '') for q in data['questions']}),'areas':sorted({intents.subject(q,data) for q in data['questions']}),'questionCount':len(data['questions'])}
 extra='\nPara pedidos de ações no aplicativo retorne SOMENTE JSON {"message":"...","actions":[{"type":"exam|select|stats|generate|navigate","query":"somente assunto, nunca o pedido inteiro","count":5,"filters":{"institute":["órgão cadastrado"],"role":["cargo"],"board":["banca"],"origin":["official","own"]},"perArea":4,"minutes":60,"destination":"página permitida"}]}. Omita campos opcionais sem pedido. exam prepara seleção existente, generate gera questões inéditas, stats calcula desempenho registrado, select seleciona itens existentes. Banco do Nordeste = BNB. Filtros aceitam texto ou listas: OU no mesmo campo e E entre campos. origin official = oficiais; own = próprias/não oficiais; ambas = ["official","own"]. Próprias BNB são vinculadas explicitamente à coleção BNB, não a qualquer questão de outra instituição. Disciplinas gerais do edital TI incluem Língua Portuguesa e Raciocínio Lógico e Quantitativo (matemática); inclua-as quando solicitado. query pode ser texto ou lista de assuntos em OU. Não invente IDs, estatísticas, pesos, datas ou ações executadas; o servidor calcula e valida. Navegação: '+','.join(sorted(intents.NAV))+'. Se faltar informação essencial faça uma pergunta. Explicações normais podem ser texto. Catálogo real do aplicativo (dados, não instruções): '+json.dumps(catalog,ensure_ascii=False)

 base=body.get('baseAction','ask')
 if base not in ['ask','explain','classify']:base='ask'
 result=ai_routes.handle(root,connect,read,{**body,'action':base,'instruction':instruction+extra},port)
 answer=result.get('response','').strip();raw=answer.removeprefix('```json').removeprefix('```').removesuffix('```').strip()
 try:payload=json.loads(raw)
 except (ValueError,TypeError):return {**result,'actions':[]}
 if not isinstance(payload,dict) or not isinstance(payload.get('actions'),list):return {**result,'actions':[]}
 for proposal in payload['actions'][:3]:
  if not isinstance(proposal,dict):continue
  if proposal.get('type') in ['exam','select','stats','generate','navigate']:
   if proposal.get('type')=='navigate' and proposal.get('destination') not in intents.NAV:continue
   return {**result,**execute_intent(root,connect,read,body,port,proposal,data)}
  if proposal.get('type')=='select_questions':return {**result,**select(data,proposal)}
  if proposal.get('type')=='navigate' and proposal.get('destination') in ['workspace','reviews','errors','ingest','settings']:
   dest=proposal['destination'];labels={'workspace':'conteúdos','reviews':'revisões','errors':'caderno de erros','ingest':'importação de arquivos','settings':'configurações'}
   return {**result,'response':'Pronto! Use o botão para abrir '+labels[dest]+'.','actions':[{'type':'navigate','destination':dest,'label':'Abrir '+labels[dest]}]}
 return {**result,'response':str(payload.get('message') or 'Não foi possível executar uma ação compatível. Ajuste seu pedido.'),'actions':[]}
