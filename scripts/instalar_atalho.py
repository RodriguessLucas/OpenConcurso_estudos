#!/usr/bin/env python3
"""Gera um atalho Linux local; não inicia Docker nem altera o menu do sistema."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def quoted(value):
    # Desktop Entry: percentuais literais e caracteres reservados no argumento Exec.
    return '"' + str(value).replace('\\', '\\\\').replace('"', '\\"').replace('`', '\\`').replace('$', '\\$').replace('%', '%%') + '"'

def main():
    target = ROOT / 'oConcurso.desktop'
    target.write_text('\n'.join([
        '[Desktop Entry]', 'Version=1.0', 'Type=Application',
        'Name=OpenConcursos', 'Comment=Estudos de TI e simulados · versão inicial BNB',
        'Exec=' + quoted(ROOT / 'oConcurso'), 'Path=' + str(ROOT),
        'Icon=' + str(ROOT / 'launcher/icone.svg'), 'Terminal=false',
        'Categories=Education;', 'StartupNotify=true', ''
    ]), encoding='utf-8')
    target.chmod(0o755)
    print('Atalho criado:', target)

if __name__ == '__main__':
    main()
