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
