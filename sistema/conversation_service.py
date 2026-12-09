"""Conversas duráveis, sem truncar mensagens armazenadas ao limitar contexto."""
import json,threading
import catalog_service as cat,universal_store as store
LOCK=threading.RLock()
def handle(c,body):
 action=body.get('action');cid=cat.text(body.get('id'));c.row_factory=__import__('sqlite3').Row
 with LOCK,c:
  if action=='chat-list':return {'conversations':cat.rows(c,'SELECT * FROM conversations ORDER BY rowid DESC')}
  if action=='chat-new':
   plan=body.get('plan') or None
   if plan:cat.require(c,'study_plans',plan)
   cid=cat.uid();c.execute('INSERT INTO conversations(id,plan_id,title) VALUES(?,?,?)',(cid,plan,cat.text(body.get('title')) or 'Nova conversa'))
  else:cat.require(c,'conversations',cid)
  if action=='chat-update':c.execute('UPDATE conversations SET title=?,archived_at=?,revision=revision+1 WHERE id=?',(cat.text(body.get('title')) or 'Conversa',None if body.get('restore') else store.timestamp() if body.get('archive') else None,cid))
  if action=='chat-save':
   conv=cat.require(c,'conversations',cid)
   if body.get('revision')!=conv['revision']:raise ValueError('Conversa mudou em outra aba. Reabra antes de salvar.')
   messages=body.get('messages')
   if not isinstance(messages,list) or len(messages)>10000:raise ValueError('Mensagens inválidas.')
   clean=[]
   for m in messages:
    if not isinstance(m,dict) or m.get('role') not in ['user','assistant','notice'] or not isinstance(m.get('content'),str) or len(m['content'])>100000:raise ValueError('Mensagem inválida.')
    clean.append(m)
   c.execute('DELETE FROM messages WHERE conversation_id=?',(cid,))
   for pos,m in enumerate(clean):c.execute('INSERT INTO messages VALUES(?,?,?,?,?,?)',(cat.uid(),cid,pos,m['role'],m['content'],store.encode(m.get('meta',{}))))
   c.execute('UPDATE conversations SET revision=revision+1 WHERE id=?',(cid,))
  return {'conversation':cat.require(c,'conversations',cid),'messages':[{'role':m['role'],'content':m['content'],'meta':json.loads(m['payload'])} for m in cat.rows(c,'SELECT * FROM messages WHERE conversation_id=? ORDER BY position',(cid,))]}
