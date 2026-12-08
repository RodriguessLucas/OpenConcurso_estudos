#!/usr/bin/env python3
"""Cria/atualiza o banco local a partir dos seeds oficiais, preservando dados pessoais."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sistema'))
import servidor
if __name__=='__main__':
 result=servidor.read();count=sum(q.get('official') is True for q in result['data']['questions'])
 print(f'Seeds aplicados: {count} questões oficiais disponíveis. Dados locais preservados.')
