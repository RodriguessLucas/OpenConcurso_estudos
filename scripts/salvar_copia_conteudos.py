"""Cópia material dos arquivos de estudo, mantendo o índice com origem e integridade."""
from pathlib import Path
import shutil,json,hashlib
root=Path(__file__).resolve().parents[1];dest=root/'conteudos';dest.mkdir(exist_ok=True)
for folder in ['provas','referencias','questoes']:
 shutil.copytree(root/'materiais'/folder,dest/folder,dirs_exist_ok=True)
shutil.copy2(root/'seeds/biblioteca.json',dest/'fontes.json');shutil.copy2(root/'seeds/questoes.json',dest/'questoes-extraidas.json')
for file in root.glob('dossi*.md'):shutil.copy2(file,dest/file.name)
for file in ['GUIA_DE_ESTUDO.md','CATALOGO.md']:
 if (root/file).exists():shutil.copy2(root/file,dest/file)
for item in json.loads((dest/'fontes.json').read_text()):
 if item['status']=='baixado':
  path=dest/Path(item['path']).relative_to('materiais')
  assert path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256'],path
print('Cópia dos materiais e questões concluída e conferida em',dest)
