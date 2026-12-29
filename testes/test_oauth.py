import os,sys,unittest,tempfile,json,time,urllib.parse
from pathlib import Path
from unittest.mock import patch,MagicMock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import oauth_login as oauth,ai_service as ai,connections
class OAuthTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);oauth.ATTEMPTS.clear()
 def tearDown(self):self.tmp.cleanup();oauth.ATTEMPTS.clear()
 def begin(self,kind='openrouter'):
  result=oauth.start(self.root,dict(kind=kind),8765);p=oauth.ATTEMPTS[result['ticket']];return result,p
 def test_model_error_has_safe_stage(self):
  r,p=self.begin()
  with patch('oauth_login.http_json',return_value={'key':'private'}),patch('connections.discover',side_effect=RuntimeError('private')):
   with self.assertRaises(oauth.OAuthFailure) as err:oauth.finish(self.root,dict(state=p['state'],code='abc'))
  self.assertEqual(err.exception.code,'models')
  self.assertNotIn('private',str(oauth.status(r['ticket'])))
  self.assertFalse(ai.read_store(self.root)['connections'])
 def test_missing_jwt_before_redirect(self):
  with patch.dict(sys.modules,{'jwt':None}):
   with self.assertRaisesRegex(ValueError,'requirements'):self.begin('chatgpt')
   self.assertFalse(oauth.ATTEMPTS)
 def test_pkce_unique_not_exposed_and_state_rejected(self):
  r,p=self.begin();r2,p2=self.begin();q=urllib.parse.parse_qs(urllib.parse.urlsplit(r['url']).query)
  self.assertNotEqual(p['state'],p2['state']);self.assertNotIn(p['verifier'],r['url']);self.assertEqual(q['code_challenge_method'],['S256'])
  with self.assertRaises(ValueError):oauth.finish(self.root,dict(state='wrong',code='test'))
  self.assertEqual(oauth.status(r['ticket'])['status'],'pending')
 def test_cancel_and_expiry_stop_code_exchange(self):
  r,p=self.begin();oauth.status(r['ticket'],cancel=True)
  with patch('oauth_login.http_json') as remote:
   with self.assertRaises(ValueError):oauth.finish(self.root,dict(state=p['state'],code='test'))
   remote.assert_not_called()
  r,p=self.begin();p['created']=time.time()-601
  self.assertEqual(oauth.status(r['ticket'])['status'],'expired')
  self.assertNotIn('verifier',oauth.ATTEMPTS[r['ticket']])
 def test_openrouter_login_persists_private_key_and_single_use(self):
  r,p=self.begin()
  with patch('oauth_login.http_json',return_value={'key':'secret-oauth-key'}),patch('connections.discover',return_value=['chat-model']):oauth.finish(self.root,dict(state=p['state'],code='test'))
  config=ai.public_config(self.root);self.assertEqual(config['authType'],'oauth');self.assertNotIn('secret-oauth-key',json.dumps(config));self.assertNotIn('oauth',config)
  self.assertEqual(oauth.status(r['ticket'])['status'],'connected')
  self.assertEqual(ai.read_config(self.root)['key'],'secret-oauth-key')
  if os.name=='posix':self.assertEqual(ai.config_path(self.root).stat().st_mode&0o777,0o600)
  with self.assertRaises(ValueError):oauth.finish(self.root,dict(state=p['state'],code='test'))
 def test_error_callback_does_not_exchange_or_save(self):
  r,p=self.begin()
  with patch('oauth_login.http_json') as remote:
   with self.assertRaises(ValueError):oauth.finish(self.root,dict(state=p['state'],error='access_denied'))
   remote.assert_not_called()
  self.assertFalse(ai.public_config(self.root)['connections'])
 def test_policy_denial_is_actionable_and_never_retried(self):
  r,p=self.begin()
  with patch('oauth_login.http_json') as remote:
   with self.assertRaises(ValueError):oauth.finish(self.root,dict(state=p['state'],error='access_denied',error_code='3p_delegated_access_policy_denied'))
   remote.assert_not_called()
  result=oauth.status(r['ticket']);self.assertEqual(result['errorCode'],'policy_denied');self.assertIn('administrador',result['message']);self.assertFalse(ai.public_config(self.root)['connections'])
 def test_google_requires_own_client_and_uses_project(self):
  with self.assertRaises(ValueError):self.begin('google')
  oauth.save_google(self.root,dict(clientId='app.apps.googleusercontent.com',clientSecret='secret-client',project='project-test'))
  r,p=self.begin('google');self.assertNotIn('secret-client',r['url']);self.assertNotIn('secret-client',json.dumps(ai.public_config(self.root)))
  self.assertEqual(p['project'],'project-test')
  h=oauth.request_headers(dict(authType='oauth',oauth={'project':'project-test'}),'token')
  self.assertEqual(h,{'Authorization':'Bearer token','x-goog-user-project':'project-test'})
 def test_chatgpt_rejects_missing_plan_scope(self):
  with self.assertRaises(ValueError):oauth.credentials(dict(access_token='secret',scope='openid email'),dict(kind='chatgpt',client='oaiapp_test'))
 def test_new_account_ignores_pending_workspace_registration(self):
  store=ai.read_store(self.root)
  store['unverifiedChatgptClient']='oaiapp_other_workspace'
  ai.write_store(self.root,store)
  with patch('oauth_login.openai_discovery',return_value={'authorization_endpoint':'https://auth.openai.com/api/accounts/authorize'}):
   _,pending=self.begin('chatgpt')
  self.assertEqual(pending['client'],'dynamic_agent_client')
 def test_chatgpt_registration_uses_issued_client_and_keeps_identity(self):
  metadata=dict(authorization_endpoint='https://auth.openai.com/api/accounts/authorize',token_endpoint='https://auth.openai.com/api/accounts/oauth/token',jwks_uri='https://auth.openai.com/jwks',issuer=oauth.OPENAI_ISSUER)
  with patch('oauth_login.openai_discovery',return_value=metadata):r,p=self.begin('chatgpt')
  host=ai.read_store(self.root)['oauthHostId'];self.assertEqual(p['client'],'dynamic_agent_client')
  tokens=dict(access_token='access-secret',refresh_token='refresh-secret',id_token='id-secret',scope='openid chatgpt.tokens.use.direct',expires_in=3600)
  claims=dict(sub='account-1',iss=oauth.OPENAI_ISSUER,email='test@example.com')
  with patch('oauth_login.http_json',return_value=tokens) as remote,patch('oauth_login.identity',return_value=claims),patch('connections.discover',return_value=['gpt-test']):oauth.finish(self.root,dict(state=p['state'],code='code',client_id='oaiapp_test'))
  self.assertEqual(remote.call_args.args[1]['client_id'],'oaiapp_test');self.assertEqual(ai.read_store(self.root)['oauthHostId'],host)
  public=json.dumps(ai.public_config(self.root));self.assertNotIn('secret',public);self.assertIn('test@example.com',public)
 def test_refresh_rotates_and_preserves_refresh_token_when_omitted(self):
  row=dict(id='one',name='Google',enabled=True,provider='gemini',model='test',endpoint=ai.PRESETS['gemini'],key='',authType='oauth',oauth=dict(kind='google',clientId='app',project='project-test',accessToken='expired-secret',refreshToken='refresh-secret',expiresAt=0,scope='scope',subject='account-1',issuer='https://accounts.google.com'))
  ai.write_store(self.root,dict(connections=[row],selected='one'))
  with patch('oauth_login.http_json',return_value=dict(access_token='fresh-secret',expires_in=3600)) as remote:
   self.assertEqual(oauth.access_token(self.root,row),'fresh-secret');self.assertEqual(oauth.access_token(self.root,row),'fresh-secret');self.assertEqual(remote.call_count,1)
  current=ai.read_config(self.root);self.assertEqual(current['oauth']['refreshToken'],'refresh-secret');self.assertNotIn('secret',json.dumps(ai.public_config(self.root)))
 def test_stream_requires_completed_and_rejects_quota_error(self):
  def stream(events):return iter((('data: '+json.dumps(e)+'\n\n').encode() for e in events))
  # HTTP iteration yields individual lines, as a real HTTPResponse does.
  def lines(events):return iter(b''.join(stream(events)).splitlines(keepends=True))
  good=[{'type':'response.output_text.delta','delta':'Resposta'},{'type':'response.completed'}]
  self.assertEqual(ai.read_responses_stream(lines(good)),'Resposta')
  with self.assertRaises(ValueError):ai.read_responses_stream(lines(good[:1]))
  with self.assertRaises(ValueError):ai.read_responses_stream(lines([{'type':'response.incomplete','response':{'error':None}}]))
  with self.assertRaises(ValueError):ai.read_responses_stream(lines([{'type':'response.failed','response':{'error':{'code':'subscription_sharing_usage_limit_exceeded'}}}]))
 def test_api_key_gpt_uses_responses_and_requires_completed(self):
  ai.save_config(self.root,dict(provider='compatible',model='gpt-6.2-sol',key='test-private'))
  response=MagicMock();response.__enter__.return_value.read.return_value=json.dumps(dict(status='completed',output=[dict(type='message',content=[dict(type='output_text',text='Resposta final')])])).encode();opener=MagicMock();opener.open.return_value=response
  with patch('ai_service.urllib.request.build_opener',return_value=opener):self.assertEqual(ai.complete(self.root,'Pergunta'),'Resposta final')
  req=opener.open.call_args.args[0];self.assertTrue(req.full_url.endswith('/responses'));self.assertFalse(json.loads(req.data)['store'])
 def test_cancel_during_remote_exchange_prevents_saving(self):
  r,p=self.begin()
  def remote(*args,**kwargs):oauth.status(r['ticket'],cancel=True);return {'key':'cancelled-secret'}
  with patch('oauth_login.http_json',side_effect=remote),patch('connections.discover',return_value=['chat-model']):
   with self.assertRaises(ValueError):oauth.finish(self.root,dict(state=p['state'],code='test'))
  self.assertFalse(ai.public_config(self.root)['connections'])
 def test_identity_checks_signature_issuer_audience_nonce_and_expiry(self):
  import jwt
  from cryptography.hazmat.primitives.asymmetric import rsa
  private=rsa.generate_private_key(public_exponent=65537,key_size=2048);key=json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(private.public_key()));key['kid']='test'
  claims=dict(iss=oauth.OPENAI_ISSUER,aud='client',sub='subject',iat=int(time.time()),exp=int(time.time())+300,nonce='nonce')
  def token(overrides=None):return jwt.encode(claims|dict(overrides or {}),private,algorithm='RS256',headers={'kid':'test'})
  metadata={'jwks_uri':'https://auth.openai.com/jwks'}
  with patch('oauth_login.http_json',return_value={'keys':[key]}):
   self.assertEqual(oauth.identity(token(),'client','nonce','chatgpt',metadata)['sub'],'subject')
   for overrides in [{'aud':'other'},{'iss':'https://evil.example'},{'nonce':'wrong'},{'exp':1}]:
    with self.subTest(overrides=overrides),self.assertRaises(ValueError):oauth.identity(token(overrides),'client','nonce','chatgpt',metadata)
   forged=jwt.encode(claims,'wrong-secret',algorithm='HS256',headers={'kid':'test'})
   with self.assertRaises(ValueError):oauth.identity(forged,'client','nonce','chatgpt',metadata)
if __name__=='__main__':unittest.main()
