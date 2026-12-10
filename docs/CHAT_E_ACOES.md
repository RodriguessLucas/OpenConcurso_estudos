# Chat em popup — 0.2.3

O ícone de conversa no canto inferior direito abre o assistente sem trocar a página. No cabeçalho, + cria conversa e X fecha o popup. O botão de conexões que parecia um controle de tema foi retirado; os provedores continuam nas configurações do sistema. Cada aba tem seu próprio X: fechar retira somente a aba, sem apagar mensagens ou rascunhos. Ao fechar a aba ativa, a próxima à direita (ou a anterior) é selecionada. Se todas forem fechadas, o popup permanece vazio até você usar + ou Reabrir conversa na seção de conversas fechadas. A lista de abas fechadas é lembrada neste navegador. As abas preservam mensagens e rascunhos separados; reabrir retoma a conversa atual. Escape fecha e devolve o foco à origem.

Exemplos:

- “Selecione 5 questões sobre SQL”.
- “Separe cinco questões sobre SQL por favor”.
- “Mostre 5 questões dos meus erros”.
- “Busque 10 questões não respondidas sobre normalização”.
- “Abrir revisões”.

Seleções simples consultam diretamente o banco local, sem cobrança de IA. Pedidos mais complexos podem usar o provedor selecionado para propor a consulta, sempre validada pelo servidor. O app não inventa IDs nem gabaritos. Pode encontrar menos itens que o pedido; isso é informado. A busca é lexical: termos diferentes podem exigir reformulação.

O resultado mostra “Ir para as N questões” e “Preparar simulado com estas questões”. O primeiro botão abre os IDs exatos e identifica a seleção no banco. O segundo abre a configuração de simulado com o mesmo lote; não inicia a prova automaticamente. Finalize um simulado já ativo antes de preparar outro. Filtros antigos são removidos ao abrir uma seleção exata.

Botões ficam registrados na mensagem. Se uma questão for removida depois, o app usa apenas os IDs ainda disponíveis; sem IDs válidos, informa a indisponibilidade em vez de abrir todo o banco. Ações de navegação são limitadas às telas conhecidas do aplicativo. Alterações arbitrárias no banco não são executadas pelo chat. Geração de questões continua no botão específico com revisão de qualidade.

O cabeçalho mantém as ações agrupadas e o diálogo se ajusta ao viewport. A área principal usa toda a largura disponível, removendo o limite que deixava uma faixa vazia ao diminuir o zoom. O zoom continua sendo o nativo do navegador/lançador; não usamos escala CSS que distorça cliques ou texto.

Validação automatizada inclui o percurso mensagem → resultado persistido → botão → cinco questões exatas. A conferência visual de zoom continua pendente por indisponibilidade do navegador local nesta sessão.

## Conversa simples e ações com feedback

O histórico ocupa o centro do popup, com um campo de texto e enviar na parte inferior. Referências e gerenciamento ficam recolhidos em Referência e Histórico e opções. Enter envia, Shift+Enter cria uma linha; Ctrl/Command+Enter continua disponível, respeitando a configuração de atalhos.

Selecionar questões, Treinar meus erros, Organizar conteúdos e Importar arquivo enviam automaticamente uma mensagem descrevendo o pedido. O botão acionado mostra carregamento, os controles de envio ficam bloqueados durante a operação e o chat mostra o andamento. O resultado ou erro também é salvo como mensagem. Rascunhos digitados são preservados quando você usa uma ação rápida.

As ações de abrir resultado também registram o pedido e o feedback antes de navegar. Geração pelos erros mostra um botão Revisar questões geradas; não salva questões automaticamente nem abre outra janela sem esse clique. A revisão independente continua usando o fluxo existente. Pedir ajuda em uma questão ou conteúdo já envia a pergunta contextual no popup.

Ações em andamento permanecem ligadas à sua conversa mesmo ao trocar abas. Uma falha libera os controles e deixa um aviso no histórico. Importação e organização continuam nas páginas próprias, acessadas pelos botões nas respostas. Não foi criada uma permissão de execução arbitrária de comandos pela IA.

## Pedidos com dados do app — 0.3.1

O chat distingue ações do aplicativo de explicações e de geração de questões. Exemplos:

- “Monte um simulado do Banco do Nordeste para Desenvolvimento com 4 questões por área e 45 minutos.”
- “Selecione cinco questões do BNB sobre SQL.”
- “Mostre meu desempenho nos últimos 30 dias.”
- “Mostre meu desempenho no BNB Desenvolvimento hoje.”
- “Crie três questões inéditas difíceis sobre SQL com base nos meus erros.”

**Simulados:** seleciona IDs reais, exclui anuladas, usa órgão/cargo/banca como metadados e mostra a distribuição. Para BNB/Desenvolvimento, inclui os conhecimentos gerais compartilhados dos cargos 1 e 2 e os itens da prova específica de Desenvolvimento. Uma área temática “Infraestrutura e Segurança” pode existir nessa prova de Desenvolvimento; isso não significa que foram misturados itens do cargo de Infraestrutura. As áreas são as do cadastro, algumas inferidas, e não pesos oficiais de um edital futuro. Onde houver menos itens que o solicitado, informa a falta; não inventa ou repete questões para completar.

O botão **Abrir simulado preparado** carrega a seleção exata, título, quantidade, duração e correção. Órgão, banca e ano comuns à seleção também aparecem nos filtros. Confira e clique em Iniciar simulado para começar o relógio. Preparar um simulado não inicia uma execução nem modifica respostas. Uma seleção antiga com itens removidos/anulados exige novo pedido.

**Estatísticas:** são calculadas no servidor a partir do estado real, incluindo repetições, chutes, tempo de conteúdo, revisões e simulados concluídos. A ação abre o relatório com o mesmo período e IDs do recorte. Em recortes por órgão/cargo/assunto, o tempo usa tópicos associados às questões; simulados com questões de outros recortes não entram nessa contagem. O relatório continua mostrando o estado atual dos dados, não uma cópia congelada. “Ver todos os dados” remove o recorte; os controles de data continuam disponíveis. Ausência de tentativas não produz um percentual de acerto fictício.

**Inéditas:** usa a geração existente, preservando assunto, quantidade, material selecionado e pedido de treino por erros. A IA precisa estar conectada; há limite de dez por pedido. O retorno é do **banco próprio**, com avaliação de qualidade e conferência antes de salvar. O botão abre a revisão e fecha o chat para não encobrir o resultado. Explicações de questões permanecem no fluxo de explicação.

Os pedidos comuns acima funcionam com interpretação local (seleção/estatísticas não precisam de provedor). Para outros pedidos, o modelo pode propor ações estruturadas permitidas e pedir esclarecimentos. O servidor valida tipos, limites, metadados e IDs; não executa SQL nem navega para URLs propostas pelo modelo. O catálogo enviado nesse fluxo contém nomes de órgãos, bancas, provas e áreas, sem banco completo ou credenciais. A integração não é um agente com acesso irrestrito ao computador. O histórico é privado, separado por conversa e mantém pedidos/resultados/carregamento.

Não há migração de banco nesta entrega. Metadados dos botões seguem nas mensagens existentes; rascunho de configuração do simulado fica na página até ser iniciado. Atualize com `docker compose up -d --build`, preservando `dados/`. Banco local, chaves, conversas e rascunhos não entram no Git.

Verificação: testes de serviço com fixtures sintéticas/seeds oficiais, rotas HTTP, interface em DOM e reprodução no navegador com Docker isolado. O pedido do print resultou em 35 itens existentes, nove áreas cadastradas e aviso de uma área com apenas três itens; não houve chamada paga. A geração é testada com provedor simulado, sem custo real.

![Chat preparando simulado com dados de demonstração](imagens/chat-simulado-0-3-1.jpg)
