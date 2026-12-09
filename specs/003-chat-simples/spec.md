# Chat de conversa — refinamento 0.2.3

Escopo: simplificar somente a superfície do popup e o feedback das ações existentes. As páginas de destino, tema global, banco e seeds permanecem sob seus fluxos atuais.

- Cabeçalho com título, nova conversa e fechar; retirar o botão de conexões que parecia controle de tema.
- Abas com X preservadas. Histórico ocupa o centro; compositor tem um único campo visível e enviar.
- Referências, renomear, arquivar, limpar e conversas fechadas ficam disponíveis sob demanda.
- Ações rápidas: selecionar questões, treinar erros, organizar conteúdos e importar arquivo.
- Cada ação de estudo usa o mesmo fluxo de mensagem digitada: registrar pedido do usuário, persistir, mostrar carregamento, executar e persistir resposta/erro com botões de resultado.
- Gerar questões não abre revisão automaticamente: o resultado traz o botão para conferir os rascunhos.
- Botões ficam desabilitados durante processamento para evitar duplicatas; indicador na ação, na conversa e na aba. Falhas liberam controles e ficam registradas.
- Resultados respeitam a conversa de origem ao trocar/fechar abas. Abrir uma página só ocorre depois do feedback persistido e se o usuário ainda está na conversa correspondente.
- Pedir explicação/classificação em uma questão envia a solicitação automaticamente no chat contextual.
- Enter envia, Shift+Enter cria linha; Ctrl/Command+Enter também envia. Respeitar configuração de atalhos e composição IME.

Validação: suíte JavaScript, incluindo requisições controladas para observar carregamento, bloquear duplicatas, preservar rascunho, testar falhas e finalizar geração em outra aba. Chamadas de IA simuladas. Sem migração do banco; manter históricos e segredos fora do Git.
