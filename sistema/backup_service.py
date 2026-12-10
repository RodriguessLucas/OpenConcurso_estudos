"""Pacote privado de banco/acervo; credenciais são excluídas e preservadas no restore."""
import base64,hashlib,io,json,os,shutil,sqlite3,tempfile,zipfile
from pathlib import Path,PurePosixPath
import universal_store as store
import pdf_markdown

def recover(root):
 folder=root/'dados';journal=folder/'backups/restore-journal.json'
 if not journal.is_file():return
 data=json.loads(journal.read_text());old=Path(data['old']).resolve();allowed=(folder/'backups').resolve()
 if not old.is_relative_to(allowed) or old.name!='old':raise ValueError('Journal de restauração inválido.')
 for name in sorted(ALLOWED):
  dst=folder/name;saved=old/name
  if saved.exists():
   if dst.exists():shutil.rmtree(dst) if dst.is_dir() else dst.unlink()
   os.replace(saved,dst)
  elif not data['existed'].get(name) and dst.exists():
   shutil.rmtree(dst) if dst.is_dir() else dst.unlink()
 journal.unlink()

ALLOWED={'estudos.sqlite3','acervo','concursos','referencias'}
MAX_EXPANDED=300_000_000

def export(root,db):
 if pdf_markdown.active(root):raise ValueError('Aguarde as conversões de PDF antes de exportar o backup completo.')
 folder=root/'dados';backups=folder/'backups';backups.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=backups) as td:
  snapshot=Path(td)/'estudos.sqlite3'
  source=sqlite3.connect(db)
  try:store.snapshot(source,snapshot)
  finally:source.close()
  entries={'estudos.sqlite3':snapshot}
  for name in ALLOWED-{'estudos.sqlite3'}:
   for p in (folder/name).rglob('*'):
    if p.is_symlink():raise ValueError('Backup não aceita links simbólicos.')
    if p.is_file():entries[p.relative_to(folder).as_posix()]=p
  if sum(p.stat().st_size for p in entries.values())>MAX_EXPANDED:raise ValueError('Pacote excede 300 MB. Faça cópia privada com o app fechado.')
  manifest={'version':2,'files':{name:hashlib.sha256(p.read_bytes()).hexdigest() for name,p in entries.items()},'credentials':False}
  stream=io.BytesIO()
  with zipfile.ZipFile(stream,'w',zipfile.ZIP_DEFLATED) as z:
   z.writestr('manifest.json',json.dumps(manifest))
   for name,p in entries.items():z.write(p,name)
  return stream.getvalue()

def inspect(payload):
 try:z=zipfile.ZipFile(io.BytesIO(payload))
 except zipfile.BadZipFile:raise ValueError('Pacote ZIP inválido.') from None
 infos=z.infolist();names=[i.filename for i in infos]
 if len(infos)>20000 or len(set(names))!=len(names) or sum(i.file_size for i in infos)>MAX_EXPANDED:raise ValueError('Pacote excede limites ou repete arquivos.')
 for i in infos:
  p=PurePosixPath(i.filename)
  if p.is_absolute() or '..' in p.parts or '\\' in i.filename or not p.parts or ((i.external_attr>>16)&0o170000)==0o120000:raise ValueError('Caminho inseguro no pacote.')
  if i.filename!='manifest.json' and p.parts[0] not in ALLOWED:raise ValueError('Arquivo fora do escopo de backup.')
 try:manifest=json.loads(z.read('manifest.json'))
 except (KeyError,ValueError):raise ValueError('Manifesto inválido.') from None
 if manifest.get('version')!=2 or manifest.get('credentials') is not False or not isinstance(manifest.get('files'),dict):raise ValueError('Versão de backup inválida.')
 if set(manifest['files'])!=set(names)-{'manifest.json'} or 'estudos.sqlite3' not in names:raise ValueError('Lista de arquivos não corresponde ao manifesto.')
 for name,digest in manifest['files'].items():
  if hashlib.sha256(z.read(name)).hexdigest()!=digest:raise ValueError('Integridade do arquivo inválida.')
 return z,manifest

def restore(root,db,payload,reviewed=False):
 if pdf_markdown.active(root):raise ValueError('Aguarde as conversões de PDF antes de restaurar o backup.')
 z,manifest=inspect(payload);folder=root/'dados';backups=folder/'backups';backups.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=backups) as td:
  stage=Path(td)/'new';stage.mkdir();old=Path(td)/'old';old.mkdir()
  for name in manifest['files']:
   target=stage/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(z.read(name));target.chmod(0o600)
  test=sqlite3.connect(stage/'estudos.sqlite3')
  try:
   if test.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise ValueError('Banco inválido.')
   row=test.execute('SELECT json FROM estado WHERE id=1').fetchone()
   if not row:raise ValueError('Banco sem estado.')
   import servidor
   servidor.validate(json.loads(row[0]))
   if test.execute("SELECT 1 FROM sqlite_master WHERE name='schema_migrations'").fetchone():
    if [r[0] for r in test.execute('SELECT version FROM schema_migrations ORDER BY version')]!=[store.SCHEMA_VERSION]:raise ValueError('Versão de esquema não suportada por este aplicativo.')
   if test.execute('PRAGMA foreign_key_check').fetchone():raise ValueError('Banco com referências inválidas.')
   count=len(json.loads(row[0])['questions'])
  except sqlite3.Error:raise ValueError('Banco incompatível.') from None
  finally:test.close()
  if not reviewed:return {'files':len(manifest['files']),'questions':count,'notice':'Restaurar substituirá banco, acervo, mapas e conversas. Conexões atuais serão preservadas.'}
  # A recovery ZIP is durable before any mutation. In-process rollback covers failures.
  recovery=backups/('antes-restauracao-'+store.timestamp().replace(':','-')+'.zip');recovery.write_bytes(export(root,db));recovery.chmod(0o600)
  moved=[];journal=backups/'restore-journal.json'
  journal.write_text(json.dumps({'old':str(old.resolve()),'existed':{name:(folder/name).exists() for name in ALLOWED}}));journal.chmod(0o600)
  try:
   for name in sorted(ALLOWED):
    dst=folder/name;incoming=stage/name
    if dst.is_symlink():raise ValueError('Destino inseguro.')
    if dst.exists():os.replace(dst,old/name)
    moved.append(name)
    if incoming.exists():os.replace(incoming,dst)
  except Exception:
   for name in reversed(moved):
    dst=folder/name
    if dst.exists():shutil.rmtree(dst) if dst.is_dir() else dst.unlink()
    if (old/name).exists():os.replace(old/name,dst)
   journal.unlink(missing_ok=True)
   raise
  journal.unlink(missing_ok=True)
 return {'restored':True,'questions':count,'notice':'Backup restaurado. Recarregue o aplicativo. Conexões atuais foram preservadas.'}
