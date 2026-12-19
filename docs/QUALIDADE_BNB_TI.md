# Qualidade do acervo BNB TI

Abra **Acompanhar → Qualidade do acervo** ou **Biblioteca → Medir qualidade BNB TI**. A coleção de treino também oferece o atalho. O diagnóstico usa os materiais e questões vinculados ao programa do perfil escolhido; não varre toda a biblioteca como se tudo fosse pertinente. Desenvolvimento e Infraestrutura têm recortes próprios. O primeiro acesso prefere um programa BNB identificado como baseado em 2022, sem trocar seu concurso ativo.

A referência declarada é o edital de TI de 2022. O mapa cadastrado pode agrupar ou omitir subitens: confira sua decomposição no original. A quantidade de tópicos do mapa não prova cobertura integral do edital, nem confirma banca futura. A antiga janela de cobertura de 10/12/2026 continua sendo uma análise histórica; este painel calcula o inventário atual a cada atualização.

## Como interpretar as medidas

- Tópicos com material ou questões: mede vínculos editoriais no programa, sem validar profundidade.
- Questões sem alerta estrutural: verifica alternativas, gabarito compatível com o formato, explicação, marcadores de comentários e enunciados repetidos. Não resolve o item nem garante gabarito único.
- Itens com revisão vigente: há algum critério conferido e registrado, mesmo que parcial ou com falha. Leia os critérios, não apenas o total.
- Critérios atendidos, parciais, falhos e não verificados: declarações humanas com evidência. O desconhecido permanece pendente.
- Falhas críticas: um critério essencial foi marcado como falho. Priorize sua correção e reveja o item.

Não há nota global artificial. Taxa de acerto do estudante, tamanho do PDF e número de questões não demonstram a correção do conteúdo. Avaliações auxiliares de IA já presentes são sinalizadas separadamente, sem importar sua nota como aprovação. O painel não realiza chamadas a provedores.

## Conferir um item

Escolha Conteúdos do programa, Materiais ou Questões próprias; filtre pendências e abra **Conferir qualidade**. Consulte o item do edital e a fonte, resolva exemplos/cálculos quando cabível e indique quem conferiu. Para cada critério confirmado, descreva a evidência com fonte, edição, página física, trecho ou teste e resultado. A classificação é Atende, Parcial, Falha ou Não verificado. Confirme apenas o que conferiu pessoalmente.

Materiais são avaliados em precisão, aderência, didática, fontes/edições e organização. Questões são avaliadas em correção, gabarito único, contexto, distratores, comentários, aderência e comparação de estilo. Para normas, identifique a edição e os limites consultados. Uma revisão declarada por usuário ou especialista não constitui certificação independente do sistema.

Um roteiro útil é começar por uma disciplina, conferir o vínculo de cada tópico ao subitem oficial, revisar a fonte principal e então resolver uma amostra das próprias sem consultar o gabarito. Registre somente os itens realmente conferidos; não extrapole a aprovação da amostra para o banco inteiro.

Os atalhos abrem o original/leitor, localizam referências e levam aos IDs exatos das questões relacionadas. Não registram uma tentativa nem revelam automaticamente respostas novas. A lista contém até 20 itens por página.

## Validade, privacidade e backup

A revisão guarda o hash do item e seu contexto. Mudanças na questão, no arquivo local ou no programa tornam o registro desatualizado. Ao atualizar uma revisão desatualizada, todos os critérios voltam a Não verificado e as evidências antigas ficam disponíveis para reconferência. Atualize o diagnóstico após alterações em outras abas. O histórico é mantido, sem sobrescrever revisões anteriores; a interface mostra a última versão.

Os registros ficam na tabela `study_quality_reviews` do SQLite privado, criada ao salvar a primeira revisão. O backup completo de Configurações inclui a tabela. O JSON legado de progresso não contém essas revisões. A exportação do diagnóstico JSON inclui as declarações e evidências do perfil escolhido e permanece um arquivo particular.

Seeds, enunciados, alternativas, gabaritos, tentativas e anotações não são alterados pelo painel. Evidências pessoais, banco e materiais continuam fora do Git e do contexto de build Docker.
