# Chat em popup — 0.2.1

O ícone de conversa no canto inferior direito abre o assistente sem trocar a página. No cabeçalho, + cria conversa, engrenagem abre conexões e X fecha o popup. Cada aba tem seu próprio X: fechar retira somente a aba, sem apagar mensagens ou rascunhos. Ao fechar a aba ativa, a próxima à direita (ou a anterior) é selecionada. Se todas forem fechadas, o popup permanece vazio até você usar + ou Reabrir conversa na seção de conversas fechadas. A lista de abas fechadas é lembrada neste navegador. As abas preservam mensagens e rascunhos separados; reabrir retoma a conversa atual. Escape fecha e devolve o foco à origem.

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
