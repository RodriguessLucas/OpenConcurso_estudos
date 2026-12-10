# PDFs e leitura em Markdown — 0.4.0

Em **Inserir conteúdos**, envie um PDF ou importe uma URL HTTPS pública. O app valida e preserva o original, cadastra o material e inicia a conversão local em segundo plano. Não exige conexão de IA, chave ou pagamento.

Na **Biblioteca** e em **Inserir conteúdos**, o indicador acompanha fila, processamento, conclusão, ausência de texto ou erro. Quando pronto, use **Ler Markdown** para abrir a leitura formatada ou **Baixar .md** para guardar o texto completo. Os indicadores atualizam sem recarregar os formulários. Falhas permitem nova tentativa.

## Como o conteúdo chega à IA

A referência selecionada no chat, as propostas de organização de concursos e a busca local passam a utilizar o Markdown disponível. Citações da busca local apontam para o PDF e a página original. Trechos enviados continuam sujeitos às permissões e limites do recurso utilizado; não há envio automático de todos os documentos ao provedor. A conversão não cria questões, gabaritos nem resumos por conta própria.

Na extração de questões, o texto por página permanece fiel à extração do original, com conferência das páginas e imagens. Salvar questões continua exigindo revisão humana.

## Dados, fila e recuperação

- Originais importados: `dados/acervo/<id>/original.pdf`.
- Derivados: `dados/acervo/markdown/<sha256>/documento.md`, `pages.json` e `status.json`.
- Dois trabalhadores locais executam Poppler; SHA-256 evita refazer conversões idênticas.
- PDFs já cadastrados também entram na fila quando a biblioteca é consultada. Tarefas interrompidas são retomadas na próxima consulta após reiniciar.
- Backup completo em Configurações inclui originais e derivados. Exportação e restauração pedem para aguardar enquanto há conversões ativas.
- Sem migração SQLite, alteração dos seeds, perda de respostas ou modificação dos PDFs. Textos de extrações antigas continuam como fallback enquanto necessário.
- Arquivos e estados de conversão são privados em `dados/`, ignorados pelo Git e pelo contexto de build Docker.

## Qualidade e limites

A extração é heurística, baseada em `pdfinfo` e `pdftotext -layout`. Títulos simples e parágrafos são reorganizados; código e tabelas alinhadas podem ser preservados em blocos de texto. Cada página mantém seu marcador. Não existe OCR, interpretação de diagramas, reconhecimento matemático nem reconstrução garantida de tabelas ou colunas.

Páginas sem texto selecionável são listadas no status. PDFs inteiramente digitalizados ficam como **precisa de OCR/transcrição**. Fórmulas e figuras exigem consulta ao original. A conversão não certifica a correção editorial, atualização ou cobertura do edital.

Upload: PDF de até 12 MB e 250 páginas. Conversão de documentos legados: até 2000 páginas, 4 milhões de caracteres e 60 segundos de extração. A prévia no modal mostra até 60 mil caracteres; o download contém o Markdown completo.

## Fontes gratuitas

Prefira editais e provas das bancas, bibliotecas institucionais e materiais disponibilizados pelo autor/editor. Registre autoria, URL, data/edição, condição de amostra e hash junto dos arquivos locais. Uma amostra não equivale à apostila integral; preserve essa distinção no título e no planejamento de estudos.

Exemplos de fontes: [ProEdu/RNP](https://proedu.rnp.br/), [Cartilha do CERT.br](https://cartilha.cert.br/fasciculos/) e [Guia oficial do Scrum](https://scrumguides.org/download.html). Coleções pessoais e amostras comerciais não acompanham o repositório nem os seeds.
