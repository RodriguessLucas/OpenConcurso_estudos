# Seeds públicos do oConcurso

- `questoes.json`: apenas questões oficiais extraídas dos cadernos e gabaritos de referência, com a origem de cada item. Não contém questões próprias nem geradas por IA.
- `conteudos.json`: tópicos iniciais, sem andamento ou notas pessoais.
- `biblioteca.json`: catálogo público de provas, gabaritos e materiais.
- `manifest.json`: contagens e hashes dos arquivos públicos.

O executável executa `docker compose up -d --build`. O Compose monta este diretório somente para leitura, e o backend aplica os seeds ao iniciar. Sem banco, cria `dados/estudos.sqlite3` com o estado de estudo vazio. Se o banco já existe, incorpora novos IDs oficiais e atualiza seus campos canônicos, mantendo questões próprias, tentativas, sessões, simulados, favoritas, anotações e análises salvas.

O diretório `dados/` inteiro é privado, ignorado pelo Git e excluído do contexto de build. A única entrada versionada nele é `.gitkeep`, para criar o diretório vazio no clone. A imagem recebe os seeds JSON, nunca um SQLite pronto, chaves ou dados de estudo. Não copie nem exporte o SQLite para este diretório.

Validação: `python3 scripts/validar_seeds.py`. Depois de atualizar exclusivamente fontes públicas, revise os arquivos e atualize o manifesto com `python3 scripts/validar_seeds.py --atualizar-manifesto`.

Aplicação explícita sem abrir a janela: `python3 scripts/aplicar_seeds.py`. Ela também ocorre automaticamente na inicialização normal. Os JSONs do seed não são escritos pelo aplicativo durante o estudo.
