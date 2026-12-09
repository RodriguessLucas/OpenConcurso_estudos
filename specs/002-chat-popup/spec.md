# Correção 0.2.1 — popup de conversas e resultados acionáveis

Escopo: corrigir somente experiência do chat, navegação dos resultados e ocupação da página ao usar zoom, conforme solicitações desta conversa. Sem migração da base e sem alterar os seeds.

## Critérios

- Botão flutuante com ícone SVG e nome acessível abre diálogo sem abandonar a página de estudo.
- Nova conversa, conexões e fechar ficam agrupados no cabeçalho; abas, mensagens e rascunhos continuam independentes.
- Fechar/Escape devolve foco à origem; ações de resultado fecham popup e focam a página de destino.
- Pedir seleção de cinco questões retorna quantidade real e IDs existentes, excluindo anuladas; disponibilidade menor é informada. Zero resultados não cria botão que abra todo o banco.
- Ir às questões aplica lote exato por ID e remove filtros anteriores que poderiam ocultá-lo. A seleção e seus botões persistem na mensagem, inclusive após reabrir.
- Preparar simulado usa os mesmos IDs e não inicia um cronômetro sem configurar; simulado já ativo impede substituir o destino silenciosamente.
- IA pode propor apenas ações de leitura/navegação permitidas. Identificadores inventados e destinos externos não são executados. Não há SQL ou código arbitrário do modelo.
- Histórico enviado ao provedor contém apenas user/assistant, no máximo 12 mensagens; avisos de contexto persistidos não invalidam a API.
- Layout principal deixa de ter limite fixo de 1600px; usa a largura disponível, com largura mínima zero nos itens. Popup limitado ao viewport, com rolagem e adaptação ao espaço menor.

## Validação

Testes Python de interpretação, seleção, filtros, resultados parciais/vazios, limites e validação das propostas; teste DOM do popup, abas, rascunhos, foco, persistência e botão abrindo cinco questões exatas. Regressão completa e teste HTTP real sem consumo de API paga.

O navegador local não esteve disponível nesta sessão. Não afirmar revisão visual real de zoom ou fornecer screenshots sintéticos como evidência.
