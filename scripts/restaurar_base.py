#!/usr/bin/env python3
"""Restaura um backup SQLite particular, com o aplicativo previamente encerrado."""
import argparse,sqlite3,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def copy_database(source,target):
 with sqlite3.connect(source.as_uri()+'?mode=ro',uri=True) as src:
  dst=sqlite3.connect(target)
  try:src.backup(dst)
  finally:dst.close()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('backup',type=Path,help='Caminho de um backup local privado');parser.add_argument('--substituir',action='store_true');args=parser.parse_args()
 source=args.backup.expanduser().resolve();target=ROOT/'dados/estudos.sqlite3'
 if source==target.resolve():parser.error('Escolha um arquivo de backup diferente do banco em uso.')
 if not source.is_file():parser.error('Backup local não encontrado.')
 if target.exists():
  if not args.substituir:parser.error('O banco já existe. Encerre o app e use --substituir para preservar uma cópia e restaurar.')
  folder=ROOT/'dados/backups';folder.mkdir(exist_ok=True);backup=folder/(datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-antes-restauracao.sqlite3');copy_database(target,backup);print('Base anterior preservada em',backup)
 copy_database(source,target);print('Base restaurada em',target)
if __name__=='__main__':main()
