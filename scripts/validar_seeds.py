#!/usr/bin/env python3
"""Valida somente arquivos públicos; nunca lê o SQLite ou credenciais."""
import sys,json,hashlib,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'sistema'))
import seeding
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--atualizar-manifesto',action='store_true');args=parser.parse_args()
 rows=seeding.official_questions(ROOT);topics=seeding.topics(ROOT)
 manifest=dict(version=1,description='Dados públicos de referência. Sem progresso, credenciais ou questões próprias.',officialQuestions=len(rows),topics=len(topics),files={name:hashlib.sha256((ROOT/'seeds'/name).read_bytes()).hexdigest() for name in ['questoes.json','conteudos.json','biblioteca.json']})
 external=ROOT/'seeds/referencias_externas.json'
 if external.exists():
  refs=json.loads(external.read_text());assert isinstance(refs.get('items'),list) and all(x.get('source')=='https://github.com/programacaodinamica/edital-bb' and isinstance(x.get('url'),str) and x['url'].startswith(('https://','http://')) for x in refs['items']);manifest['externalReferences']=len(refs['items']);manifest['files']['referencias_externas.json']=hashlib.sha256(external.read_bytes()).hexdigest()
 if args.atualizar_manifesto:(ROOT/'seeds/manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 elif json.loads((ROOT/'seeds/manifest.json').read_text())!=manifest:raise SystemExit('Manifesto desatualizado. Confira a origem pública e execute --atualizar-manifesto.')
 print('Seed válido: somente questões oficiais e tópicos iniciais, sem registros do banco local.')
