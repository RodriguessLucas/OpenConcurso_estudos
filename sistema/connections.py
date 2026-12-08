"""Cadastro de provedores e descoberta autenticada, sem transmitir chaves a candidatos."""
import json,uuid,urllib.request,urllib.error
import ai_service as ai
CATALOG={
 'nvidia':('NVIDIA NIM / Nemotron','compatible','https://integrate.api.nvidia.com/v1'),
 'openai':('OpenAI','compatible','https://api.openai.com/v1'),
 'gemini':('Google Gemini','gemini',ai.PRESETS['gemini']),
 'anthropic':('Anthropic Claude','anthropic',ai.PRESETS['anthropic']),
 'groq':('Groq','compatible','https://api.groq.com/openai/v1'),
 'openrouter':('OpenRouter','compatible','https://openrouter.ai/api/v1'),
 'deepseek':('DeepSeek','compatible','https://api.deepseek.com/v1'),
 'ollama':('Ollama local','ollama',ai.PRESETS['ollama']),
 'custom':('API compatível','compatible','')}
def identify(key):
 for prefix,provider in [('nvapi-','nvidia'),('sk-ant-','anthropic'),('sk-or-','openrouter'),('gsk_','groq'),('AIza','gemini'),('sk-proj-','openai'),('sk-svcacct-','openai')]:
  if key.startswith(prefix):return provider
 raise ValueError('Esta chave não identifica o provedor com segurança. Selecione o provedor abaixo e clique em Conectar.')
def candidate(body,old=None):
 old=old or {};key=str(body.get('key') or old.get('key','')).strip();kind=body.get('kind','auto')
 if kind=='auto':kind=identify(key)
 if kind not in CATALOG:raise ValueError('Provedor inválido.')
 name,provider,base=CATALOG[kind];endpoint=str(body.get('endpoint') or base).strip().rstrip('/');ai.validate_endpoint(endpoint)
 if not key and kind!='ollama':raise ValueError('Cole a chave de API para conectar.')
 return dict(id=old.get('id') or str(uuid.uuid4()),name=str(body.get('name') or old.get('name') or name)[:80],kind=kind,provider=provider,endpoint=endpoint,key=key,enabled=old.get('enabled',True))
def discover(row):
 import oauth_login
 headers={'Accept':'application/json',**oauth_login.request_headers(row,row.get('oauth',{}).get('accessToken') or row.get('key',''))};provider=row['provider']
 try:
  req=urllib.request.Request(row['endpoint']+'/models',headers=headers)
  with urllib.request.build_opener(ai.NoRedirect()).open(req,timeout=20) as response:
   raw=response.read(2_000_001)
   if len(raw)>2_000_000:raise ValueError('Catálogo de modelos muito grande.')
   data=json.loads(raw)
  if row.get('oauth',{}).get('kind')=='chatgpt':models=[m['slug'] for m in data.get('models',[]) if m.get('visibility')=='list' and isinstance(m.get('slug'),str)]
  elif provider=='gemini':models=[r['name'].removeprefix('models/') for r in data.get('models',[]) if 'generateContent' in r.get('supportedGenerationMethods',[])]
  else:models=[r['id'] for r in data.get('data',[]) if isinstance(r.get('id'),str)]
  models=sorted({m for m in models if not any(x in m.lower() for x in ['embedding','whisper','tts','dall-e','imagen','moderation','transcrib','realtime','rerank'])})
  if not models:raise ValueError('O provedor não retornou modelos disponíveis. Confira a URL e as permissões da chave.')
  return models
 except urllib.error.HTTPError as e:raise ValueError(f'Não foi possível conectar (HTTP {e.code}). Confira a chave, o provedor e as permissões.') from None
 except (urllib.error.URLError,TimeoutError):raise ValueError('Não foi possível alcançar a API. Confira a URL e a conexão.') from None
 except (KeyError,TypeError,json.JSONDecodeError):raise ValueError('Catálogo de modelos em formato inesperado.') from None

def handle(root,body):
 c=ai.read_store(root);action=body['action'];row=next((r for r in c['connections'] if r['id']==body.get('id')),None)
 if action=='connection-test':
  if not row:raise ValueError('Conexão não encontrada.')
  import oauth_login
  token=oauth_login.access_token(root,row)
  c=ai.read_store(root);row=next(r for r in c['connections'] if r['id']==body['id'])
  models=discover(row);row.update(models=models,status='Conexão verificada')
  if row.get('model') not in models:row['model']=models[0]
 elif action=='connection-save':
  if row and row.get('authType')=='oauth':raise ValueError('Use Entrar novamente para reconectar esta conta.')
  new=candidate(body,row);models=discover(new);model=body.get('model') or (row or {}).get('model')
  if model and model not in models:raise ValueError('Modelo indisponível nesta conexão. Selecione um modelo retornado pela API.')
  # Prefer a general chat model when available; still expose the complete catalog.
  preferred=next((m for m in models if any(x in m.lower() for x in ['flash','mini','haiku','chat','llama'])),models[0])
  new.update(model=model or preferred,models=models,status='Conectado')
  c['connections']=[r for r in c['connections'] if r['id']!=new['id']]+[new]
  if not c.get('selected') or body.get('select',True):new['enabled']=True;c['selected']=new['id']
 elif action in ['connection-toggle','connection-select','connection-delete','connection-model']:
  if not row:raise ValueError('Conexão não encontrada.')
  if action=='connection-toggle':row['enabled']=bool(body.get('enabled'))
  if action=='connection-select':
   if not row.get('enabled'):raise ValueError('Ative esta conexão antes de selecioná-la.')
   c['selected']=row['id']
  if action=='connection-delete':c['connections'].remove(row)
  if action=='connection-model':
   if body.get('model') not in row.get('models',[row.get('model')]):raise ValueError('Modelo inválido.')
   row['model']=body['model']
  if not any(r['id']==c.get('selected') and r.get('enabled') for r in c['connections']):c['selected']=next((r['id'] for r in c['connections'] if r.get('enabled')),'')
 else:raise ValueError('Ação de conexão inválida.')
 return ai.write_store(root,c)
