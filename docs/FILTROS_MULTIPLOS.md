# Seleção múltipla: banco, simulados e IA

Os filtros categóricos do Banco de questões e da configuração de Simulados aceitam várias opções. Abra o seletor pesquisável e marque/desmarque opções; ele continua aberto. Sem seleção significa Todos. No mesmo campo a combinação é OU; entre campos é E. Anuladas continua sendo uma escolha exclusiva.

Clique **Buscar** para aplicar e atualizar a lista/configuração. Enquanto escolhe, o aviso mostra quantas questões válidas entram no recorte; o formulário não é reconstruído a cada marcação. Nome, duração, ordem e correção do simulado são preservados ao aplicar filtros; a quantidade é limitada ao que está disponível. Buscar no banco permite novas tentativas mantendo o histórico anterior.

## Oficiais BNB + banco próprio

1. Clique **BNB: oficiais + próprias**. O conjunto usa oficiais identificadas como BNB e próprias com vínculo explícito à coleção/preparação BNB; próprias de outros concursos ficam fora.
2. Em **Perfil BNB TI**, selecione Desenvolvimento + gerais ou Infraestrutura e Segurança + gerais. É possível selecionar ambos. O recorte próprio conhecido usa o vínculo editorial dos volumes ao edital 2022; onde não há evidência de perfil, não adivinha.
3. Escolha disciplinas, bancas, provas/cargos, origens e demais filtros desejados. Em **Prova / cargo**, pode combinar cadernos oficiais e a coleção própria.
4. Clique Buscar e depois Simulado com estes filtros, ou faça tudo diretamente na aba Simulados.

Os metadados continuam distintos: oficiais têm a banca e o ano da prova; próprias assistidas por IA têm origem própria e podem ter ano vazio ou banca de treino. Um filtro explícito por ano pode excluir próprias sem esse ano cadastrado. Não confundir ano da prova com ano do edital usado como referência. Ao misturar Certo/Errado e múltipla escolha, escolha correção por acertos; a penalidade só aceita Certo/Errado. O relógio começa apenas em Iniciar simulado.

## Exemplos para o chat

- “Monte um simulado BNB Desenvolvimento com 20 questões oficiais e próprias.”
- “Monte um simulado BNB de Português e matemática com oficiais e próprias.”
- “Selecione 10 questões BNB próprias de conhecimentos gerais.”
- “Monte um simulado BNB Cebraspe e Cesgranrio com oficiais e próprias.”
- “Selecione questões BNB sobre SQL ou Python, oficiais e próprias.”

Português corresponde a Língua Portuguesa; matemática, ao bloco de Raciocínio Lógico e Quantitativo. Gerais são compartilhados pelos perfis e continuam sujeitos aos demais filtros. O chat aceita várias bancas, órgãos, disciplinas, origens e assuntos. Listas do mesmo campo usam OU; campos diferentes usam E. O servidor calcula os IDs a partir do banco atual, nunca aceita IDs inventados pelo modelo, e mostra as quantidades por origem. Quando ambas as origens são solicitadas e estão disponíveis, uma seleção de pelo menos duas questões inclui as duas. Se faltar uma origem, isso é informado. A seleção não define uma proporção fixa por origem.

O botão da resposta abre as questões exatas ou a configuração do simulado com filtros visíveis. Não inicia o cronômetro, não cria questões nem grava tentativas. Pedidos de novas questões continuam no fluxo de geração, avaliação e revisão humana antes de salvar.

## Critérios das matérias gerais

A rubrica de avaliação de questões próprias contempla Português e Raciocínio Lógico e Quantitativo como matérias do edital de TI. Não exige informática de uma questão de gramática ou matemática. Critérios: precisão, gabarito único, contexto suficiente, distratores distintos/plausíveis, justificativas A–E, aderência ao tópico/edital, clareza, estilo e dificuldade estimada. O formato exige alternativas e comentários; a avaliação técnica da IA é auxiliar e exige conferência humana. Uma revisão ausente ou desconhecida não vira aprovação.

Questões gerais já cadastradas são reutilizadas; esta evolução não reescreve enunciados, gabaritos, notas ou tentativas. Os testes usam fixtures e provedores simulados. Nenhuma chamada paga, geração em massa ou aprovação automática é necessária para selecionar um simulado.
