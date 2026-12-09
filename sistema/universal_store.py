"""Esquema universal e importação de estado legado para validação isolada.

Não ligado automaticamente ao servidor: o corte de escrita só acontece quando
os consumidores forem adaptados. Nenhuma credencial é lida por este módulo.
"""
import datetime
import hashlib
import json
import sqlite3
from pathlib import Path

SCHEMA_VERSION = 1
SCHEMA = (
    'CREATE TABLE schema_migrations(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL)',
    '''CREATE TABLE contests(id TEXT PRIMARY KEY, name TEXT NOT NULL, institute TEXT NOT NULL DEFAULT '', archived_at TEXT, revision INTEGER NOT NULL DEFAULT 0)''',
    '''CREATE TABLE editions(id TEXT PRIMARY KEY, contest_id TEXT NOT NULL REFERENCES contests(id), year INTEGER, status TEXT NOT NULL DEFAULT 'pre_edital', source TEXT, archived_at TEXT)''',
    '''CREATE TABLE profiles(id TEXT PRIMARY KEY, edition_id TEXT NOT NULL REFERENCES editions(id), name TEXT NOT NULL, board TEXT, archived_at TEXT)''',
    '''CREATE TABLE study_plans(id TEXT PRIMARY KEY, profile_id TEXT REFERENCES profiles(id), name TEXT NOT NULL, archived_at TEXT)''',
    '''CREATE TABLE contents(id TEXT PRIMARY KEY, parent_id TEXT REFERENCES contents(id), title TEXT NOT NULL, kind TEXT NOT NULL CHECK(kind IN ('discipline','topic','subtopic')), payload TEXT NOT NULL DEFAULT '{}', CHECK(parent_id IS NULL OR parent_id<>id))''',
    '''CREATE TABLE program_items(id TEXT PRIMARY KEY, plan_id TEXT NOT NULL REFERENCES study_plans(id), content_id TEXT NOT NULL REFERENCES contents(id), parent_id TEXT REFERENCES program_items(id), position INTEGER NOT NULL DEFAULT 0, weight REAL CHECK(weight IS NULL OR weight>=0), weight_confirmed INTEGER NOT NULL DEFAULT 0 CHECK(weight_confirmed IN (0,1)), UNIQUE(plan_id, content_id))''',
    '''CREATE TABLE materials(id TEXT PRIMARY KEY, title TEXT NOT NULL, path TEXT, url TEXT, sha256 TEXT, payload TEXT NOT NULL DEFAULT '{}')''',
    '''CREATE TABLE content_materials(content_id TEXT NOT NULL REFERENCES contents(id), material_id TEXT NOT NULL REFERENCES materials(id), provenance TEXT NOT NULL, PRIMARY KEY(content_id,material_id))''',
    '''CREATE TABLE questions(id TEXT PRIMARY KEY, official INTEGER NOT NULL CHECK(official IN (0,1)), payload TEXT NOT NULL)''',
    '''CREATE TABLE content_questions(content_id TEXT NOT NULL REFERENCES contents(id), question_id TEXT NOT NULL REFERENCES questions(id), provenance TEXT NOT NULL, PRIMARY KEY(content_id,question_id))''',
    '''CREATE TABLE activity(id TEXT NOT NULL, kind TEXT NOT NULL CHECK(kind IN ('attempt','session','review','exam')), plan_id TEXT REFERENCES study_plans(id), content_id TEXT REFERENCES contents(id), question_id TEXT REFERENCES questions(id), occurred_at TEXT, payload TEXT NOT NULL, PRIMARY KEY(kind,id))''',
    '''CREATE TABLE reference_grades(id TEXT PRIMARY KEY, plan_id TEXT NOT NULL REFERENCES study_plans(id), source TEXT NOT NULL, source_hash TEXT NOT NULL, payload TEXT NOT NULL, UNIQUE(plan_id,source_hash))''',
    '''CREATE TABLE grade_entries(id TEXT PRIMARY KEY, grade_id TEXT NOT NULL REFERENCES reference_grades(id), parent_id TEXT REFERENCES grade_entries(id), position INTEGER NOT NULL, kind TEXT NOT NULL, title TEXT NOT NULL, content_id TEXT REFERENCES contents(id), payload TEXT NOT NULL)''',
    '''CREATE TABLE conversations(id TEXT PRIMARY KEY, plan_id TEXT REFERENCES study_plans(id), title TEXT NOT NULL, archived_at TEXT, revision INTEGER NOT NULL DEFAULT 0)''',
    '''CREATE TABLE messages(id TEXT PRIMARY KEY, conversation_id TEXT NOT NULL REFERENCES conversations(id), position INTEGER NOT NULL, role TEXT NOT NULL CHECK(role IN ('user','assistant','notice')), content TEXT NOT NULL, payload TEXT NOT NULL DEFAULT '{}', UNIQUE(conversation_id,position))''',
    '''CREATE TABLE ai_tasks(id TEXT PRIMARY KEY, plan_id TEXT REFERENCES study_plans(id), status TEXT NOT NULL, payload TEXT NOT NULL)''',
    '''CREATE TABLE imports(id TEXT PRIMARY KEY, source TEXT NOT NULL, sha256 TEXT NOT NULL, imported_at TEXT NOT NULL, payload TEXT NOT NULL, UNIQUE(source,sha256))''',
    'CREATE INDEX content_parent ON contents(parent_id)',
    'CREATE INDEX program_order ON program_items(plan_id,parent_id,position)',
    'CREATE INDEX activity_plan ON activity(plan_id,kind,occurred_at)',
    'CREATE INDEX activity_question ON activity(question_id,occurred_at)',
    'CREATE INDEX message_order ON messages(conversation_id,position)',
    'CREATE INDEX grade_order ON grade_entries(grade_id,parent_id,position)',
    'CREATE INDEX task_status ON ai_tasks(status)',
    '''CREATE TRIGGER content_cycle BEFORE UPDATE OF parent_id ON contents
    WHEN NEW.parent_id IS NOT NULL BEGIN
    SELECT RAISE(ABORT,'Ciclo de conteúdos') WHERE NEW.id IN (
    WITH RECURSIVE ancestors(id,parent_id) AS (
    SELECT id,parent_id FROM contents WHERE id=NEW.parent_id
    UNION SELECT c.id,c.parent_id FROM contents c JOIN ancestors a ON c.id=a.parent_id)
    SELECT id FROM ancestors); END''',
)

def timestamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))

def connect(path):
    c = sqlite3.connect(path)
    c.execute('PRAGMA foreign_keys=ON')
    c.execute('PRAGMA busy_timeout=5000')
    return c

def initialize(c):
    """Transactional DDL; don't use executescript (implicit commit)."""
    with c:
        exists = c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='schema_migrations'").fetchone()
        if exists:
            versions = [r[0] for r in c.execute('SELECT version FROM schema_migrations ORDER BY version')]
            if versions != [SCHEMA_VERSION]:
                raise ValueError('Versão do esquema não suportada.')
            return
        c.execute('BEGIN IMMEDIATE')
        for sql in SCHEMA:
            c.execute(sql)
        c.execute('INSERT INTO schema_migrations VALUES(?,?)', (SCHEMA_VERSION,timestamp()))

def snapshot(source, destination):
    """Consistent SQLite backup, never overwrite an existing recovery file."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('xb'):
        pass
    destination.chmod(0o600)
    target = sqlite3.connect(destination)
    try:
        source.backup(target)
        if target.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
            raise ValueError('Snapshot inválido.')
    finally:
        target.close()

def import_legacy(c, data, source='legacy-state'):
    """One-time import. Preserve complete records; never silently resync.

    Activity remains scoped to a legacy plan. Unknown references remain in the
    original payload, without creating invented content or official links.
    """
    digest = hashlib.sha256(encode(data).encode()).hexdigest()
    required = {'topics','questions','attempts','sessions','reviews'}
    if not isinstance(data,dict) or not required.issubset(data):
        raise ValueError('Estado legado inválido.')
    for key in required | {'exams'}:
        rows = data.get(key,[])
        if not isinstance(rows,list) or any(not isinstance(r,dict) or not isinstance(r.get('id'),str) or not r['id'] for r in rows):
            raise ValueError('Registros inválidos: '+key)
        if len({r['id'] for r in rows}) != len(rows):
            raise ValueError('IDs repetidos: '+key)
    with c:
        c.execute('BEGIN IMMEDIATE')
        existing = c.execute('SELECT sha256 FROM imports WHERE source=?', (source,)).fetchone()
        if existing:
            if existing[0] != digest:
                raise ValueError('Origem já importada com outra versão; concilie antes de substituir.')
            return False
        c.execute("INSERT OR IGNORE INTO study_plans(id,name) VALUES('legacy','Estudos anteriores — contexto não atribuído')")
        topics = {t['id'] for t in data['topics']}
        questions = {q['id'] for q in data['questions']}
        for t in data['topics']:
            c.execute('INSERT INTO contents(id,title,kind,payload) VALUES(?,?,?,?)', (t['id'],t['title'],'topic',encode(t)))
        for q in data['questions']:
            c.execute('INSERT INTO questions VALUES(?,?,?)', (q['id'],int(q.get('official') is True),encode(q)))
            if q.get('topic') in topics:
                c.execute('INSERT INTO content_questions VALUES(?,?,?)', (q['topic'],q['id'],'legacy_classification'))
        for key,kind in [('attempts','attempt'),('sessions','session'),('reviews','review'),('exams','exam')]:
            for r in data.get(key,[]):
                c.execute('INSERT INTO activity VALUES(?,?,?,?,?,?,?)', (r['id'],kind,'legacy',r.get('topic') if r.get('topic') in topics else None,r.get('question') if r.get('question') in questions else None,r.get('date') or r.get('due'),encode(r)))
        c.execute('INSERT INTO imports VALUES(?,?,?,?,?)', ('legacy:'+digest,source,digest,timestamp(),encode({'counts':{k:len(data.get(k,[])) for k in required|{'exams'}}})))
        if c.execute('PRAGMA foreign_key_check').fetchone():
            raise ValueError('Vínculo inválido na migração.')
    return True
