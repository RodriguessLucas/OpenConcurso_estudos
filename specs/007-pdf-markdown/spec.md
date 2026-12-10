# PDFs como fontes de estudo e Markdown — 0.4.0

## Aceite

- PDF importado por arquivo ou URL é preservado, validado e colocado na fila local de conversão sem aguardar a extração completa.
- Conversão persistida em segundo plano: aguardando, processando, pronto, OCR necessário ou erro; nova tentativa explícita. Reinício retoma tarefas interrompidas e hashes evitam duplicatas.
- Markdown por página e texto original de extração, sem inventar conteúdo de imagens/tabelas/código. Páginas sem texto são sinalizadas, sem prometer OCR.
- Biblioteca e Inserir conteúdos mostram status, permitem abrir/baixar Markdown e repetir falhas. Não bloqueiam formulários enquanto a conversão trabalha.
- IA usa Markdown convertido quando disponível e mantém citações do PDF e página original; permissões de envio ao provedor permanecem vigentes. Extração de questões continua exigindo conferência e gabarito; não é geração automática.
- PDFs legados cadastrados também são enfileirados em segundo plano. Arquivos fora do catálogo não são varridos.
- Restaurar backup é bloqueado enquanto existem conversões ativas. Backup completo inclui derivados privados no acervo; nenhuma credencial é copiada.

## Conteúdos desta entrega

Identificar as duas amostras enviadas e reunir referências gratuitas disponibilizadas por editoras/autores/instituições. Guardar originais, Markdown e manifesto local com URL, autoria, tipo (amostra/completo), limites e hash. Não fundir arquivos de autores diferentes como se fossem um livro oficial nem completar artificialmente amostras. Material comercial e derivações permanecem somente em dados/.

## Compatibilidade

Sem migração SQLite. Fila/cache privados em dados/acervo/markdown; textos antigos continuam como fallback. A conversão é heurística com Poppler, sem chamada paga; não equivale a leitura visual ou validação de qualidade pedagógica. Originais, IDs, respostas e gabaritos não mudam.

## Validação

Testes cobrem upload assíncrono, originais intactos, cache e retomada, erros e nova tentativa, PDF sem texto, código/tabelas, referências por página, bloqueio de backup durante conversão, leitura/download HTTP e isolamento de caminhos privados. Interface testada para atualização sem perder rascunhos, leitor Markdown sanitizado e nova tentativa. Coleção local: oito PDFs (422 páginas), todos convertidos; duas amostras verificadas por SHA-256 contra os arquivos enviados. Nenhum conteúdo pessoal ou chave incluído nos commits.
