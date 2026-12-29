"""OAuth local por autorização explícita: PKCE, retorno de uso único e tokens no servidor."""
import base64,hashlib,json,secrets,time,uuid,threading,urllib.parse,urllib.request,urllib.error
import ai_service as ai
ATTEMPTS={};LOCK=threading.RLock();REFRESH_LOCK=threading.RLock()
RESOURCE='https://api.openai.com/v1'
OPENAI_ISSUER='https://auth.openai.com'
GOOGLE_TOKEN='https://oauth2.googleapis.com/token'
class OAuthFailure(ValueError):
 def __init__(self,message,code):super().__init__(message);self.code=code

LOGIN_HELP={
 'callback':'Retorno inválido, expirado ou já usado. Inicie um novo login no OpenConcursos.',
 'authorization':'O provedor não concluiu a autorização. Inicie um novo login e confira as permissões.',
 'workspace_scope_denied':'Esta conexão pertence a outro espaço de trabalho. Adicione uma nova conexão ChatGPT.',
 'policy_denied':'A organização bloqueou o uso do plano ChatGPT neste aplicativo. Consulte o administrador sobre acesso externo.',
 'registration':'O registro do aplicativo não foi confirmado pelo ChatGPT. Inicie uma nova conexão.',
 'exchange':'Falha ao trocar a autorização com o provedor. Confira a conexão e inicie um novo login.',
 'identity':'Não foi possível validar a identidade. Confira a hora do computador e a conexão com o provedor.',
 'permission':'O provedor não concedeu as credenciais ou permissões necessárias. Confira o acesso ao plano.',
 'models':'A autorização voltou, mas a lista de modelos não ficou disponível. Confira o acesso do plano e a conexão.',
 'save':'Não foi possível salvar a conexão. Confira se a tentativa continua ativa e se há permissão de gravação.'
}

def require_identity_support():
 try:
  import jwt,cryptography
  if hasattr(jwt,'PyJWK') and hasattr(jwt,'decode'):return
 except ImportError:pass
 raise ValueError('Validação de identidade indisponível. Na pasta do projeto, execute python -m pip install -r requirements.txt e reinicie o servidor ou reconstrua o Docker.')

def http_json(url,payload=None,form=False,headers=None):
 headers=dict(headers or {})
 if payload is not None:
  headers['Content-Type']='application/x-www-form-urlencoded' if form else 'application/json'
  payload=(urllib.parse.urlencode(payload) if form else json.dumps(payload)).encode()
 try:
  request=urllib.request.Request(url,data=payload,headers=headers)
  with urllib.request.build_opener(ai.NoRedirect()).open(request,timeout=25) as response:
   raw=response.read(2_000_001)
   if len(raw)>2_000_000:raise ValueError('Resposta de autenticação muito grande.')
   data=json.loads(raw)
   if not isinstance(data,dict):raise ValueError('Resposta de autenticação inválida.')
   return data
 except urllib.error.HTTPError as e:raise ValueError(f'O serviço de login retornou HTTP {e.code}. Tente entrar novamente; confira acesso, permissões e configuração OAuth.') from None
 except (urllib.error.URLError,TimeoutError):raise ValueError('O serviço de login não respondeu. Confira a conexão e tente novamente.') from None
 except json.JSONDecodeError:raise ValueError('O serviço retornou uma resposta de login inválida.') from None

def openai_discovery():
 data=http_json(OPENAI_ISSUER+'/.well-known/openid-configuration')
 if data.get('issuer')!=OPENAI_ISSUER:raise ValueError('Emissor de login não reconhecido.')
 for field in ['authorization_endpoint','token_endpoint','jwks_uri']:
  url=urllib.parse.urlparse(data.get(field,''))
  if url.scheme!='https' or url.netloc!='auth.openai.com' or url.username or url.password:raise ValueError('Endpoint de login não reconhecido.')
 return data

def identity(token,client,nonce,kind,discovery=None):
 try:
  import jwt
  if kind=='chatgpt':
   metadata=discovery or openai_discovery();jwks=metadata['jwks_uri'];issuer=OPENAI_ISSUER
  else:jwks='https://www.googleapis.com/oauth2/v3/certs';issuer=['https://accounts.google.com','accounts.google.com']
  data=http_json(jwks);header=jwt.get_unverified_header(token)
  keys=[k for k in data.get('keys',[]) if k.get('kid')==header.get('kid') and k.get('kty')=='RSA']
  if len(keys)!=1:raise ValueError('Chave de assinatura do login não encontrada.')
  key=jwt.PyJWK.from_dict(keys[0],algorithm='RS256').key
  claims=jwt.decode(token,key,algorithms=['RS256'],audience=client,issuer=issuer,leeway=5,options={'require':['iss','aud','exp','iat','sub']})
  if not isinstance(claims.get('sub'),str) or not claims['sub']:raise ValueError('Identidade ausente.')
  if nonce is not None and not secrets.compare_digest(str(claims.get('nonce','')),nonce):raise ValueError('Nonce de autenticação inválido.')
  return claims
 except ImportError:raise ValueError('Instale as dependências OAuth: pip install -r requirements.txt, ou reconstrua o Docker.') from None
 except ValueError:raise
 except Exception:raise ValueError('Não foi possível validar a assinatura ou a identidade do login. Tente novamente.') from None

def cleanup():
 now=time.time()
 for key in list(ATTEMPTS):
  if now-ATTEMPTS[key]['created']>900:del ATTEMPTS[key]

def start(root,body,port):
 kind=body.get('kind')
 if kind not in ['chatgpt','google','openrouter']:raise ValueError('Login não disponível para este provedor.')
 if kind in ('google','chatgpt'):require_identity_support()
 c=ai.read_store(root);old=next((r for r in c['connections'] if r['id']==body.get('id')),None)
 if old and old.get('authType')!='oauth':raise ValueError('Esta conexão usa chave de API.')
 if old and old.get('oauth',{}).get('kind')!=kind:raise ValueError('Provedor de login diferente da conexão selecionada.')
 verifier=secrets.token_urlsafe(48);state=secrets.token_urlsafe(32);nonce=secrets.token_urlsafe(32);ticket=secrets.token_urlsafe(32)
 redirect=f'http://127.0.0.1:{port}/auth/callback'
 challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
 params=dict(response_type='code',redirect_uri=redirect,state=state,nonce=nonce,code_challenge=challenge,code_challenge_method='S256')
 pending=dict(kind=kind,state=state,nonce=nonce,verifier=verifier,redirect=redirect,created=time.time(),status='pending',oldId=old['id'] if old else None)
 if kind=='chatgpt':
  metadata=openai_discovery();host=c.setdefault('oauthHostId','urn:uuid:'+str(uuid.uuid4()));previous=(old or {}).get('oauth',{});client=previous.get('clientId') or 'dynamic_agent_client'
  params.update(client_id=client,scope='openid profile email offline_access resource.invoke chatgpt.tokens.use.direct',resource=RESOURCE,ext_agent_host_id=host)
  if client=='dynamic_agent_client':params['agent_name_hint']='oConcurso'
  if previous.get('idToken'):params['id_token_hint']=previous['idToken']
  pending.update(client=client,metadata=metadata);base=metadata['authorization_endpoint'];ai.write_store(root,c)
 elif kind=='google':
  settings=c.get('googleOAuth',{})
  if not settings.get('clientId') or not settings.get('project'):raise ValueError('Configure uma vez o cliente OAuth e o projeto do Google em “Preparar login Google”.')
  params.update(client_id=settings['clientId'],scope='openid email profile https://www.googleapis.com/auth/cloud-platform https://www.googleapis.com/auth/generative-language.retriever',access_type='offline',prompt='consent')
  pending.update(client=settings['clientId'],clientSecret=settings.get('clientSecret',''),project=settings['project']);base='https://accounts.google.com/o/oauth2/v2/auth'
 else:
  params=dict(callback_url=redirect,state=state,code_challenge=challenge,code_challenge_method='S256',key_label='oConcurso');base='https://openrouter.ai/auth'
 with LOCK:
  cleanup()
  if len(ATTEMPTS)>=30:raise ValueError('Há muitos logins pendentes. Cancele uma tentativa ou aguarde a expiração.')
  ATTEMPTS[ticket]=pending
 return dict(ticket=ticket,url=base+'?'+urllib.parse.urlencode(params),expiresIn=600)

def save_google(root,body):
 client=str(body.get('clientId','')).strip();project=str(body.get('project','')).strip();secret=str(body.get('clientSecret','')).strip()
 if not client.endswith('.apps.googleusercontent.com') or len(client)>300:raise ValueError('Informe um Client ID do Google para aplicativo Desktop.')
 if not project or len(project)>100 or not all(c.isalnum() or c=='-' for c in project):raise ValueError('Informe o ID do projeto Google Cloud.')
 c=ai.read_store(root);old=c.get('googleOAuth',{})
 c['googleOAuth']=dict(clientId=client,project=project,clientSecret=secret or (old.get('clientSecret','') if old.get('clientId')==client else ''))
 return ai.write_store(root,c)

def status(ticket,cancel=False):
 with LOCK:
  cleanup();p=ATTEMPTS.get(ticket)
  if not p:return dict(status='expired',message='Login expirado. Inicie novamente.')
  if cancel and p['status'] in ['pending','processing']:
   ATTEMPTS[ticket]={k:p[k] for k in ['created','kind']};ATTEMPTS[ticket].update(status='cancelled',message='Login cancelado.');p=ATTEMPTS[ticket]
  if p['status']=='pending' and time.time()-p['created']>600:
   ATTEMPTS[ticket]={k:p[k] for k in ['created','kind']};ATTEMPTS[ticket].update(status='expired',message='Login expirado. Inicie novamente.');p=ATTEMPTS[ticket]
  return {k:p[k] for k in ['status','message','errorCode'] if k in p}

def credentials(tokens,p,previous=None):
 previous=previous or {};token=tokens.get('access_token');expires=tokens.get('expires_in',3600)
 if not isinstance(token,str) or not token:raise ValueError('O provedor não retornou um token de acesso.')
 if tokens.get('token_type','Bearer').lower()!='bearer':raise ValueError('Tipo de token não suportado.')
 scope=tokens.get('scope',previous.get('scope',''))
 if not isinstance(scope,str):raise ValueError('Permissões OAuth inválidas.')
 if p['kind']=='chatgpt' and 'chatgpt.tokens.use.direct' not in scope.split():raise ValueError('O uso do plano ChatGPT não foi autorizado. Entre novamente e permita o uso do plano; a conta precisa ser elegível.')
 return dict(kind=p['kind'],clientId=p['client'],clientSecret=p.get('clientSecret',''),project=p.get('project',''),accessToken=token,refreshToken=tokens.get('refresh_token') or previous.get('refreshToken',''),idToken=tokens.get('id_token') or previous.get('idToken',''),scope=scope,expiresAt=time.time()+max(1,int(expires)))

def finish(root,query):
 state=query.get('state','')
 if not isinstance(state,str) or not state.isascii():raise ValueError('Retorno inválido.')
 with LOCK:
  cleanup();match=next(((ticket,p) for ticket,p in ATTEMPTS.items() if p.get('status')=='pending' and secrets.compare_digest(p.get('state',''),state)),None)
  if not match:raise ValueError('Login desconhecido, já utilizado ou cancelado. Inicie novamente pelo app.')
  ticket,p=match
  if time.time()-p['created']>600:
   ATTEMPTS[ticket]={'created':p['created'],'status':'expired','message':'Login expirado. Inicie novamente.'};raise ValueError('Login expirado.')
  p['status']='processing'
 stage='authorization'
 try:
  if query.get('error') or query.get('error_code'):
   diagnostic=' '.join(str(query.get(k,'')) for k in ['error','error_code','error_description'])
   if '3p_login_workspace_scope_denied' in diagnostic:raise OAuthFailure('Este registro pertence a outro espaço de trabalho. Adicione uma nova conexão ChatGPT para trocar de conta.','workspace_scope_denied')
   if '3p_delegated_access_policy_denied' in diagnostic:raise OAuthFailure('A organização do ChatGPT bloqueou o uso do plano por este aplicativo. Peça ao administrador para revisar a permissão de acesso externo ou escolha outra conexão.','policy_denied')
   raise ValueError('Autorização não concluída. Você pode tentar entrar novamente pelo app.')
  code=query.get('code')
  if not isinstance(code,str) or not code or len(code)>8192:raise ValueError('Código de autorização ausente ou inválido.')
  c=ai.read_store(root);old=next((r for r in c['connections'] if r['id']==p.get('oldId')),None)
  if p.get('oldId') and not old:raise ValueError('A conexão foi removida durante o login. Inicie novamente.')
  kind=p['kind'];row=dict(id=p.get('oldId') or str(uuid.uuid4()),enabled=True,authType='oauth',status='Conectado por login',name={'chatgpt':'ChatGPT','google':'Google Gemini','openrouter':'OpenRouter'}[kind])
  stage='exchange'
  if kind=='openrouter':
   result=http_json('https://openrouter.ai/api/v1/auth/keys',dict(code=code,code_verifier=p['verifier'],code_challenge_method='S256'))
   key=result.get('key')
   if not isinstance(key,str) or not key:raise ValueError('O OpenRouter não retornou a credencial autorizada.')
   row.update(kind='openrouter',provider='compatible',endpoint='https://openrouter.ai/api/v1',key=key,oauth=dict(kind=kind))
  else:
   client=p['client']
   if kind=='chatgpt':
    stage='registration'
    issued=query.get('client_id')
    if client=='dynamic_agent_client':
     if not issued or issued=='dynamic_agent_client' or len(issued)>300:raise ValueError('Registro do cliente ChatGPT incompleto.')
     p['client']=client=issued
    elif issued and issued!=client:raise ValueError('Registro ChatGPT diferente do solicitado.')
   form=dict(grant_type='authorization_code',code=code,client_id=client,code_verifier=p['verifier'],redirect_uri=p['redirect'])
   if kind=='chatgpt':form['resource']=RESOURCE;endpoint=p['metadata']['token_endpoint']
   else:
    endpoint=GOOGLE_TOKEN
    if p.get('clientSecret'):form['client_secret']=p['clientSecret']
   stage='exchange'
   result=http_json(endpoint,form,form=True)
   stage='identity'
   claims=identity(result.get('id_token',''),client,p['nonce'],kind,p.get('metadata'))
   previous=(old or {}).get('oauth',{})
   if previous.get('subject') and previous['subject']!=claims['sub']:raise ValueError('O login retornou outra conta. Adicione uma conexão nova para usá-la.')
   stage='permission'
   oauth=credentials(result,p,previous);oauth['subject']=claims['sub'];oauth['issuer']=claims['iss']
   row.update(kind='openai' if kind=='chatgpt' else 'gemini',provider='compatible' if kind=='chatgpt' else 'gemini',endpoint=RESOURCE if kind=='chatgpt' else ai.PRESETS['gemini'],key='',oauth=oauth,account=claims.get('email') or 'Conta conectada')
  import connections
  stage='models'
  models=connections.discover(row);model=(old or {}).get('model')
  preferred=next((m for m in models if any(word in m.lower() for word in ['flash','mini','haiku','chat','llama'])),models[0])
  row.update(models=models,model=model if model in models else preferred)
  stage='save'
  # Cancellation and publication are serialized: cancelled attempts never save credentials.
  with LOCK:
   if ATTEMPTS.get(ticket,{}).get('status')!='processing':raise ValueError('Login cancelado antes da conclusão.')
   c=ai.read_store(root)
   if p.get('oldId') and not any(r['id']==p['oldId'] for r in c['connections']):raise ValueError('A conexão foi removida durante o login.')
   c['connections']=[r for r in c['connections'] if r['id']!=row['id']]+[row];c['selected']=row['id']
   if kind=='chatgpt':c.pop('unverifiedChatgptClient',None)
   ai.write_store(root,c);message='Conta conectada. Volte ao oConcurso; esta aba já pode ser fechada.'
   ATTEMPTS[ticket]=dict(created=p['created'],status='connected',message=message)
  return message
 except Exception as e:
  reason=e.code if isinstance(e,OAuthFailure) and e.code in LOGIN_HELP else stage
  message=str(e) if type(e) is ValueError or isinstance(e,OAuthFailure) else LOGIN_HELP[reason]
  with LOCK:ATTEMPTS[ticket]=dict(created=p['created'],status='error',message=message,errorCode=reason)
  raise OAuthFailure(message,reason) from None

def access_token(root,row):
 if row.get('authType')!='oauth':return row.get('key','')
 oauth=row.get('oauth',{})
 if oauth.get('kind')=='openrouter':return row.get('key','')
 if oauth.get('expiresAt',0)>time.time()+60:return oauth.get('accessToken','')
 with REFRESH_LOCK:
  c=ai.read_store(root);current=next((r for r in c['connections'] if r['id']==row['id']),None)
  if not current:raise ValueError('Conexão removida. Escolha outra conexão.')
  oauth=current.get('oauth',{})
  if oauth.get('expiresAt',0)>time.time()+60:return oauth['accessToken']
  if not oauth.get('refreshToken'):raise ValueError('Sessão expirada. Use “Entrar novamente” nesta conexão.')
  kind=oauth['kind'];form=dict(grant_type='refresh_token',refresh_token=oauth['refreshToken'],client_id=oauth['clientId'])
  if kind=='chatgpt':metadata=openai_discovery();endpoint=metadata['token_endpoint'];form['resource']=RESOURCE
  else:
   metadata=None;endpoint=GOOGLE_TOKEN
   if oauth.get('clientSecret'):form['client_secret']=oauth['clientSecret']
  result=http_json(endpoint,form,form=True)
  if result.get('id_token'):
   claims=identity(result['id_token'],oauth['clientId'],None,kind,metadata)
   if claims['sub']!=oauth.get('subject'):raise ValueError('A renovação retornou outra identidade. Entre novamente.')
  p=dict(kind=kind,client=oauth['clientId'],clientSecret=oauth.get('clientSecret',''),project=oauth.get('project',''))
  updated=credentials(result,p,oauth);updated.update(subject=oauth['subject'],issuer=oauth['issuer'])
  c=ai.read_store(root);current=next((r for r in c['connections'] if r['id']==row['id']),None)
  if not current:raise ValueError('Conexão removida durante a renovação.')
  current['oauth']=updated;ai.write_store(root,c);return updated['accessToken']

def request_headers(row,token):
 if row.get('authType')=='oauth':
  headers={'Authorization':'Bearer '+token}
  if row.get('oauth',{}).get('project'):headers['x-goog-user-project']=row['oauth']['project']
  return headers
 if row['provider']=='gemini':return {'x-goog-api-key':token}
 if row['provider']=='anthropic':return {'x-api-key':token,'anthropic-version':'2023-06-01'}
 return {'Authorization':'Bearer '+token} if token else {}
