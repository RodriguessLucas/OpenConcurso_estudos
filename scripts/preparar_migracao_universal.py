#!/usr/bin/env python3
"""Prepare a separate database for validation; never modify the running DB."""
import argparse,json,sqlite3,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import universal_store as store

def prepare(source,destination):
 source=Path(source).resolve();destination=Path(destination).resolve()
 if source==destination:raise ValueError('Destino deve ser separado do banco em uso.')
 if not source.is_file():raise ValueError('Banco de origem não encontrado.')
 # Read-only URI prevents accidental creation or modification of the source.
 c=sqlite3.connect(source.as_uri()+'?mode=ro',uri=True)
 try:store.snapshot(c,destination)
 finally:c.close()
 migrated=store.connect(destination)
 try:
  row=migrated.execute('SELECT json FROM estado WHERE id=1').fetchone()
  if not row:raise ValueError('Estado principal ausente na cópia.')
  store.initialize(migrated);store.import_legacy(migrated,json.loads(row[0]))
  if migrated.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise ValueError('Falha na integridade da cópia.')
 finally:migrated.close()
 return destination

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('destination');args=p.parse_args()
 try:prepare(args.source,args.destination)
 except (ValueError,sqlite3.Error,FileExistsError) as e:p.exit(1,str(e)+'\n')
 print('Cópia preparada e validada. O banco em uso não foi alterado.')
