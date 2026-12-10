# oConcurso — banco de questões e estudos de TI

Aplicação pessoal para estudar tecnologia, com biblioteca offline, questões de provas oficiais, simulados com cronômetro, revisões e progresso persistente.

Veja também [configuração e execução](CONFIGURACAO_E_EXECUCAO.md) e os [seeds públicos](../seeds/README.md).

## Abrir pelo ícone

Clique em **oConcurso** na Área de Trabalho ou no menu de aplicativos. O lançador abre uma janela própria com o sistema e inicia o Docker automaticamente. Feche essa janela ou clique no botão **Sair** da barra superior para executar `docker compose down`. Aguarde a mensagem de encerramento; o banco e os materiais ficam preservados nas pastas do projeto.

Provas e PDFs abrem no navegador externo; fechar essas abas não encerra o sistema. Somente fechar a janela principal ou usar seu botão Sair encerra o Compose. Não abra uma segunda janela do lançador para o mesmo projeto.

O executável local é `./oConcurso`; gere `oConcurso.desktop` com `python3 scripts/instalar_atalho.py`. Ele usa o ícone em `launcher/icone.svg`. O lançador usa Python, GTK 3 e WebKitGTK 4.1, já disponíveis neste PC, além do Docker. Se o Docker não iniciar ou não encerrar, a janela informa o erro e permite tentar o encerramento novamente; os detalhes ficam em `dados/launcher.log`. Os atalhos usam o caminho atual do projeto e precisam ser atualizados caso a pasta seja movida.

## Zoom e navegação

Na barra superior da janela, use **−** para diminuir, **+** para aumentar e o botão da **porcentagem** para voltar a 100%. Também funcionam `Ctrl + +`, `Ctrl + −`, `Ctrl + 0` e `Ctrl + rolagem do mouse`. O zoom varia de 50% a 200% e fica salvo em `dados/interface.json` entre aberturas.

O menu segue o fluxo: **Estudar** (conteúdos, biblioteca e revisões), **Praticar** (questões, simulados e erros), **Acompanhar** (relatórios e histórico) e **Ferramentas** (IA e classificação). A lista lateral tem rolagem própria em janelas menores.

## Rodar com Docker

```bash
docker compose up -d --build
```

Abra **http://127.0.0.1:8765**. Frontend HTML/JS, backend Python e banco SQLite rodam juntos no serviço `oconcurso`. O SQLite é criado no primeiro início a partir dos seeds oficiais; não existe banco de usuário pré-carregado na imagem ou no repositório. Não precisa de outro servidor. O contêiner roda sem root; a porta fica disponível apenas neste PC.

```bash
docker compose ps
docker compose logs --tail=50
docker compose stop
docker compose start
```

O progresso fica em **`dados/estudos.sqlite3`**, com bind mount fora do contêiner. Recriar a imagem ou executar `docker compose down` preserva esse arquivo. Não apague a pasta `dados/`. O diretório `materiais/` é montado somente para leitura. O usuário do contêiner é UID/GID 1000; se mover para um PC com outro usuário, ajuste a propriedade das pastas ou o `user` no Compose para permitir gravação em `dados/`.

Alternativa sem Docker, com Python 3.10+ (para OAuth, instale `python3 -m pip install -r requirements.txt`):

```bash
./iniciar.sh
```

Use uma opção por vez, pois ambas usam a porta 8765. Para outra porta, `./iniciar.sh --port 8766`.

## Banco de questões

- Questões oficiais de BNB, BNDES, Banco do Brasil, Banco Central, Serpro, CNU e Caixa TI RS.
- Busca por enunciado, alternativas e origem; filtros por banca, órgão, ano, disciplina, prova/cargo, formato, desempenho e favoritas.
- Alternativas selecionáveis e gabarito revelado após conferir a resposta.
- Favoritas, anotações e ajuste da classificação temática, sem alterar a origem oficial.
- Caderno de erros, registro de chutes e revisões em 1/7/30 dias.
- Cadastro manual de questões adicionais e exportação/restauração do progresso em JSON.
- Gabaritos definitivos ou alterados vinculados ao PDF. As anuladas ficam disponíveis para consulta e são excluídas dos simulados.

A extração é automática e **não foi revisada manualmente item por item**. Enunciados, alternativas e páginas originais estão vinculados. Figuras, código, tabelas, negrito e textos compartilhados podem perder informação no texto extraído: abra **Ver páginas originais** ou o caderno completo. A classificação por disciplina também é automática e pode ser corrigida em **Classificar / anotar**.

As cópias da Caixa RS são fac-símiles públicos dos documentos da Cesgranrio hospedados no Qconcursos, identificados como espelhos. Não foi extraído conteúdo privado, comentários pagos ou banco proprietário de nenhuma plataforma.

## Simulados

1. Abra **Questões** ou **Simulados** e aplique os filtros.
2. Escolha a quantidade (até 200), o tempo (1 a 600 minutos) e a ordem.
3. Escolha a correção: +1 acerto/0 erro ou +1 acerto/−1 erro para Certo/Errado.
4. Inicie e use o cartão de respostas para navegar. Pode marcar para revisar ou indicar chute.
5. Finalize para ver acertos, erros, brancos, pontos, desempenho por disciplina e correção de cada item.

As respostas são salvas a cada marcação. O prazo é definido no servidor e **não pausa ao fechar ou recarregar**. Se o sistema estiver desligado quando o prazo acabar, ele encerra o simulado na próxima consulta, usando o prazo original. O resultado usa uma cópia das questões do momento da criação, preservando o histórico mesmo após novas importações. Só um simulado fica ativo por vez.

A correção reproduz as regras de pontuação selecionadas, não todos os pesos, cortes, duração ou condições de cada edital. Um simulado com filtros é treino baseado em questões oficiais, não uma nova prova oficial. Questões não respondidas ficam em branco e não entram no indicador de tentativas do treino; aparecem separadamente no resultado do simulado.

## Conteúdos guardados no PC

| Pasta/arquivo | Conteúdo |
| --- | --- |
| `materiais/provas/` | PDFs originais de editais, provas, gabaritos e padrões de resposta |
| `materiais/referencias/` | Referências técnicas públicas |
| `materiais/paginas/` | Imagens de páginas para preservar figuras e código |
| `conteudos/provas/` | Cópia física dos PDFs de estudo |
| `conteudos/referencias/` | Cópia física das referências |
| `conteudos/extraidos/` | Texto integral dos PDFs, com e sem layout, e relatório de extração |
| `conteudos/questoes-extraidas.json` | Cópia exportada do banco inicial de questões |
| `conteudos/fontes.json` | Origens, data, hashes e situação dos downloads |
| `dados/estudos.sqlite3` | Banco do usuário: sessões, questões, tentativas, simulados e revisões |
| `dados/backups/` | Estado anterior a cada gravação |
| `CATALOGO.md` | Lista navegável dos materiais e questões por órgão |
| `GUIA_DE_ESTUDO.md` | Roteiro de preparação |

Para copiar novamente os conteúdos após outra coleta:

```bash
python3 scripts/salvar_copia_conteudos.py
```

Copie a pasta inteira do projeto para outro PC para levar também PDFs, imagens e banco. O backup JSON exportado pela interface guarda o progresso, sem os arquivos de mídia. Antes de copiar manualmente o SQLite enquanto estiver em uso, pare o serviço com `docker compose stop`, copie e depois use `docker compose start`. Os backups automáticos não têm limpeza automática.

## Atualizar e extrair materiais

Os scripts de coleta usam internet e `curl`. A extração usa Poppler (`pdftotext`, `pdftoppm`, `pdfinfo`) no computador de manutenção; esses programas não são necessários para rodar o sistema Docker com os materiais já preparados.

```bash
python3 scripts/mais_provas_ti.py
python3 scripts/baixar_bb.py
python3 scripts/baixar_caixa_rs.py
python3 scripts/extrair_questoes.py
python3 scripts/atualizar_catalogo.py
python3 scripts/salvar_copia_conteudos.py
```

Execute sequencialmente. O backend incorpora novos IDs e atualiza os dados oficiais, preservando sessões, tentativas, simulados, favoritas e anotações pessoais. O resultado da extração fica em `seeds/questoes.json`; o progresso do usuário é o SQLite. Os coletores iniciais de teoria são `coletar.py`, `complementar.py` e `expandir_ti.py`. Não execute o antigo `importar_bnb.py` para atualizar o banco completo: ele é apenas o importador inicial, restrito a itens textuais.

Há documentos complementares de outras áreas nos cadernos completos (por exemplo, BCB Economia). O banco interativo prioriza os cadernos específicos de TI. Discursivas ficam nos PDFs e textos extraídos; não são corrigidas automaticamente.

## Classificação, relatórios e assistente IA

**Classificação:** a área/cargo é vinculada ao caderno original. O tema foi inferido por análise assistida por regras com indícios e confiança; isso não é um subassunto oficial nem revisão manual de todos os itens. A aba Classificação permite revisar disciplina, subassunto e dificuldade estimada, preservando a informação do caderno. As revisões pessoais não são apagadas pela atualização das questões. As sugestões de uma IA configurada podem ser guardadas separadamente e precisam ser revisadas. Filtros por assunto, origem e status de revisão ficam no banco de questões.

**Relatórios:** selecione datas para consultar tentativas, acerto por disciplina, chutes, evolução diária, transição de erro para acerto, estudo dos conteúdos, revisões e simulados. O status de conclusão dos conteúdos é o atual; as sessões respeitam as datas. O tempo de treino passa a ser registrado nas novas tentativas, somente com a questão visível e a janela ativa. Tempos antigos não são inventados. Compare eficiência entre conjuntos semelhantes: as medidas não são estimativa de aprovação. O relatório pode ser exportado em JSON.

**Assistente IA:** suporta Chat Completions da OpenAI/APIs compatíveis, Messages da Anthropic, generateContent do Gemini e Ollama pela API compatível. Informe seu provedor, endpoint e identificador do modelo e, quando necessário, sua própria chave de API. A integração não conecta automaticamente esta conversa do Codex ou sua assinatura de chat. Na primeira utilização envie um pedido curto para conferir a configuração do provedor. Não há chamadas automáticas nem instalação/download de modelos locais.

É possível pedir explicações das alternativas, análise de classificação, estudo do assunto ou geração de 1 a 10 questões. Escolha uma questão e/ou um material local. Do material escolhido é enviado apenas o trecho inicial de até 16 mil caracteres (HTML/texto ou texto já extraído do PDF); textos de apoio e imagens não são enviados automaticamente. Para outra seção de um documento, cole o trecho no campo de referência. O histórico das consultas fica na tabela `ai_runs` do SQLite; a exportação de progresso JSON não inclui esse histórico separado.

Respostas da IA podem conter erros. Questões geradas passam por validação de formato e revisão explícita do usuário antes de entrar no banco, identificadas como IA. Explicações de IA e sugestões de classificação podem ser salvas sem substituir o gabarito oficial. Há também o modo **Preparar pedido para outro chat** e importação de JSON, sem conexão de API.

A chave fica apenas em `dados/ia-config.json`, com permissão 0600, excluída da imagem Docker e dos backups JSON de progresso. Ela permanece no PC e será incluída se você copiar a pasta inteira `dados/`. Salvar configuração não confirma que a chave ou o modelo funcionam; isso só pode ser confirmado com uma chamada real. O Ollama precisa estar acessível a partir do contêiner via `host.docker.internal`; nenhum serviço local foi reconfigurado automaticamente.

Referências dos adaptadores: [OpenAI Chat](https://developers.openai.com/api/reference/resources/chat), [Claude Messages](https://platform.claude.com/docs/en/api/messages), [Gemini](https://ai.google.dev/gemini-api/docs/text-generation).

## Verificação

```bash
python3 -m unittest discover -s testes -v
node --check sistema/app.js
node --check sistema/bank.js
```

A suíte usa bancos temporários e cobre persistência, backup/restauração, conflitos, validação de dados, pontuação, exclusão de anuladas, cópia do enunciado no simulado, idempotência de finalização e recusa de respostas após o prazo.

## Chat em pop-up, biblioteca local e banco próprio

Os botões **Pedir explicação à IA** e **Analisar com IA** abrem um chat sobre a página atual. Se já existir conexão e for a primeira mensagem daquela questão, a explicação solicitada é enviada imediatamente; sem conexão, o chat oferece a configuração rápida. É possível continuar perguntando, salvar a resposta na questão e fechar sem perder a página. O chat mantém até 12 mensagens por contexto no navegador; consultas feitas ao provedor também ficam no histórico do SQLite. Durante um simulado ativo, o atalho de ajuda fica desabilitado para preservar o modo prova.

Em **Conectar IA** ou na aba **Assistente IA**, há configurações independentes:

- **Consultar materiais locais:** busca lexical em HTML/texto e PDFs já extraídos, inclusive trechos no meio do documento. Seleciona até cinco trechos de aproximadamente 1.600 caracteres, com no máximo dois por arquivo, e inclui referências verificáveis. Funciona no backend para todos os provedores. Não é uma leitura integral de todos os materiais, nem pesquisa na internet. Se não houver correspondência, não inventa fontes. Documentos com fórmulas/imagens podem exigir conferência no PDF.
- **Usar resumo de erros/chutes:** identifica os assuntos com mais erros/chutes entre as últimas 150 tentativas e orienta os treinos. São contagens de dificuldades, não estimativa de domínio; assuntos mais praticados podem acumular mais erros.
- **Gerar rascunho automaticamente ao abrir o chat geral:** opção desativada por padrão. Com modelo configurado e erros registrados, solicita três questões de dificuldade mista ao abrir uma conversa geral vazia. Isso utiliza a API e pode consumir créditos. Não há agendamento, chamada em segundo plano com o app fechado nem inclusão automática no banco. Também há o botão **Gerar treino pelos erros** no chat e em Relatórios.

O chat e a aba IA enviam somente os contextos exibidos/selecionados, trechos encontrados quando habilitados e, para treino adaptativo, resumo dos assuntos com dificuldades. O histórico anterior do chat é limitado antes de enviar. Sem chave, **Preparar para outro chat** monta o pedido com os mesmos critérios e fontes, sem chamar uma IA externa.

### Critérios do banco próprio oConcurso — Concurso TI v1

As questões geradas são identificadas como **Banco próprio · IA**, separadas de provas oficiais. Devem conter:

1. Enunciado autossuficiente, claro, pertinente ao conteúdo e com dados/códigos completos.
2. Cinco alternativas distintas, uma única correta e distratores plausíveis, sem pistas de tamanho ou linguagem.
3. Gabarito coerente, solução explicada e justificativa individual de A, B, C, D e E.
4. Dificuldade estimada **Fácil**, **Média** ou **Difícil**; pedidos mistos devem distribuir níveis. Não é dificuldade calibrada por uma banca.
5. Originalidade, rigor de concurso, referências reais quando usadas e ausência de apresentação como item oficial.
6. Revisão explícita do usuário antes de salvar, inclusive ambiguidade, correção técnica, gabarito, distratores e nível de dificuldade.

As validações automáticas conferem formato, quantidade, alternativas distintas, dificuldade declarada e presença das justificativas. Elas **não provam correção semântica, originalidade ou equivalência à qualidade de uma banca oficial**. A revisão continua necessária. Rascunhos inválidos não são incluídos; duplicatas exatas são ignoradas no importador do chat. Questões revisadas passam a aparecer nos filtros de origem e dificuldade e podem ser usadas em simulados.

Formato de importação de outra IA:

```json
[
  {
    "prompt": "Enunciado completo da questão",
    "options": {"A": "Alternativa A", "B": "Alternativa B", "C": "Alternativa C", "D": "Alternativa D", "E": "Alternativa E"},
    "answer": "A",
    "explanation": "Resolução e fundamento técnico",
    "difficulty": "Média",
    "rationale": {"A": "Por que é correta", "B": "Por que é incorreta", "C": "Por que é incorreta", "D": "Por que é incorreta", "E": "Por que é incorreta"}
  }
]
```

### Login rápido

O app oferece login direto com **ChatGPT**, **Google/Gemini** e **OpenRouter**, além de chave de API e Ollama local. ChatGPT depende de elegibilidade e permissão de uso do plano; Google requer preparar o cliente OAuth do app uma vez. Veja o [guia de configuração](CONFIGURACAO_E_EXECUCAO.md#login-direto-no-aplicativo). Não há reaproveitamento de tokens do Codex nem da sua sessão de navegador.

## Várias conexões de IA

Em **Assistente IA → Conexões de IA**, cole a chave e clique em **Conectar**. Prefixos conhecidos identificam o provedor; chaves ambíguas pedem uma seleção. O sistema consulta os modelos disponíveis antes de salvar. É possível cadastrar várias contas, selecionar o modelo de cada uma, ativar/pausar conexões e escolher qual está **Em uso**. APIs compatíveis como 9Router podem ser cadastradas por URL. A configuração anterior é preservada como “Minha conexão”. Detalhes e limitações estão no guia de configuração.

## Histórico Git

O repositório foi criado após a implementação inicial. Os commits organizam o estado existente por assunto (referências, dados, backend, frontend, execução, testes e documentação), sem reconstruir artificialmente versões passadas. A partir desta base, novos ajustes recebem commits próprios. Chaves, logs, caches e o SQLite em uso são ignorados; somente os seeds públicos em `seeds/` são compartilhados, sem banco de usuário pronto. A versão pública usa o nome OpenConcursos; o lançador e os nomes internos ainda preservam oConcurso. Repositório: https://github.com/RodriguessLucas/OpenConcurso_estudos.

## Guia de modelos no aplicativo

Dentro de **Conexões de IA → Quais modelos usar?**, filtre opções locais, gratuitas e pagas. O guia inclui Nemotron/NVIDIA, Gemini, DeepSeek, GPT, Claude e modelos Ollama, com fontes, IDs e limitações. As sugestões não foram avaliadas em benchmark próprio. Veja [modelos recomendados](MODELOS_RECOMENDADOS.md).

### Conectar sem campos técnicos

Escolha um cartão em **Conectar IA**. Para **9Router**, informe URL e chave, carregue o catálogo e selecione seu combo pelo nome exato. Para Google, o login preparado abre o navegador; a preparação aceita um JSON e preenche os códigos automaticamente. **Usar chave do AI Studio** oferece o caminho por chave, sem cadastro OAuth. O aviso de bloqueio de organização do ChatGPT tem ajuda própria e alternativa de conexão; essa política precisa ser revista no ChatGPT. Veja o [passo a passo](CONFIGURACAO_E_EXECUCAO.md#conexão-simples-e-9router).

## Markdown, conversa e busca de questões

As respostas da IA aparecem formatadas em Markdown no chat, nas análises salvas e no histórico: títulos, negrito, listas, tabelas, links e blocos de código. As bibliotecas estão incluídas no projeto, funcionam offline e o HTML é sanitizado antes da exibição.

**Limpar conversa** remove mensagens, fontes, texto em edição e rascunhos de questões da conversa atual neste navegador. Preserva a questão de contexto, a conexão, as questões/explicações já salvas e o histórico de pedidos da aba IA. **Nova conversa** também começa sem mensagens e rascunhos.

No banco de questões, sem filtros, a ordem é aleatória e fica estável ao responder, favoritar ou paginar. **Buscar** sem filtros sorteia uma nova ordem; com filtros, respeita a busca. A exclusão padrão das anuladas continua ativa. O seletor de referências da aba IA mostra até 20 questões aleatórias quando a busca está vazia e até 100 correspondências quando há um termo; **Buscar** atualiza a lista. A escolha de uma referência continua opcional e não dispara uma chamada à IA.

Testes completos do frontend, incluindo Markdown e sanitização:

```bash
npm ci --prefix testes --ignore-scripts
npm test --prefix testes
```

Node e essas dependências são usados apenas nos testes; o aplicativo continua sem etapa de build JavaScript. As versões e licenças do Markdown estão em `sistema/vendor/README.md`.

## Dados pessoais fora do Git

Todo o conteúdo de `dados/` fica apenas no PC: banco SQLite, questões próprias, progresso, histórico de IA, chaves, conexões e backups. Apenas `dados/.gitkeep` é versionado para criar uma pasta vazia no clone. O diretório também é excluído do contexto de build Docker.

O compartilhamento usa `seeds/`: questões oficiais, tópicos iniciais e catálogo público. O executável constrói a imagem, monta os seeds somente para leitura e o backend cria/atualiza o banco ao iniciar, preservando os registros pessoais existentes. Para validar: `python3 scripts/validar_seeds.py`. Para aplicar sem abrir a janela: `python3 scripts/aplicar_seeds.py`.

Nunca exporte a base pessoal para o repositório. As cópias particulares existentes permanecem somente na pasta privada de backups. Restauração opcional: `python3 scripts/restaurar_base.py /caminho/backup-particular.sqlite3`, com o app encerrado; `--substituir` preserva antes uma cópia datada do banco local existente.

## Revisão visual, avaliação independente e prática

Ao gerar questões, uma revisão em conversa separada acontece em segundo plano: uma chamada extra de API por questão. Abra **Revisar questões e qualidade** para ver um modal com a questão formatada, alternativas, gabarito, justificativas, exemplos oficiais e dez critérios de qualidade. É possível editar e reavaliar; a confirmação humana permanece necessária. Veja a [rubrica Concurso TI v2](CRITERIOS_DE_QUALIDADE.md), incluindo limites, custos e ressalvas.

Depois de salvar, **Responder às questões salvas** abre somente esse lote no banco. Uma questão já respondida fica bloqueada; **Limpar questão** permite nova tentativa sem apagar o histórico. Esse desbloqueio fica salvo neste navegador até outra resposta. Os simulados mantêm seu fluxo próprio de marcação antes da finalização.

Treinos baseados em erros/chutes têm sugestões na visão geral, banco, caderno de erros e relatórios. **Atividades IA** mostra geração, progresso da revisão, falhas e conclusão enquanto você navega, com atalho para abrir a revisão ou responder ao lote salvo. O histórico da aba IA também permite reabrir rascunhos gerados.

## Modo escuro

O botão de sol/lua na barra lateral, acima de **Seu progresso, no seu PC**, alterna os modos claro e escuro. A preferência fica salva neste navegador e é aplicada antes de carregar a interface. Sem uma escolha salva, o app acompanha o tema do sistema. O tema também se aplica ao chat, revisão de qualidade, formulários e notificações; os documentos originais preservam suas cores. Em telas pequenas, o botão permanece disponível após a navegação.

## Conteúdos, biblioteca e revisões integrados

Cada conteúdo agora tem um **espaço de estudo** com materiais relacionados, questões para responder na própria página, registro de sessão, anotações e agendamento/conclusão de revisões. Os cartões de conteúdos mostram métricas e prioridade; Revisões apresenta agenda, pendências, histórico e pontualidade. A biblioteca permite vincular uma referência e abrir o conteúdo correspondente.

Os botões de referência local mostram trechos e origem; a IA pode sugerir o que ler. A busca de vídeos oferece consulta direta no YouTube e integração opcional com YouTube Data API v3 para listar resultados reais, sem inventar vídeos ou afirmar que foram assistidos. Veja [funcionamento, métricas, privacidade e configuração](ESTUDO_INTEGRADO.md).

## Meu estudo de hoje e trilha integrada (0.3.0)

Selecione seu plano em Concursos e conteúdos e abra Meu estudo de hoje. Use Cronograma para conferir uma proposta antes de aplicar; Diagnóstico dos erros para revisar a causa e criar recuperação; Referências em vídeo para buscar e vincular aulas ao tópico. [Passos completos, critérios e limites](TRILHA_DE_ESTUDOS.md).

## Correção visual das questões (0.3.2)

Antes de conferir, azul indica apenas sua seleção. Depois de conferir ou ao abrir a correção do simulado: verde identifica o gabarito, vermelho a alternativa errada escolhida. Se acertou, sua escolha recebe verde e o rótulo “Sua resposta · correta”. Em branco, apenas o gabarito é destacado. Os rótulos também permitem identificar os estados sem depender da cor. Limpar questão retira o feedback para uma nova tentativa, preservando o histórico.

O padrão vale para questões textuais/gráficas, estudo por conteúdo e prévia dos rascunhos próprios. No simulado ativo o gabarito permanece oculto. Pontuação e respostas antigas não foram alteradas.

![Erro e gabarito com cores distintas em dados de demonstração](imagens/feedback-alternativas-0-3-2.jpg)

## Buscar novamente e histórico de respostas (0.3.3)

No Banco de questões, clicar em **Buscar** ou pressionar Enter no campo de busca libera uma nova tentativa em todos os resultados do filtro, incluindo outras páginas. O efeito é o mesmo de Limpar questão: remove a seleção e a correção visual, sem apagar respostas anteriores. Digitar ou alterar um filtro, por si só, não limpa; a limpeza acontece ao confirmar a busca. Questões fora do resultado e respostas dos simulados permanecem preservadas.

Cada confirmação em **Conferir resposta** cria uma tentativa nova, mesmo quando a questão já foi respondida antes. As estatísticas incluem essas repetições. Selecionar uma alternativa sem conferir não cria uma tentativa. Limpar/buscar não registra resposta vazia nem apaga tentativas; o marcador para liberar o treino fica no navegador, enquanto as respostas confirmadas ficam no banco local.
