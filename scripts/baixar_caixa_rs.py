"""Cópias públicas dos cadernos da banca. O host espelho fica explícito no catálogo."""
import sys,json,concurrent.futures
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from coletar import download
root=Path(__file__).resolve().parents[1];prefix='https://arquivos.qconcursos.com/prova/'
items=[dict(title='CAIXA 2024 RS TI · Prova oficial caderno 1 (cópia pública)',url=prefix+'arquivo_prova/121041/cesgranrio-2024-caixa-tecnico-bancario-novo-tecnologia-da-informacao-rio-grande-do-sul-prova.pdf',group='provas',source_hosting='Espelho público Qconcursos; documento da Cesgranrio'),dict(title='CAIXA 2024 RS TI · Gabarito oficial alterado em 07-10-2024 (cópia pública)',url=prefix+'arquivo_gabarito/121041/cesgranrio-2024-caixa-tecnico-bancario-novo-tecnologia-da-informacao-rio-grande-do-sul-gabarito.pdf',group='provas',source_hosting='Espelho público Qconcursos; documento da Cesgranrio')]
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:result=list(pool.map(download,items))
p=root/'seeds/biblioteca.json';old=json.loads(p.read_text());merged={x['url']:x for x in old+result};p.write_text(json.dumps(list(merged.values()),ensure_ascii=False,indent=2));print([(x['title'],x['status'],x.get('error')) for x in result])
