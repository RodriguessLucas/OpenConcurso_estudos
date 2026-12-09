# OpenConcursos 0.2.0 — espaço universal de estudos

## Começar

Abra Concursos e conteúdos. Cadastre concurso, cargo, ano de referência e situação; Novo cargo / edição adiciona outro perfil ao mesmo concurso; selecione o plano no topo. O atalho BNB Desenvolvimento 2026 cria um planejamento pré-edital, sem afirmar edital publicado, banca ou vagas. Neste computador ele também encontra a grade particular já extraída e apresenta a prévia para conferência. Em outra instalação, importe o arquivo grade-organizada.json, se disponível legitimamente.

A grade preserva duas modalidades, disciplinas, tópicos e ordem original: 1.008 entradas na aba de vídeo (uma é aviso), 72 PDFs, 69 nós de programa e 1.151 registros contando a hierarquia do catálogo. Não contém os vídeos nem as apostilas; referências comerciais não integram os seeds oficiais ou o repositório público. Reimportar o mesmo arquivo no mesmo plano não duplica a grade.

## Programa e estudo

Crie disciplinas, tópicos e subtópicos; use Editar para mudar título, pai, ordem, notas e peso. Ciclos e pais de outro plano são rejeitados. Pesos exigem conferência. Remover um item retira o vínculo do programa; conteúdos, documentos, questões e histórico são preservados. Pais com filhos precisam ser reorganizados antes. Concursos podem ser arquivados e restaurados.

Reutilizar conteúdo vincula um conceito existente a outro plano sem copiar arquivos ou questões. Título, vínculos e histórico por conteúdo são compartilhados; esta versão não cria tentativas duplicadas por plano.

Ao selecionar um conteúdo, associe referências da biblioteca e questões reais do banco. O treino abre apenas os IDs associados. Estudar e agendar revisão abre o espaço de estudo existente, preservando sessões e revisões. O programa universal não muda a origem de uma questão oficial: usar uma questão do BB para preparar BNB não a transforma em questão do BNB.

As questões e conteúdos legados continuam acessíveis em suas telas. As novas associações são explícitas; não classificamos automaticamente os 555 itens como se pertencessem a cada tópico da grade.

## Arquivos e IA

Importar PDF/texto leva ao fluxo Inserir conteúdos. Depois de guardar o arquivo, escolha-o no conteúdo para vincular ou use Organizar com referências e IA. É possível selecionar até quatro documentos com texto, até 24.000 caracteres de cada por pedido. A IA recebe a skill de engenharia reversa e a árvore atual; deve devolver evidência literal de cada assunto. Itens sem suporte textual são descartados.

Na prévia, confira os trechos e escolha criar assunto ou associar o documento a um conteúdo existente. Aplique somente os selecionados após marcar revisão. Títulos idênticos no programa podem ser reutilizados; não são mesclados silenciosamente por semelhança. PDFs digitalizados sem texto precisam de transcrição; OCR e interpretação visual não são prometidos.

Estratégia e fontes mantém o mapeamento documental, busca web real, incidência da amostra, ciclos e cartões para Anki. O botão dentro do concurso prepara um perfil correspondente para esse fluxo. Aplicar assuntos conferidos no mapeamento também os vincula ao programa universal ativo, preservando o ID de conteúdo e as referências. Confira o plano ativo antes de aplicar. Resultados de busca não confirmam inscrição aberta. Provedores podem consumir créditos; as respostas continuam sujeitas a conferência.

## Conversas

Conversas com IA oferece abas independentes, criar/renomear/arquivar/restaurar, histórico no SQLite e referência da biblioteca por pedido. Pedir ajuda em questão/conteúdo abre uma conversa contextual persistente. O servidor mantém as mensagens completas; o modelo recebe até 12 mensagens anteriores e os recortes de referência da integração atual.

Trocar abas durante geração preserva o destino da resposta. A opção de gerar questões pelos erros mantém a revisão independente antes de salvar no banco próprio. Organizar arquivos abre o fluxo de propostas, com prévia; a conversa não executa alterações arbitrárias no banco.

Em Conversas arquivadas e migração, importe o cache antigo do navegador. O cache original permanece para conferência; repetir a importação cria outra cópia. Só conversas já salvas no servidor entram no pacote de backup. Rascunhos ainda não enviados ficam na sessão da página e podem se perder ao recarregar.

## Configurações e backup

Baixar backup completo gera ZIP com SQLite (incluindo chats), acervo particular, perfis/mapas/cartões e referências particulares. Usa cópia consistente do SQLite, manifesto e SHA-256. Chaves, tokens e configurações de conexão ficam excluídos. Os materiais e seeds públicos acompanham o repositório e precisam estar presentes na instalação de destino.

Restaurar começa pela validação e prévia. Confira o número de questões/arquivos e marque a confirmação. A operação preserva as conexões locais atuais e cria um ZIP anterior em dados/backups. Pacotes com caminhos inseguros, arquivos repetidos, hashes incorretos ou esquema incompatível são rejeitados. Limites: interface até 85 MB compactados, servidor até 300 MB expandidos e 20.000 entradas. Pacotes de credenciais não são suportados por esse fluxo.

A restauração aguarda tarefas em andamento e bloqueia operações concorrentes. Falhas da operação fazem rollback; um journal permite recuperar os arquivos anteriores no próximo início do servidor se o processo for interrompido durante a troca. Não substitua manualmente um SQLite aberto. Para acervos maiores, encerre o app e copie dados/ com permissões preservadas; essa cópia manual pode conter segredos e deve permanecer privada.

O JSON antigo de progresso continua em uma seção de compatibilidade, identificado como limitado.

## Interface

Menu principal e subgrupos recolhíveis, ícones SVG locais, foco visível, temas e seleções globais pesquisáveis. Ctrl/⌘ K abre navegação/conteúdos; Ctrl/⌘ Enter envia no chat; Escape fecha diálogos nativos. Atalhos podem ser desabilitados em Configurações. Abas de conversa aceitam setas esquerda/direita. O lançador mantém os controles de zoom existentes.

## Arquitetura e transição

A versão adota modelo híbrido deliberado: concurso/programa/vínculos/grade/chat são relacionais, com índices e chaves estrangeiras, no mesmo SQLite. O estado de questões, tentativas, sessões, revisões e simulados existente permanece canônico na API legada. Não há uma sincronização de duas cópias graváveis dessas entidades; vínculos universais referenciam os IDs atuais. As tabelas de migração experimental questions/activity da fundação não são alimentadas automaticamente em produção.

Essa escolha substitui o corte integral planejado inicialmente: evita arriscar o histórico particular e permite entregar o novo fluxo sem reescrever simultaneamente todos os módulos legados. Uma migração integral desses módulos é evolução posterior, não condição para usar esta versão. O utilitário preparar_migracao_universal continua disponível apenas para testar em cópia isolada.

Na primeira chamada ao catálogo, uma cópia SQLite é criada antes de adicionar as tabelas. Perfis/mapas e acervo JSON existentes continuam em seus módulos e entram no backup; não são apagados nem reclassificados como oficiais. Sem mudança de banco, framework ou dependência de CDN.

## Validação e limites

Testes de serviço cobrem CRUD, hierarquia, referências, grade, revisão de propostas, conversas, conflitos, backup/restauração e recuperação. A grade completa foi importada em Docker isolado, sem conexões/chaves pessoais e sem chamadas pagas. Suíte de interface exercita catálogo, abas, configurações e navegação em DOM simulado. O navegador local não esteve disponível nesta sessão, portanto não houve inspeção visual real ou novas capturas; acessibilidade visual/mobile e ergonomia ainda precisam dessa verificação. Testes não demonstram eficácia pedagógica.

Validação final: 111 testes Python e toda a suíte JavaScript passaram. Docker atualizado e saudável em 127.0.0.1:8765. Snapshot privado criado antes da atualização; o JSON do estado anterior foi comparado por hash após importar a grade e permaneceu idêntico.
