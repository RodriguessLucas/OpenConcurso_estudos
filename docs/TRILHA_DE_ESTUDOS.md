# Trilha de estudos — 0.3.0

A trilha acompanha o **plano do cargo/edição selecionado em Concursos e conteúdos**. Tópicos e subtópicos continuam no programa universal; materiais e questões são associados ao mesmo conteúdo. Não há um catálogo paralelo para cadastrar novamente o edital.

## Começar

1. Selecione seu concurso/cargo em **Concursos e conteúdos**. Confira a hierarquia, os materiais, as questões relacionadas e os pesos confirmados. O plano BNB pré-edital não confirma data de prova nem edital novo.
2. Clique em **Abrir trilha de estudos** no programa ou em **Meu estudo de hoje** no menu.
3. Em **Cronograma**, informe minutos por dia (zero é folga), data-alvo, duração dos blocos, estimativa de estudo por tópico e prática. A data é uma meta pessoal por padrão; para usar uma data de prova, confira o edital e informe a fonte HTTPS.
4. Gere a prévia. Confira o que será substituído, tarefas preservadas e minutos que não couberam. Confirme para aplicar. Alterar o formulário exige nova prévia.
5. Em **Hoje**, inicie/pause o contador e conclua com os minutos efetivos. O registro aparece no histórico e nas métricas do conteúdo. Uma única atividade pode ter contador ativo, inclusive entre concursos.

É possível adicionar estudo, revisão, vídeo ou prática manualmente. Na revisão, escreva o que lembrou antes de consultar e avalie a lembrança: boa retorna em 7 dias, parcial em 3, esquecida em 1. Estudo/vídeo concluído agenda retomadas em 1, 3 e 7 dias. São regras iniciais ajustáveis em futuras versões, sem garantia de eficácia pedagógica.

## Como o cronograma adapta

- Planeja os tópicos finais da árvore, evitando contar disciplina e seus filhos como conteúdos independentes.
- Reserva capacidade para atividades concluídas, em andamento, pausadas com tempo acumulado e adicionadas manualmente. Alerta se reservas já ultrapassam a disponibilidade.
- Coloca revisões pendentes primeiro, respeitando sua data original. Atrasadas ficam visíveis até concluir.
- Ordena blocos por peso confirmado (inclusive herdado do ancestral mais próximo) e pelas últimas tentativas erradas/no chute das questões vinculadas. Sem peso confirmado usa 1. A prioridade não é probabilidade de cobrança na prova.
- Distribui blocos por rodadas para dar oportunidade a outros tópicos. Prática só entra onde existem questões vinculadas.
- Desconta o estudo já registrado em atividades da trilha da estimativa restante por tópico. Sessões antigas aparecem nas métricas quando o vínculo existe, mas não são convertidas automaticamente em carga cumprida do novo cronograma.
- Não excede capacidade com novas tarefas. Mostra o trabalho que ficou sem espaço; não afirma que o programa inteiro cabe quando isso é falso.
- Replanejar exige nova prévia e confirmação. Mudanças em programa, agenda ou progresso invalidam uma proposta anterior. Reaplicar a mesma proposta não duplica tarefas.

A adaptação é solicitada pelo estudante ao gerar outra prévia; não troca sua agenda silenciosamente. A estimativa por tópico é global nesta versão, não uma duração comprovada de cada aula. Tarefas manuais futuras são preservadas, mesmo fora da meta.

## Diagnóstico dos erros

Nas questões, há um campo opcional para registrar **raciocínio e confiança antes do gabarito**. Após errar ou responder no chute, use **Diagnosticar erro na trilha**. Também pode escolher uma tentativa na aba Diagnóstico dos erros e indicar seu tópico no programa.

Escolha entre classificação manual e hipótese pela IA selecionada. Categorias: lacuna teórica, interpretação, aplicação do conceito, desatenção e não determinado. A IA deve apontar evidências e usar “não determinado” quando faltam elementos. Um relato posterior é identificado como posterior; acertar ou errar sozinho não prova a causa.

Confira/edite análise e próximo passo. Pode vincular a questão ao conteúdo e criar estudo de recuperação de 15 minutos para hoje, com revisões em 1, 3 e 7 dias. Confirmar novamente não duplica os registros. O enunciado e o gabarito permanecem intactos. Hipóteses pendentes e diagnósticos conferidos permanecem no plano após recarregar.

A chamada envia enunciado/opções disponíveis, gabarito, resposta, raciocínio e confiança. Trechos locais só seguem ao provedor se a permissão de conhecimento local já estiver ativa. Não há análise visual de diagramas nesta entrega. Referências inventadas pela IA são rejeitadas. Falhas permitem tentar novamente ou usar a classificação manual.

## Referências em vídeo

Na aba **Referências em vídeo**, escolha um conteúdo e busque. Com a chave YouTube configurada anteriormente, usa a YouTube Data API. Sem chave, lê os metadados públicos da busca do YouTube, sem executar seus scripts; se estiverem indisponíveis, tenta Bing RSS, filtrando somente links de vídeos do YouTube. A estrutura pública pode mudar ou apresentar consentimento/bloqueio; nesse caso a busca direta e o cadastro por link continuam disponíveis. Pode pedir à IA apenas a preparação da consulta, mediante checkbox explícito; a busca normal não exige IA paga.

Os resultados exibem origem e metadados. Não significam que o vídeo foi assistido, é oficial ou atende ao edital inteiro. Confira a referência, vincule-a ao tópico e, se quiser, crie uma atividade de vídeo de 20 minutos hoje. Também pode abrir a busca direta no YouTube e cadastrar título/link manualmente. Não é feito download dos vídeos. Sem internet/cota/resultados, a busca direta e o cadastro manual continuam disponíveis.

Vídeos vinculados aparecem também no conteúdo em foco em Hoje, ao lado dos materiais. A tarefa de vídeo abre a referência e permite registrar tempo/revisão. O título manual é informado pelo usuário; não é tratado como metadado conferido pelo YouTube.

## Dados, atualização e backup

Novas tabelas `trail_*` ficam no mesmo SQLite **local**, com referências ao plano e ao programa. Questões continuam no estado existente; a trilha guarda seus IDs, sem duplicar o banco oficial. A primeira abertura salva um snapshot privado `dados/backups/antes-trilha-*.sqlite3` antes de adicionar tabelas. Conclusão/diagnóstico e atualização do progresso são transações atômicas.

Use **Configurações → Backup completo** para incluir programa, trilha, conversas e arquivos locais. O backup JSON antigo cobre apenas o progresso legado, não a agenda e o catálogo universal. Credenciais não entram no backup completo nem no Git. Ao restaurar backup antigo, tabelas da trilha são recriadas na próxima abertura. Preserve `dados/` ao atualizar:

```sh
docker compose up -d --build
```

O build usa somente código e seeds públicos; todo `dados/` permanece fora do contexto Docker e do versionamento. Nenhuma chave, progresso pessoal, grade comercial ou banco local deve ser acrescentado ao commit.

## Verificação e limites

Testes automatizados cobrem transações, conclusão idempotente, isolamento entre planos, contador único, lembrança na revisão, capacidade/folga/insuficiência, proposta obsoleta, herança de peso, diagnóstico conferido, rejeição de referências inventadas, URLs/caches de vídeo e backup. O fluxo de interface é exercitado em DOM simulado; chamadas pagas são substituídas por respostas de teste. Testes funcionais não comprovam ganho de aprendizagem.

Esta versão não inclui calendário externo, notificações fora do aplicativo, transcrição de vídeos, estimativa individual por tópico ou replanejamento automático em segundo plano.

A entrega foi conferida também em Docker isolado (seeds oficiais, sem banco/chaves pessoais) e no navegador: treino contextual, diagnóstico manual, recuperação, prévia de cronograma e busca/vínculo real de vídeos sem chave. O layout foi inspecionado em tela larga e em 390 px, nos temas claro/escuro. Captura abaixo usa somente dados de demonstração.

![Meu estudo de hoje com dados de demonstração](imagens/trilha-hoje-0-3.jpg)
