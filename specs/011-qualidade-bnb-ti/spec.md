# Qualidade para estudar — BNB TI

## Resultado observável
Uma aba Qualidade do acervo permite escolher um perfil BNB cadastrado e consultar tópicos, materiais e questões próprias relacionados. Distingue vínculos ao programa, integridade estrutural automática e avaliações humanas com evidência. Não transforma tamanho do acervo, acerto do estudante ou presença de palavras em qualidade técnica comprovada.

Cada tópico deve ser conferido contra o edital TI 2022 e seus detalhes; o programa cadastrado é um mapa editorial e não prova que todos os subitens oficiais foram decompostos. Desenvolvimento e Infraestrutura são recortes separados. Questões oficiais são referências, não pontuação automática de qualidade das inéditas. Não afirmar banca TI futura.

## Critérios e revisão
Materiais: precisão, aderência, explicação/exemplos, fonte/edição e organização. Questões: correção, gabarito único, contexto, distratores, comentários A–E, aderência e comparação de estilo. Tópicos: vínculo ao item oficial e profundidade. Cada critério aceita atende/parcial/falha/não verificado; confirmação requer evidência textual de fonte/página/trecho/teste. Revisão humana declarada não é certificação independente. Revisão por IA é apenas sinal auxiliar já existente, sem chamadas externas automáticas.

Sem nota global artificial: mostrar proporções de tópicos vinculados, itens revisados e critérios com evidência, pendências e falhas críticas. Desconhecido permanece pendente. Alterações no item ou no arquivo invalidam a revisão corrente até nova conferência. Atalhos permitem abrir o material, pesquisar referências e acessar exatamente as questões do recorte. Exportar diagnóstico JSON particular.

## Persistência e compatibilidade
Nova tabela privada study_quality_reviews no SQLite, criada apenas ao salvar a primeira revisão. Histórico aditivo com versão por perfil/alvo e fingerprint de conteúdo e contexto. Sem reescrever estado, respostas, gabaritos, classificações ou materiais. Backup completo já inclui o SQLite e a tabela; JSON legado não inclui revisões. Rejeitar alvo inexistente, evidência vazia, hash desatualizado e conflito de versão. Revisões são privadas e não integram seeds ou Git.

## Validação
Fixture antes da base pessoal: ausência de dados, perfis separados, contagens sem qualidade inferida, critérios desconhecidos, falha crítica, invalidar quando questão/programa/arquivo mudam, concorrência, histórico e preservação do estado. UI: carregamento/erro, seleção, filtros, leitura, revisão com evidência e exportação, texto não confiável escapado. Rebuild Docker e commits separados por responsabilidade.
