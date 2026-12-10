# Trilha integrada de estudos

Cada plano usa o programa existente em Concursos e conteúdos. Não duplicar tópicos, documentos ou questões para construir a trilha.

1. Meu estudo de hoje reúne tarefas planejadas, pendências e revisões relacionadas ao plano; iniciar/pausar/concluir registra tempo com operações idempotentes. Conclusão cria sessão compatível e revisões; retomadas não contam minutos duas vezes.
2. Diagnóstico captura justificativa/confiança antes do gabarito (opcional); análise posterior distingue registro tardio. IA sugere categoria e próximo passo com referências autorizadas; confirmação humana atualiza a classificação e pode criar recuperação/revisão no mesmo conteúdo.
3. Cronograma recebe disponibilidade por dia da semana, data-alvo pessoal ou data confirmada e estimativas de esforço. Prévia mostra capacidade, prioridades, revisões, alterações e itens que não cabem. Aplicar exige confirmação e rejeita proposta desatualizada; não substitui tarefas concluídas/em andamento.
4. Vídeos: pesquisar resultados reais, conferir metadados e vincular ao tópico; aceitar URL do YouTube manualmente sem alegar validação. Referências e tarefas de vídeo entram na trilha. Não baixar vídeos nem afirmar que a IA assistiu aos resultados.
5. Mesmo SQLite privado, tabelas adicionais e chaves estrangeiras; snapshot antes da primeira criação. Compatibilidade com estado de estudo, backup e fontes atuais. Nada de dados/, chaves ou grade particular no Git.

Aceite: duas trilhas isoladas; pais/filhos e pesos herdados; agenda respeita dias/limites e informa insuficiência; prévia reaplicada não duplica; concorrência/staleness não apaga progresso; diagnóstico não muda gabarito; URLs inválidas e IDs de vídeo inventados rejeitados; seleção de questões exatas e revisões no programa; dados recuperáveis em backup.

## Entregas implementadas

- `codex/trilha-estudo-hoje`: serviço de atividades e revisões.
- `codex/diagnostico-erros`: hipóteses revisáveis e recuperação.
- `codex/cronograma-adaptavel`: capacidade, prévia e aplicação transacional.
- `codex/referencias-video-trilha`: busca real e vínculos de vídeo.
- `codex/interface-trilha-estudos`: interface integrada e captura pré-gabarito.
- `codex/release-trilha-0-3`: testes, documentação e ajustes de integração.

Aceite funcional exercitado com SQLite temporário, HTTP local e DOM simulado. Chamadas pagas não são feitas nos testes. Verificação visual real depende do navegador disponível; não se presume validada pelo DOM. O banco e as configurações pessoais não participam dos commits.
