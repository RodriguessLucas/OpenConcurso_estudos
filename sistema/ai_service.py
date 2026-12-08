"""Adaptadores HTTP. Chaves ficam apenas no servidor, fora dos backups de progresso."""
import json,urllib.request,urllib.parse,urllib.error,os
PRESETS={'compatible':'https://api.openai.com/v1','anthropic':'https://api.anthropic.com/v1','gemini':'https://generativelanguage.googleapis.com/v1beta','ollama':'http://host.docker.internal:11434/v1'}
def config_path(root):return root/'dados/ia-config.json'
def read_store(root):
 p=config_path(root)
 c=json.loads(p.read_text()) if p.exists() else {}
 if 'connections' not in c:
  connection={k:c[k] for k in ['provider','endpoint','model','key'] if k in c}
  c={**{k:c.get(k,False) for k in ['localKnowledge','errorTraining','autoErrorDrafts']},'connections':[dict(connection,id='legacy',name='Minha conexão',enabled=True)] if connection.get('model') else [],'selected':'legacy' if connection.get('model') else ''}
 return c
def read_config(root):
 c=read_store(root);rows=c['connections'];selected=next((r for r in rows if r['id']==c.get('selected') and r.get('enabled')),None)
 return {k:c.get(k,False) for k in ['localKnowledge','errorTraining','autoErrorDrafts']}|(selected or dict(provider='compatible',endpoint=PRESETS['compatible'],model='',key=''))
def public_config(root):
 c=read_store(root);active=read_config(root)
 return {k:v for k,v in active.items() if k not in ['key','oauth']}|{'hasKey':bool(active.get('key') or active.get('oauth',{}).get('accessToken')),'selected':c.get('selected',''),'routerEndpoint':'http://host.docker.internal:20128/v1' if os.path.exists('/.dockerenv') else 'http://127.0.0.1:20128/v1','youtubeConfigured':bool(c.get('youtubeKey')),'googleOAuthConfigured':bool(c.get('googleOAuth',{}).get('clientId')),'connections':[{k:v for k,v in r.items() if k not in ['key','oauth']}|{'hasKey':bool(r.get('key') or r.get('oauth',{}).get('accessToken'))} for r in c['connections']]}
def write_store(root,c):
 import tempfile
 p=config_path(root);p.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.NamedTemporaryFile(mode='w',dir=p.parent,delete=False) as f:
  json.dump(c,f);temporary=f.name
 os.replace(temporary,p);p.chmod(0o600)
 return public_config(root)
def validate_endpoint(endpoint):
 url=urllib.parse.urlparse(endpoint)
 if url.scheme not in ['https','http'] or not url.hostname or url.username or url.password or url.query or url.fragment:raise ValueError('Endpoint inválido.')
 if url.scheme=='http' and url.hostname not in ['localhost','127.0.0.1','host.docker.internal','::1']:raise ValueError('Use HTTPS, exceto para o servidor local.')
def save_config(root,body):
 c=read_store(root);old=read_config(root);provider=body.get('provider',old['provider'])
 for k in ['localKnowledge','errorTraining','autoErrorDrafts']:
  if k in body:c[k]=bool(body[k])
 if not any(k in body for k in ['model','provider','endpoint','key','clearKey']):return write_store(root,c)
 if provider not in PRESETS:raise ValueError('Provedor inválido.')
 endpoint=str(body.get('endpoint') or PRESETS[provider]).rstrip('/');validate_endpoint(endpoint)
 key=body.get('key') or (old.get('key','') if old.get('provider')==provider and old.get('endpoint')==endpoint else '')
 if body.get('clearKey'):key=''
 model=str(body.get('model','')).strip()
 if not model:raise ValueError('Informe o identificador do modelo do seu provedor.')
 row=dict(id=old.get('id','legacy'),name=old.get('name','Minha conexão'),enabled=True,provider=provider,endpoint=endpoint,model=model,key=key)
 c['connections']=[r for r in c['connections'] if r['id']!=row['id']]+[row];c['selected']=row['id']
 return write_store(root,c)
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):raise ValueError('O provedor redirecionou a requisição; confira o endpoint configurado.')
def read_responses_stream(response):
 total=0;parts=[];event=[];completed=False
 for raw in response:
  total+=len(raw)
  if total>2_000_000:raise ValueError('Resposta muito grande.')
  line=raw.decode('utf-8').rstrip('\r\n')
  if line.startswith('data:'):event.append(line[5:].lstrip());continue
  if line or not event:continue
  data='\n'.join(event);event=[]
  if data=='[DONE]':continue
  item=json.loads(data)
  if not isinstance(item,dict):raise ValueError('Evento de resposta inválido.')
  kind=item.get('type')
  if kind=='response.output_text.delta':parts.append(item.get('delta',''))
  elif kind=='response.completed':
   completed=True
   if not parts:parts=[p.get('text','') for o in item.get('response',{}).get('output',[]) if o.get('type')=='message' for p in o.get('content',[]) if p.get('type')=='output_text']
  elif kind in ['response.failed','response.incomplete','error']:
   code=item.get('code') or ((item.get('response') or {}).get('error') or {}).get('code')
   if code in ['subscription_sharing_usage_limit_exceeded','subscription_sharing_usage_unavailable']:raise ValueError('O uso do plano ChatGPT está indisponível ou atingiu o limite. Confira os limites na sua conta ou selecione outra conexão.')
   raise ValueError('O ChatGPT não concluiu a resposta. Tente novamente ou confira a conexão e os limites do plano.')
 if not completed:raise ValueError('A resposta do ChatGPT foi interrompida antes da conclusão.')
 if not ''.join(parts).strip():raise ValueError('O ChatGPT não retornou texto.')
 return ''.join(parts)

def complete(root,prompt,connection=None):
 c=connection or read_config(root)
 if c.get('modelUnavailable'):raise ValueError('O combo/modelo selecionado não está mais disponível. Escolha outro na conexão antes de enviar pedidos.')
 import oauth_login
 provider=c['provider'];key=oauth_login.access_token(root,c);model=c.get('model','')
 if not model:raise ValueError('Configure o modelo na aba IA.')
 if not key and provider!='ollama':raise ValueError('Informe a chave de API do provedor. Uma assinatura de chat não configura esta integração.')
 headers={'Content-Type':'application/json',**oauth_login.request_headers(c,key)};base=c['endpoint']
 responses_api=base=='https://api.openai.com/v1' and model.startswith(('gpt-5','gpt-6','o1','o3','o4'))
 if c.get('oauth',{}).get('kind')=='chatgpt':
  url=base+'/responses';payload={'model':model,'input':[{'role':'user','content':prompt}],'store':False,'stream':True}
 elif responses_api:
  url=base+'/responses';payload={'model':model,'input':prompt,'store':False}
 elif provider=='anthropic':
  url=base+'/messages';headers.update({'x-api-key':key,'anthropic-version':'2023-06-01'});payload={'model':model,'max_tokens':4096,'messages':[{'role':'user','content':prompt}]}
 elif provider=='gemini':
  url=base+'/models/'+urllib.parse.quote(model,safe='')+':generateContent';payload={'contents':[{'parts':[{'text':prompt}]}]}
 else:
  url=base+'/chat/completions';payload={'model':model,'messages':[{'role':'user','content':prompt}]}
  if key:headers['Authorization']='Bearer '+key
 try:
  request=urllib.request.Request(url,data=json.dumps(payload).encode(),headers=headers)
  with urllib.request.build_opener(NoRedirect()).open(request,timeout=90) as r:
   if c.get('oauth',{}).get('kind')=='chatgpt':return read_responses_stream(r)
   raw=r.read(2_000_001)
   if len(raw)>2_000_000:raise ValueError('Resposta muito grande.')
   data=json.loads(raw)
  if responses_api:
   text='\n'.join(part.get('text','') for item in data.get('output',[]) if item.get('type')=='message' for part in item.get('content',[]) if part.get('type')=='output_text')
   if data.get('status')!='completed' or not text.strip():raise ValueError('O modelo não concluiu uma resposta de texto. Confira limites e conexão.')
   return text
  if provider=='anthropic':return '\n'.join(p.get('text','') for p in data['content'])
  if provider=='gemini':return '\n'.join(p.get('text','') for p in data['candidates'][0]['content']['parts'])
  text=data['choices'][0]['message']['content']
  if not isinstance(text,str) or not text.strip():raise ValueError('O modelo não retornou texto final. Tente um pedido menor ou outro modelo.')
  return text
 except urllib.error.HTTPError as e:raise ValueError(f'O provedor retornou HTTP {e.code}. Confira modelo, chave, saldo e endpoint.') from None
 except (urllib.error.URLError,TimeoutError):raise ValueError('Não foi possível conectar ao provedor no prazo. Confira a configuração e a conexão.') from None
 except (KeyError,IndexError,TypeError,json.JSONDecodeError):raise ValueError('Resposta do provedor fora do formato esperado.') from None

def generated_questions(text,count):
 import re
 cleaned=re.sub(r'^```(?:json)?\s*|\s*```$','',text.strip());data=json.loads(cleaned)
 rows=data.get('questions') if isinstance(data,dict) else data
 if not isinstance(rows,list) or len(rows)!=count:raise ValueError('A IA não retornou a quantidade solicitada no formato JSON. Consulte a resposta no histórico.')
 for q in rows:
  if not isinstance(q,dict) or not isinstance(q.get('prompt'),str) or len(q['prompt'].strip())<15:raise ValueError('Enunciado gerado inválido.')
  options=q.get('options');answer=q.get('answer')
  if not isinstance(options,dict) or set(options)!=set('ABCDE') or not all(isinstance(v,str) and v.strip() for v in options.values()) or answer not in options:raise ValueError('Alternativas ou gabarito gerados inválidos.')
  if len({v.strip().casefold() for v in options.values()})!=5:raise ValueError('Alternativas duplicadas na questão gerada.')
  if q.get('difficulty') not in ['Fácil','Média','Difícil']:raise ValueError('Dificuldade da questão não especificada.')
  if not isinstance(q.get('rationale'),dict) or set(q['rationale'])!=set('ABCDE') or not all(isinstance(v,str) and v.strip() for v in q['rationale'].values()):raise ValueError('São obrigatórias justificativas de todas as alternativas.')
  if not isinstance(q.get('explanation'),str):raise ValueError('Explicação gerada inválida.')
 return rows
