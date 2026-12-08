# Revisão de questões próprias — Concurso TI v2

A rubrica avalia rascunhos do banco próprio, não questões oficiais. Uma nota alta não equivale a homologação por banca, garantia de gabarito nem validação psicométrica.

## Critérios

| Critério | Peso | O que verificar |
| --- | ---: | --- |
| Correção técnica **essencial** | 30 | Fatos, versões, premissas, cálculos e código coerentes; explicitar o que não foi confirmado. |
| Gabarito único **essencial** | 15 | Resolver o item e testar todas as alternativas. Exatamente uma correta. |
| Contexto suficiente **essencial** | 15 | Enunciado autossuficiente; código, tabelas e versões indispensáveis presentes. |
| Distratores plausíveis | 10 | Alternativas distintas, plausíveis e sem pistas por redação, tamanho ou gramática. |
| Clareza e precisão | 8 | Comando inequívoco, termos consistentes e português adequado. |
| Justificativas A–E | 8 | Cada alternativa explicada corretamente, sem contradição com o gabarito. |
| Aderência ao conteúdo | 6 | Conhecimento de TI pertinente ao tópico, sem desvio de escopo. |
| Padrão de concurso | 4 | Estrutura e exigência cognitiva comparadas com os exemplos oficiais fornecidos. |
| Dificuldade estimada | 2 | Fácil: recuperação/aplicação direta. Média: relacionar conceitos. Difícil: raciocínio em várias etapas. Obscuridade não é dificuldade bem calibrada. |
| Originalidade local | 2 | Não copiar os exemplos; detectar coincidência normalizada de enunciado no seed oficial. Não afirmar originalidade global comprovada. |

Cada critério recebe **Atende** (peso completo), **Parcial** (metade), **Falha** ou **Não verificado** (zero). “Pronta para revisão humana” exige pelo menos 85/100, os três essenciais atendidos, nenhum critério com falha e nenhuma coincidência de enunciado com o seed oficial. Divergência entre a solução do revisor e o gabarito proposto força falha técnica. A ausência de exemplos oficiais deixa a comparação de estilo como não verificada.

## Conversa separada de revisão

Após gerar um lote válido, o backend inicia um trabalho em segundo plano. Cada questão recebe uma chamada separada, sem mensagens ou raciocínio da conversa de geração. A revisão usa o provedor/modelo capturado no início; trocar a conexão selecionada não muda silenciosamente esse trabalho. Pausar/remover a conexão impede chamadas seguintes. A chamada em curso pode terminar.

O revisor recebe o rascunho, incluindo gabarito e justificativas propostos, e é instruído a resolver e comparar criticamente. Portanto é uma revisão em conversa separada, não um teste cego nem garantia de independência estatística entre modelos. O mesmo modelo pode repetir erros. A revisão humana continua obrigatória.

São fornecidos até três exemplos de múltipla escolha do seed oficial, priorizados por tópico, termos e banca de referência quando informada. Anuladas e itens que exigem consultar o original são excluídos dos exemplos. A seleção e o gabarito de origem aparecem no relatório; as provas e os gabaritos oficiais não são alterados. A dificuldade desses exemplos não é tratada como uma calibração oficial.

Trechos da biblioteca só são enviados se a preferência de materiais locais estiver habilitada. Os IDs de evidência do relatório devem pertencer aos exemplos/trechos fornecidos. Isso impede citações de IDs inventados, mas não prova que cada interpretação do modelo esteja correta. Não há execução automática de código, consulta à internet ou auditoria humana oculta.

## Modal e decisão humana

O modal mostra a questão como no banco: enunciado em Markdown, alternativas selecionáveis, gabarito recolhido, justificativas, relatório por critério, ajustes sugeridos e origem dos exemplos. Responder nessa prévia não registra tentativa de estudo.

“Editar questão” abre campos estruturados, sem exigir editar JSON. “Salvar edição e reavaliar o lote” invalida a análise anterior e inicia outra avaliação, com novas chamadas de API. Uma falha de rede ou reinício não aprova a questão; o app mostra o problema e permite tentar novamente.

Para salvar, confirme a revisão de todos os itens. Questões com ressalvas ou sem análise completa exigem uma justificativa humana explícita de pelo menos 20 caracteres, por item, se você decidir discordar da IA. A ressalva, a justificativa, o relatório original e o modelo revisor ficam registrados; a nota da IA não é alterada para simular aprovação.

Nada é importado automaticamente. Itens salvos recebem `official=false`, identificação do banco próprio e a revisão de qualidade. Duplicatas de enunciado existentes não são inseridas novamente. Após salvar, o botão “Responder às questões salvas” abre somente o lote salvo.

## Custo, andamento e privacidade

A geração inicia **uma chamada adicional de revisão por questão**. Importar de outro chat também pode iniciar a revisão ao abrir o modal. Até dois trabalhos são executados simultaneamente; cada lote é limitado a dez questões. Fechar o modal não encerra o trabalho. Avisos de andamento e conclusão aparecem em “Atividades IA” ao navegar entre páginas.

Se o backend for reiniciado, um trabalho incompleto é marcado como interrompido quando consultado; ele não é repetido automaticamente. O histórico do pedido permite reabrir a revisão. Resultados e payloads ficam apenas em tabelas de `dados/estudos.sqlite3`, ignorado pelo Git e fora do build Docker. Nenhum relatório ou rascunho é incorporado ao seed público.

A revisão não pode ser aberta na página de um simulado em andamento, para não revelar gabaritos durante essa sessão.
