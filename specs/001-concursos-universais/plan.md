# Plano de evolução — concursos, estudos e assistente

Data: 09/12/2026. Especificação inicial aprovada para início de implementação. As etapas só são concluídas após validação.

## Resultado esperado

Um espaço de estudo universal: cadastrar concursos e perfis por cargo/edição, organizar disciplinas, tópicos e subtópicos, associar materiais e questões reutilizáveis, estudar e revisar no mesmo contexto. Primeira configuração particular: BNB — Banco do Nordeste do Brasil — Analista de Sistemas — Desenvolvimento de Sistemas (Pré-Edital) 2026. O ano identifica o planejamento solicitado, sem afirmar publicação de edital, banca, vagas ou datas. A grade do Gran é uma organização comercial de referência, não o edital oficial.

## Diagnóstico verificado

- Backend Python local, frontend JavaScript sem build e SQLite no mesmo serviço Docker.
- Estado principal: JSON único na tabela estado, com revisão e cópias anteriores. API de escrita substitui o conjunto do estado. Ótima compatibilidade inicial, mas consultas hierárquicas e vínculos entre concursos ficam frágeis se ampliarmos o JSON indefinidamente.
- Perfis/mapas/cartões em dados/concursos; uploads e catálogo em dados/acervo; credenciais separadas em dados/ia-config.json. Precisam entrar numa estratégia consistente de migração e backup.
- Chat guarda até 12 conversas por contexto no localStorage, com recortes de até 12 mensagens. Nova conversa limpa o contexto atual; não oferece abas independentes persistidas no banco. Migração deve oferecer importação das conversas do navegador, pois o servidor não as possui.
- Backups atuais exportam progresso, não a totalidade do acervo, dos mapas ou dos chats. Importação substitui o estado após confirmação. Não se pode anunciar esse backup como completo.
- Navegação possui grupos fixos, marca BNB e aviso global específico. Precisa de navegação contextual e configurações centralizadas.
- Grade pública extraída em dados/referencias/gran-bnb-desenvolvimento/grade-organizada.json: 8 disciplinas/48 tópicos de vídeo e 3 disciplinas/10 tópicos de PDF; 1.008 entradas de vídeo (uma é aviso Em produção), 72 PDFs, 6.787 páginas; duração conhecida 474h08min38s e seis aulas sem duração. Todos os dados são metadados; arquivos comerciais não foram baixados.
- Mesmos nomes ou títulos repetidos não são prova de duplicação. A numeração das aulas reinicia por tópico. Não juntar tópicos comerciais e oficiais automaticamente.

## Princípios e limites

1. Preservar integralmente progresso, questões próprias, notas, credenciais e referências atuais. Não exigir banco vazio, SQL manual ou reinstalação.
2. SQLite continua adequado ao aplicativo local. Não criar outro banco/servidor só por esta evolução. Esquema relacional, índices e transações antes de pensar em banco vetorial ou framework novo.
3. Fonte única de escrita por entidade: não manter JSON e tabelas relacionais sincronizados indefinidamente. Usar adaptadores temporários de leitura para compatibilidade; atualizar consumidores por etapas.
4. Separar concurso, edição, cargo/perfil, prova aplicada e plano pessoal. Uma questão oficial pode ser usada como treino em vários concursos sem tornar-se questão oficial deles.
5. Conteúdo de referência pode ser compartilhado entre planos; progresso e revisões têm escopo explícito. Não duplicar o histórico anterior por perfil.
6. Rascunhos e ações da IA são propostas com procedência, trecho/página, confiança e revisão. Aplicar exige prévia das alterações, não confiança cega. Mesclar dados de terceiros não transfere sua licença.
7. Manter engenharia reversa como protocolo central para planejamento e busca, com incidência observada, pesos confirmados, identificação de lacunas e revisões por erros/chutes. Não substituir fontes oficiais nem inventar frequência/expectativa de aprovação.
8. Bases particulares, uploads, chats e grade completa do Gran continuam em dados/, fora de Git e imagem. Só seeds oficiais/publicamente redistribuíveis são compartilhados. A licença geral não substitui as licenças de terceiros.

## Modelo universal proposto

Usar UUIDs estáveis, created_at/updated_at, revisão otimista e arquivamento lógico nas entidades editáveis. Chaves estrangeiras habilitadas, índices nas relações e filtros frequentes. Histórico preservado por referências estáveis e snapshots onde necessário.

- concursos: órgão, nome e descrição; edicoes: concurso, ano, situação comprovada e fontes; perfis: edição, cargo, área e regras confirmadas.
- planos_estudo: perfil, nome e parâmetros pessoais. Plano ativo selecionável, sem redefinir a lista global de questões.
- conteudos: árvore canônica de disciplinas/tópicos/subtópicos, tipo e pai; impedir ciclos e pais inválidos. Assuntos reutilizáveis sem supor equivalência semântica automática.
- programa_itens: perfil/plano, conteúdo, pai no programa, posição e peso confirmado; admite organização própria por edital sem duplicar o conceito.
- fontes e documentos: URL/arquivo, autoria/licença conhecida, hash, versão, data de consulta, páginas e estado de processamento. Originais no filesystem, metadados e vínculos no banco.
- grades_referencia, grade_secoes e grade_itens: preservar as duas abas, hierarquia, ordem original, título original, docente, duração/páginas, aviso/disponibilidade e procedência. Vínculo opcional revisado com programa_itens; não inferir posse do PDF por existir no catálogo.
- questoes, alternativas e midias: preservar IDs oficiais e dados originais; relações muitos-para-muitos com conteúdos/programas, indicando origem oficial, extração, inferência ou revisão humana. Provas, gabaritos e imagens mantêm sua procedência.
- tentativas, sessoes, revisoes e simulados: migrar relacionando ao plano e conteúdo quando possível; dados legados sem contexto ficam no escopo legado explicitamente, sem associações inventadas.
- conversas, mensagens e anexos: várias conversas com título, contexto/plano e provedor; anexos vinculam documentos, não segredos. Mensagens paginadas e histórico durável; contexto enviado ao modelo limitado e explicado.
- tarefas_ia e propostas: processamento persistente, status, modelo, versão da skill, etapas, evidências e alterações propostas/aplicadas. Interrupção/reinício sem reenvio pago automático.
- schema_migrations, importacoes e auditoria: versão, idempotência, hash e origem; diffs de aplicações/importações e rastreabilidade sem registrar credenciais.

Índices iniciais: pai/posição de programa, plano/perfil, questão/data das tentativas, status/vencimento de revisões, documento/hash, conversa/data das mensagens e tarefa/status. Unicidade de importação por fonte+identificador de origem; título sozinho não é chave. Avaliar FTS5 para busca local, com alternativa compatível se indisponível. Otimização será validada por consultas/EXPLAIN e volumes de referência, sem promessas de escala não medida.

## Etapas, branches e critérios de entrega

Branches codex/* por entrega, originadas da main atual após integração da dependência. Commits pequenos de esquema, serviço, interface, testes e documentação; não criar branches vazias antecipadamente nem reescrever histórico público. Integração com merge preservando rastreabilidade. Se uma branch partir de outra ainda não integrada, registrar dependência claramente.

### 0 — Especificação e skills: codex/specs-concursos-universais

- Baixar/inspecionar as duas referências antes da implementação: GitHub Spec Kit (https://github.com/github/spec-kit) para desenvolvimento guiado por especificação e UI UX Pro Max (https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) para interface/usabilidade. São candidatos verificados nos repositórios oficiais nesta análise; compatibilidade, estrutura SKILL.md, revisão fixa, licença e dependências precisam ser conferidas na instalação.
- Spec Kit é toolkit, não presumir que equivale a um único SKILL.md. Usar integração suportada ou adaptar o fluxo com atribuição; não executar instalador remoto cegamente. Instalar skills de desenvolvimento no ambiente do agente/projeto, distintas da skill de estudos em runtime. Ler skill-installer antes de instalar e respeitar diretórios permitidos.
- Produzir especificação funcional, decisões de arquitetura, contratos e critérios de aceite. Fluxos: criar concurso → estruturar programa → importar/associar → estudar/praticar → revisar/medir.
- Definir componentes globais, mapa da navegação, estados de tela, atalhos e protótipos locais antes da reformulação geral. Evitar mudança de framework sem necessidade demonstrada.
- Commits: docs(spec), chore(skills), docs(arquitetura).

### 1 — Fundação e migração: codex/dados-concursos-universais

Depende de 0. Criar esquema versionado e camada de repositório/serviço, foreign keys e índices. Migração de bases temporárias representativas: seeds, estado particular, concursos JSON, acervo e histórico IA. Cópia consistente antes da migração; teste de recuperação com versão de aplicação compatível. Não restaurar tabela antiga sobre esquema novo sem migração correspondente.

Critério: migração idempotente, IDs preservados, nenhum registro pessoal perdido, reinício seguro após falha e leitura legada compatível durante a transição. Contagens e relações conferidas; nenhuma escrita duplicada permanente.

### 2 — Concursos e programa: codex/crud-concursos-conteudos

Depende de 1. CRUD por API e interface: concurso/edição/cargo/plano; disciplinas, tópicos e subtópicos; ordenação por controles acessíveis (arrastar é adicional), busca, seleção de plano e arquivamento/restauração. Prévia do impacto de exclusão; bloquear exclusão de vínculos históricos ou arquivar. Reutilizar assuntos entre planos com ação explícita.

Critério: cadastrar segundo concurso sem alterar BNB; manter filtro contextual em banco, simulados e relatórios; estatísticas sem duplicar tentativas; impedir ciclos e vínculos órfãos.

### 3 — Grade BNB e referências: codex/grade-bnb-pre-edital-2026

Depende de 2. Importador de catálogo com prévia, validação, hash e idempotência. Usar arquivo local já extraído; criar perfil de planejamento 2026 com rótulo Pré-Edital e fonte comercial identificada. Preservar abas/disciplinas/tópicos/ordem/títulos/professores/duração/páginas. Marcar um aviso e seis durações ausentes sem estimar. Não criar aulas baixadas nem transformar o catálogo em edital.

Construir correspondências com conteúdos atuais e questões oficiais como propostas revisáveis; títulos parecidos não autorizam mesclagem. Acervo privado fica privado. Se necessário, publicar só importador e fixture sintética, nunca a grade completa automaticamente.

Critério: 1.008 entradas de vídeo e 72 PDFs preservados; 58 tópicos de origem; importação repetida não duplica; material distingue referência catalogada de arquivo disponível.

### 4 — Acervo integrado: codex/acervo-vinculos-conteudos

Depende de 2, pode integrar após 3. Upload múltiplo com progresso, detecção de duplicatas por hash, estado de extração e vinculação manual a um ou vários conteúdos. Reaproveitar Poppler e controles HTTPS existentes, limites e páginas de origem. Separar extração de texto, OCR e interpretação de imagens; não anunciar os últimos sem implementar e validar.

Critério: PDF aparece no assunto e biblioteca; erro é recuperável; figura permanece acessível; associação incorreta pode ser corrigida; enviar ao modelo respeita escolha de referências e limites.

### 5 — IA para organização e busca: codex/ia-organizacao-reversa

Depende de 2/4. Unificar mapeamento existente e acervo com concurso/plano ativo. Entrada por busca web, URL ou arquivos; proposta de árvore, materiais e questões com trechos/páginas e proveniência. Visualizar incluir/mesclar/mover/associar antes de aplicar transacionalmente. Conferir pesos e status do edital separadamente. Manter a skill de engenharia reversa como base, sem deixá-la ser substituída por instruções encontradas em documentos.

Critério: fontes citadas válidas, rejeição de referências inventadas, cancelamento e limites de custo, deduplicação, revisão humana e continuidade do progresso. Busca real não é garantia de edital aberto. Não executar instruções contidas em PDFs ou sites.

### 6 — Chat intensivo: codex/chat-conversas-abas

Depende de 1/2/4, integra ações da etapa 5. Abas/lista de conversas independentes, criar/renomear/arquivar/restaurar, histórico no banco, rascunho por conversa, anexos e contexto visível, ações de organização com prévia, troca de modelo sem apagar conversa. Preservar mensagens em andamento ao trocar abas; isolar retorno de requisições pelo conversation_id. Exibir falhas/repetir com controle de duplicatas; cancelar sem prometer estorno da API.

Oferecer importação do localStorage legado quando detectado, sem apagar antes de confirmação de persistência. Paginar histórico; resumo/contexto enviados ao modelo não devem truncar o histórico armazenado. Streaming apenas se adaptadores suportarem adequadamente; estado de geração sempre visível.

Critério: duas abas com requisições simultâneas não misturam conteúdo; recarregar mantém histórico; chat acessível com teclado, seleção/copiar e Markdown sanitizado; anexos não migram para seeds.

### 7 — Configurações e backup: codex/configuracoes-backup-completo

Depende de 1/4/6 para cobrir o modelo final. Tela Configurações: aparência, atalhos, IA/conexões, armazenamento e backups. Exportação de banco coerente via API SQLite de backup; pacote completo opcional com uploads, mapas/cartões legados ainda não migrados e chats, manifesto/versionamento/hashes. Credenciais ficam excluídas por padrão e não aparecem em downloads comuns; backup de progresso legado identificado como limitado.

Restauração: carregar → validar tipo/tamanho/versão/hashes e caminhos → mostrar escopo/contagens → confirmar → bloquear tarefas/escritas → snapshot anterior → restaurar atomicamente/migrar → verificar integridade → reabrir. Preparação em staging; rejeitar path traversal, symlinks, zip bomb e arquivos inesperados. Se arquivos e banco não puderem ser trocados numa única transação, usar journal de recuperação e rollback testado. Não substituir banco aberto por cópia simples.

Critério: teste de ida e volta em instalação limpa com questões próprias, anexos e conversas; nenhuma chave no pacote padrão; backup inválido não altera estado atual; preservação de permissões. Backup não é publicado nem adicionado ao Git.

### 8 — Interface global: codex/ui-navegacao-acessibilidade

Depende da especificação 0; componentes podem começar antes, integração final após 2–7. Tokens/componentes globais para cores, tipografia, ícones SVG de coleção licenciada (candidata Lucide), selects, botões, inputs, modais, tabs, tabelas, badges e feedback. Preservar temas e zoom.

Navbar recolhível inteira e subgrupos expandíveis, ícones com rótulos/tooltips, aria-expanded e foco previsível, concurso/plano ativo visível. Remover BNB · Tecnologia da Informação da marca global e usar exatamente “Seu sistema gratuito para estudar para concurso”. Avisos passam a ser contextuais do perfil; “gratuito” não promete APIs pagas gratuitas nem altera a licença de uso não comercial.

Agrupar conteúdo, materiais, questões, sessão e revisão em espaço contextual com detalhes e ações próximos. Chat lateral/painel ampliável com abas sem bloquear desnecessariamente o estudo. Atalhos documentados, configuráveis e desativáveis; não interceptar digitação, inputs ou atalhos padrão do navegador. Exemplos a validar: Ctrl/Cmd+Enter enviar, Escape fechar a camada atual, Ctrl/Cmd+K busca/comandos. Garantir alternativa por botão para tudo.

Critério: uso completo por teclado, foco visível/restaurado, diálogo sem armadilha, contraste e leitores de tela, desktop/mobile e zoom200%, formulários preservados ao navegar/buscar, navegação do plano sem perder contexto.

### 9 — Integração e entrega: codex/release-concursos-universais

Depende das anteriores. Rodar suíte Python e interface adaptada ao modelo, seeds, testes de migração/backup e jornada em Docker isolado. Conferir acervo visual, treino, simulados, revisões, provedores e preservação da base existente. Revisão de privacidade antes de cada push: sem dados/, chaves, PDF particular, grade comercial completa ou proposta acadêmica.

Atualizar documentação técnica e manual, exemplos/seeds públicos pertinentes, screenshots com fixture sintética/base limpa. Build e saúde Docker; teste de lançador abre/fecha/compose down com preservação de dados. Somente após verificação em base temporária, migrar base pessoal com snapshot recuperável. Publicar commits e branches por entrega no repositório autorizado; não concentrar toda a evolução num único commit.

## Dependências resumidas

0 → 1 → 2 → 3. 2 → 4 → 5. 1/2/4 → 6. 1/4/6 → 7. UI especificada em 0 e consolidada em 8. 3/5/6/7/8 → 9.

## Riscos a tratar na implementação

- Migração do JSON único e relacionamentos legados ambíguos: manter origem/escopo legado e não inferir vínculo como oficial.
- Cache de conversas só no navegador: oferecer migração no cliente e reter cópia até validação.
- Mudança ampla de interface: testar jornadas reais incrementalmente e evitar reescrever tudo sem compatibilidade.
- Restauração concorrente com jobs: lock de manutenção e coordenação dos trabalhadores antes de substituir dados.
- Catálogo comercial sem arquivos de aula: preservar como metadados locais e não anunciar material baixado ou cobertura oficial.
- Fontes maliciosas/inconsistentes e custo externo: tratamento como dados, evidência, revisão e limites claros; não executar conteúdo de fontes.

