# Localizar, ler e estudar conteúdos — 0.5.0

## Entrega e aceite

1. Conferir o último edital de TI encontrado em fontes oficiais do BNB (2022, perfil Desenvolvimento), separando-o de pré-edital comercial e do concurso bancário 2024. Avaliar teoria e prática separadamente; ocorrência lexical não comprova cobertura completa.
2. Busca local global por termos no texto dos materiais, com tipo (referências/provas/todos), formato, trechos, título e página física do PDF. Abrir original em #page=N ou ler a página formatada no sistema; não inventar páginas para HTML/TXT.
3. Acesso direto na Biblioteca, assunto, programa e atividade da trilha, preservando o cronômetro e o contexto. Conteúdo sem vínculo oferece busca; não exige configurar vínculos antes de estudar. Resultados não são automaticamente aprovados como fontes adequadas.
4. Leitura interna para PDF convertido, HTML/texto cadastrado e guias Markdown. Material permanece particular. Conversão em lote enfileira todos os PDFs cadastrados e expõe pendências/erros; não varre arquivos avulsos.
5. IA pode preparar guia Markdown a partir de trechos selecionados e fontes HTTPS públicas escolhidas, citando IDs de fontes verificáveis. Exige conexão e consentimento explícito de envio, prévia e confirmação antes de salvar como conteúdo próprio gerado por IA. Originais e gabaritos não mudam. Internet não significa fonte oficial ou conteúdo validado.
6. Não enviar chaves, banco, conversas ou documentos pessoais ao Git. Branches/commits por responsabilidade, testes de filtros/páginas/fontes, validação de interface e Docker.

## Dados e compatibilidade

Sem migração SQLite. Índice lexical temporário local invalidado por versão/mtime dos textos; documentos originais e derivados continuam em dados/acervo. Guias e suas fontes ficam em rascunhos privados e são importados pela API de acervo depois de revisão. Nenhuma chamada de IA automática na conversão ou na busca local.

## Validação e limitações observadas

- Acervo pessoal: 66 PDFs e 48 HTMLs/textos preparados em Markdown, sem falha; quatro referências sem arquivo local não são conversíveis. Originais preservados.
- Busca real por normalização encontrou o livro Banco de Dados I, com leitura interna da página física 23 e link do PDF. Interface de seleção de fontes e mapa de cobertura conferidos no navegador, com apresentação estreita.
- Testes incluem página exata, filtros, índice invalidado, sumários rebaixados, leitura sanitizada, recortes web, consentimento, referências inválidas recusadas, prévia sem salvar, revisão obrigatória e fluxo HTTP de guia. Chamadas a provedores são simuladas nos testes; não foi consumida a conexão particular do usuário.
- A conferência de cobertura usa o último edital de TI identificado nas fontes oficiais consultadas (2022); não certifica exaustividade pedagógica. Não há OCR nem transcrição automática de diagramas.
