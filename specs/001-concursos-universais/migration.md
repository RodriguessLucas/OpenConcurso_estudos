# Migração: estágio de preparação

A fundação implementada em universal_store.py ainda não é chamada pelo servidor.
O JSON permanece a fonte de escrita do aplicativo durante esta etapa. Não há
sincronização contínua de tabelas e JSON: a importação é única por origem/hash e
recusa silenciosa substituição de uma origem já importada com conteúdo diferente.

O esquema introduz concursos, edições, perfis, planos, conteúdos hierárquicos,
programa, materiais, questões/vínculos, atividades, grades, conversas/mensagens,
tarefas e importações. Payloads preservam campos legados enquanto os serviços
normalizados são desenvolvidos. Plano legacy indica contexto não atribuído;
referências desconhecidas ficam no payload, sem vínculos inventados.

Preparação opcional em cópia privada, com aplicativo encerrado para reduzir a
incerteza operacional (a API SQLite de backup garante consistência do arquivo):

```sh
python3 scripts/preparar_migracao_universal.py dados/estudos.sqlite3 dados/migracao-validacao.sqlite3
```

O destino não pode existir. A origem é aberta read-only. A cópia tem modo 0600,
preserva as tabelas existentes e recebe o esquema/importação em transações.
Falha mantém a origem intacta; a cópia incompleta não deve substituir o banco.
Este comando NÃO representa corte de produção e não migra ainda catálogos,
perfis/mapas JSON, arquivos físicos ou chats do navegador. Essas partes e o corte
de escrita aguardam os serviços e testes de integração seguintes.

Recuperação nesta etapa: continuar usando o banco original. Quando houver corte
de produção, será necessário snapshot prévio, coordenação de todas as tarefas e
restauração com versão compatível do aplicativo; não apagar tabelas para simular
rollback.

Verificação inicial: cinco testes de importação idempotente, preservação de
payload/imagens, referências desconhecidas, rejeição de duplicatas, rollback por
falha SQL, ciclos, chaves estrangeiras e snapshot recuperável. Ainda não equivale
à validação completa da migração da base pessoal.
