# Chat com ações contextuais — 0.3.1

## Cenários e aceite

1. Pedido do print: preparar simulado BNB para Desenvolvimento com quatro questões por área. Usar exclusivamente IDs existentes válidos, incluir conhecimentos gerais compartilhados, excluir Infraestrutura específica e anuladas, mostrar distribuição e insuficiências. Abrir Simulados com título, duração, correção e seleção exata preenchidos. O relógio começa apenas em Iniciar simulado.
2. Consultar estatísticas pessoais: calcular a partir de tentativas, sessões, revisões e simulados reais, explicitar período e repetições, oferecer relatório com o mesmo contexto. Ausência de dados não vira zero fictício de domínio. Filtros de órgão/cargo/período devem ser iguais no resumo e na página.
3. Gerar novas questões: encaminhar ao fluxo existente de geração e qualidade, com quantidade/assunto/material/erros do pedido. Rascunhos do banco próprio, revisão obrigatória e ação para abrir revisão. Não transformar geração em busca de itens oficiais.
4. Linguagem natural: extrair intenção, entidades e limites; não converter toda a frase em termos de busca. Instituição/cargo/banca são filtros de metadados, não palavras obrigatórias no enunciado. Pedidos ambíguos pedem esclarecimento ou apresentam o escopo assumido.
5. IA pode propor apenas ações estruturadas permitidas. Servidor valida limites, filtros e IDs; não aceita SQL, URLs de navegação ou IDs inventados. Mensagens de histórico são contexto, não autorização para mutações.
6. Cada pedido/resultado fica na sua aba, com carregamento e botão de ação. Conclusões de outra aba não navegam automaticamente. Seleções antigas são revalidadas antes de abrir.

## Persistência e privacidade

Sem migração: metadados das ações no histórico existente, privado. Preparar simulado não grava execução nem altera respostas. Estatísticas são calculadas localmente. Geração usa integração existente e mantém critérios de qualidade. Não publicar banco, chaves, conversas ou dados pessoais; só fixtures sintéticas e seeds oficiais nos testes.

## Entregas

- Branch codex/chat-acoes-contextuais: interpretação, seleção distribuída e estatísticas.
- Integração da navegação e revisão em commit próprio.
- Testes, documentação, Docker e versão em commits próprios.

## Validação da entrega

Implementados e exercitados os cenários 1–6: testes de serviço, seeds oficiais, HTTP e navegação em DOM. No navegador, o pedido original preparou 35 itens de nove áreas com aviso de insuficiência e abriu a página com 45 minutos quando solicitado. Consulta de 30 dias abriu relatório com o período correspondente. Geração e qualidade são verificadas com provedor simulado, sem chamadas pagas. Captura pública usa só dados de demonstração. Não houve migração nem exportação do banco pessoal.
