# Configurar e executar

## Requisitos

Docker Engine com Compose v2, ou Python 3.10+ e as dependências de `requirements.txt` para executar sem Docker com OAuth. O lançador de janela no Linux requer Python GI, GTK 3 e WebKitGTK 4.1. Em Debian/Ubuntu: `python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1`. Para processar PDFs enviados pela interface sem Docker, instale também Poppler (`poppler-utils`); a imagem Docker já o inclui. O frontend não requer Node nem build; Node é usado apenas nos testes JavaScript.

## Inicialização

Na raiz do projeto:

```bash
# Iniciar backend, frontend e SQLite no mesmo serviço
docker compose up -d --build
# Verificar
docker compose ps
docker compose logs --tail=50
# Encerrar, preservando dados e materiais
docker compose down
```

Abra http://127.0.0.1:8765. Para usar a janela com ícone, execute `./oConcurso`: ela inicia o Compose e o encerra ao fechar ou clicar em Sair. Gere o atalho para este PC com `python3 scripts/instalar_atalho.py`. O arquivo local `oConcurso.desktop` não é versionado; gere novamente se mover a pasta.

Sem Docker: `./iniciar.sh` (ou `./iniciar.sh --port 8766`). Não inicie as duas opções na mesma porta. O contêiner usa UID/GID 1000; a pasta `dados/` precisa ser gravável por esse usuário.

## Conectar provedores de IA

1. Abra **Assistente IA → Conexões de IA** (também disponível no chat).
2. Cole a chave e clique em **Conectar**. O sistema identifica formatos conhecidos e consulta `/models` no provedor para autenticar e listar modelos.
3. Se a chave for ambígua, escolha o provedor e clique novamente. Chaves `sk-` genéricas não permitem distinguir OpenAI de DeepSeek e outros serviços.
4. Use o seletor de modelo e **Usar esta** para escolher a conexão de estudo.
5. Cadastre outras contas/provedores; **Pausar**, **Ativar**, **Testar novamente** e **Excluir** controlam cada cadastro. Pausar ou excluir a selecionada passa para a próxima ativa; se não houver outra, o chat fica sem conexão.

A identificação usa prefixos locais; não testa uma chave em vários provedores. São oferecidos OpenAI, Gemini, Claude, Groq, OpenRouter, DeepSeek, Ollama e APIs compatíveis como 9Router. Para estas últimas, escolha **9Router / outra API compatível** e informe a URL base, normalmente terminada em `/v1`, usando o endereço configurado no seu serviço. O servidor precisa expor um catálogo `/models` autenticado. O teste do catálogo não garante cota ou compatibilidade de todos os modelos com chat; confirme com uma pergunta curta.

Para Ollama no Docker, o padrão é `http://host.docker.internal:11434/v1`; o modelo precisa estar instalado e o serviço acessível ao contêiner. Fora do Docker, pode usar API compatível e `http://localhost:11434/v1` sem chave no cadastro Ollama, ajustando a URL exibida. Nunca use `localhost` para apontar do contêiner ao host; ali ele significa o próprio contêiner.

As preferências de biblioteca local e treinos pelos erros valem para qualquer conexão. Apenas uma conexão recebe cada pedido; não há envio simultâneo, balanceamento nem troca silenciosa de provedor em caso de erro de API. Treinos automáticos continuam opcionais e exigem revisão antes de salvar questões.

As chaves ficam em `dados/ia-config.json`, com permissão 0600, e não são retornadas ao frontend, exportadas em backups do progresso ou versionadas no Git. O arquivo usa proteção por permissão do sistema, não criptografia. Login direto também está disponível para ChatGPT, Google/Gemini e OpenRouter; veja a seção correspondente abaixo. OTP é controlado pelo site de cada provedor. A conexão anterior é reconhecida como “Minha conexão”.

## Seeds públicos e banco privado

O repositório compartilha somente `seeds/questoes.json` (oficiais), `seeds/conteudos.json` (estado inicial), `seeds/biblioteca.json` (fontes públicas), o código e as cópias de referência em `materiais/` e `conteudos/`. Nenhum SQLite de usuário é distribuído.

O executável executa `docker compose up -d --build`, usando o cache de build. Os seeds são montados somente para leitura; a inicialização do backend cria o banco SQLite se ele não existir ou incorpora novos IDs/campos oficiais se já existir. Questões próprias, respostas, sessões, simulados, favoritas, notas, análises de IA e configurações locais permanecem preservados.

Todo `dados/` é ignorado pelo Git e excluído do contexto de build; apenas `.gitkeep` cria o diretório vazio no clone. Não versionar banco, credenciais, progresso, exportações ou backups particulares. Os coletores operam nos arquivos públicos de `seeds/`, não exportam dados de usuários do SQLite.

```bash
# Validar somente o conteúdo compartilhável
python3 scripts/validar_seeds.py
# Aplicar explicitamente os seeds no banco local (também ocorre no início normal)
python3 scripts/aplicar_seeds.py
```

Para restaurar um backup SQLite particular, encerre o app e use `python3 scripts/restaurar_base.py /caminho/backup-particular.sqlite3`. O script recusa substituir uma base existente sem `--substituir`; quando usado, esse sinalizador cria primeiro uma cópia privada datada em `dados/backups/`. Os backups JSON do progresso continuam disponíveis na interface.

## Verificação

```bash
python3 -m unittest discover -s testes -p 'test_*.py'
node testes/features.test.cjs
node testes/chat.test.cjs
```

Os testes Python abrem servidores HTTP locais temporários. Os testes de IA usam respostas simuladas e não consomem uma API paga.

## Login direto no aplicativo

Em **Conexões de IA → Conectar com sua conta**, escolha:

- **Continuar com ChatGPT**: autorização própria deste aplicativo pelo fluxo oficial para apps pessoais locais. Exige conta/plano elegíveis e autorização do uso do plano. O cliente é registrado dinamicamente, sem copiar tokens do Codex. O modelo é escolhido no catálogo da conta. A inferência usa a Responses API pública, com `store=false`, e só é aceita após a conclusão do stream. Consulte os limites e permissões nas configurações da sua conta ChatGPT.
- **Entrar com OpenRouter**: autorize no site oficial. A autorização gera uma credencial para o app; o consumo utiliza seus créditos OpenRouter, conforme as condições que você aprovar. Pode haver opções de login social no site do provedor.
- **Entrar com Google · Gemini**: requer preparação inicial do próprio cliente OAuth. Habilite Generative Language API no seu projeto Google Cloud; configure consentimento e sua conta como usuário de teste; crie um cliente **Desktop**. Importe o JSON do cliente no formulário “Preparar login Google” ou informe Client ID, secret e ID do projeto. Salve e clique em Entrar com Google. Login não concede automaticamente assinatura Gemini, créditos ou cota de API: as permissões e cotas são as do projeto.

O navegador padrão recebe a autorização. Se a abertura automática for bloqueada, clique no link **Abrir login no navegador**. Após autorizar, o retorno usa `http://127.0.0.1:8765/auth/callback`; a janela do oConcurso reconhece a conexão automaticamente. Em execução sem Docker, usa a porta do servidor Python. Em Docker mantenha a porta publicada igual à interna para que esse callback corresponda ao listener. O fluxo é para este PC, não para implantação pública ou acesso remoto.

Cada tentativa tem PKCE S256, estado aleatório, validade de 10 minutos e retorno de uso único. Tokens de identidade de ChatGPT e Google têm assinatura, emissor, audiência, expiração e nonce verificados com PyJWT e as chaves públicas do provedor. A página de retorno remove o código da URL por redirecionamento e os logs de callback omitem a query. Tokens ficam somente em `dados/ia-config.json` (0600), fora dos JSONs de progresso, da imagem e do Git. São protegidos por permissões do sistema, não criptografados. Não compartilhe esse arquivo.

Google e ChatGPT podem renovar o acesso automaticamente se o provedor fornecer refresh token. Sessão revogada, falta de permissões ou limite atingido pedem nova autorização ou seleção explícita de outra conexão. **Entrar novamente** reconecta a conta existente; para outra conta, adicione uma conexão nova. **Excluir** remove as credenciais locais; para revogar também no provedor, use a área de aplicativos/conexões/chaves da sua conta. Cancelar uma tentativa pendente impede que seu retorno seja salvo. Reiniciar o servidor descarta logins pendentes; inicie novamente.

Não usamos clientes OAuth de terceiros, senhas de Google/ChatGPT, sessões do navegador ou credenciais do Codex. O login direto está implementado para os três fluxos acima; Claude, DeepSeek, NVIDIA e demais serviços continuam por chave ou API compatível.

Fora do Docker, instale as dependências antes de usar OAuth:

```bash
python3 -m pip install -r requirements.txt
```

Fontes: [ChatGPT: registro e login](https://developers.openai.com/siwc/token-sharing-open-source/sign-in), [modelos e inferência](https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference), [Google Gemini OAuth](https://ai.google.dev/gemini-api/docs/oauth), [OpenRouter PKCE](https://openrouter.ai/docs/guides/overview/auth/oauth).

## Sugestões de modelos

A seção **Quais modelos usar?** fica dentro de Conexões de IA, inclusive no chat. Tem filtros por local, API gratuita e API paga, uso sugerido, limitações, identificador do modelo e links oficiais. “Configurar provedor” prepara o cadastro; “Usar nesta conexão” só funciona se o ID estiver no catálogo da conexão selecionada. Não baixa modelos nem muda para uma API paga automaticamente.

Sugestão inicial: Nemotron 3.5 Lightning pela NVIDIA para experimentar sem custo de API, DeepSeek Flash para uso pago diário, GPT Sol ou Claude Sonnet para revisão seletiva e Qwen 3.5 9B para testar localmente se houver memória suficiente. Isso é uma seleção editorial, não um benchmark nem promessa de qualidade de banca. Gratuidade de endpoints, cotas e preços foram consultados em 08/12/2026 e precisam ser reconfirmados no fornecedor. Veja também `docs/MODELOS_RECOMENDADOS.md`.

## Conexão simples e 9Router

A tela principal agora mostra cartões por serviço. Chaves de API, importação da configuração Google, preferências e detalhes ficam recolhidos; não é necessário entender Client ID ou secret para escolher uma conexão.

Para o **9Router**:

1. Deixe o 9Router rodando e conecte seus provedores no painel dele.
2. Copie a chave gerada no painel do 9Router (não é a chave individual da OpenAI ou do Google).
3. Salve seu combo em **Combos** e confira se a chave tem acesso a ele.
4. No oConcurso, clique em **Conectar 9Router**, informe URL e chave e clique em **Carregar combos**.
5. Selecione o nome em **Combos do 9Router** e confirme em **Usar esta conexão**. Se preferir um modelo individual, há um grupo separado.

Endereço padrão da API:

| Onde o backend oConcurso roda | URL do 9Router no mesmo PC |
| --- | --- |
| Docker (lançador padrão) | `http://host.docker.internal:20128/v1` |
| Python diretamente no host | `http://127.0.0.1:20128/v1` |

A porta pode ser outra na sua instalação; use a que o 9Router informa. O serviço precisa estar acessível ao backend. Se não responder pelo Docker, confira onde o 9Router está escutando; `localhost` dentro do contêiner aponta para o próprio contêiner. O app não altera a configuração de rede do 9Router.

O catálogo vem de `GET /v1/models`, autenticado com sua chave. Entradas `owned_by: combo` aparecem como combos. O nome é enviado exatamente como retornado no campo `model` de `POST /v1/chat/completions`, sem acrescentar prefixos. O oConcurso não altera sua ordem de modelos, orçamento ou estratégia de fallback; isso é configurado no 9Router. Atualizar o catálogo não troca silenciosamente um combo que foi removido: o app pede outra seleção antes de enviar novos pedidos.

Se o combo não aparecer, confira se ele foi salvo, se a chave permite acessá-lo e se é um combo de chat/texto. Atualize a lista da conexão. Não invente um ID de combo nem substitua pelo nome de um modelo do guia: a escolha precisa corresponder ao catálogo do seu roteador.

[Documentação de combos do 9Router](https://github.com/decolua/9router/blob/master/gitbook/content/en/features/combos.md).

## Google com menos passos

**Entrar com Google** usa a configuração salva ou abre um passo de preparação. Importe o JSON de um cliente OAuth Desktop do aplicativo e clique em **Salvar e entrar com Google**. Client ID, secret e projeto são preenchidos pelo arquivo e ficam nas opções avançadas. Preparar o cliente no Google Cloud continua sendo um requisito do Google; o app não cria esse cadastro automaticamente nem usa a identidade OAuth de outro aplicativo.

Para evitar a configuração OAuth, **Usar chave do AI Studio** mostra só os três passos: abrir AI Studio com Google, criar uma chave e colar no app. Também é possível conectar o Google no 9Router e usar seu combo pelo oConcurso. Esses são modos diferentes de autenticação; o app não apresenta chave de API como se fosse login OAuth.

## Bloqueio de organização no ChatGPT

O código `3p_delegated_access_policy_denied`, acompanhado de “Sua organização restringe o acesso”, indica uma restrição de autorização na conta/organização do ChatGPT. O aplicativo não consegue remover essa política. No navegador, consulte a orientação exibida e peça ao administrador para revisar:

**Console de administração global → Acesso externo → Todos os softwares de código aberto (OSS) → Usar o plano do ChatGPT**.

Restrições do plano, do espaço de trabalho e do aplicativo também podem se aplicar. Em conta pessoal sem essas opções, consulte o suporte do ChatGPT com o código do erro. Não é prova de que a senha ou o PKCE estejam errados.

Na espera do oConcurso, clique em **Deu erro no navegador → Sim, mostrou esse bloqueio**. O app cancela a tentativa e oferece orientações e outra conexão. Se o provedor retornar o código ao callback, essa orientação aparece automaticamente. Quando o erro fica somente na página externa, o oConcurso não consegue ler essa página e não afirma detectar a restrição sozinho. Não há repetição automática de login diante de bloqueio de política.

## Chat e busca

As respostas da IA são renderizadas em Markdown sanitizado, com bibliotecas locais e sem depender de CDN. Código, tabelas, listas e títulos são preservados; imagens remotas, HTML ativo e protocolos de links perigosos não são exibidos.

**Limpar conversa** limpa a conversa atual no navegador, inclusive fontes e rascunhos. Não apaga questões ou explicações já salvas, nem o histórico de pedidos armazenado pelo backend. A confirmação do botão informa esse alcance. A configuração do provedor e o contexto da questão permanecem disponíveis para continuar perguntando.

O botão **Buscar** está no banco e no seletor de referências da aba IA. Sem filtros, o banco apresenta uma ordem aleatória estável e Buscar sorteia novamente. Com filtros, mantém os resultados correspondentes. Na aba IA, uma busca vazia apresenta até 20 referências aleatórias; um termo apresenta até 100 correspondências. Uma referência já escolhida permanece selecionada, mesmo fora dessa amostra. Não selecionar uma questão não escolhe contexto nem chama a API automaticamente.

Para os testes de Markdown com DOM simulado: `npm ci --prefix testes --ignore-scripts` e `npm test --prefix testes`. As dependências de desenvolvimento não entram na imagem do app.

## Qualidade e prática de novas questões

O botão de revisão abre um modal com enunciado, alternativas, gabarito, justificativas e critérios, sem exigir editar JSON. O backend avalia automaticamente rascunhos gerados em segundo plano, em uma chamada separada por questão e sem histórico da geração. Isso pode ter custo de API. O provedor/modelo é fixado no início; a conexão precisa continuar ativa para chamadas seguintes.

O relatório compara exemplos oficiais dos seeds e consulta trechos locais apenas se essa preferência estiver habilitada. É uma avaliação auxiliar, não uma aprovação da banca. A revisão humana e eventuais ressalvas explícitas ficam registradas no banco particular. Consulte [critérios, pesos, limitações e custos](CRITERIOS_DE_QUALIDADE.md).

Depois de salvar, **Responder às questões salvas** abre o lote exato. A última resposta bloqueia uma nova marcação no banco até clicar em **Limpar questão**; isso não apaga tentativas passadas e não altera o funcionamento do cartão de respostas dos simulados. **Atividades IA** acompanha geração/revisão enquanto você navega. As páginas de visão geral, banco, erros e relatórios oferecem treino direcionado quando há erros/chutes recentes.

Os trabalhos de revisão e relatórios ficam na tabela `quality_jobs` do SQLite particular. Nada é incluído em seeds, Git ou imagem. Reiniciar o backend interrompe a execução em andamento; a interface sinaliza essa condição na próxima consulta, sem repetir chamadas automaticamente.

## Espaço integrado por conteúdo e vídeos

Abra **Conteúdos → Abrir conteúdo** para estudar sem trocar de aba: materiais, questões, sessões, notas e revisões ficam reunidos. **Biblioteca → Vincular e estudar** cria uma associação manual quando a sugestão por termos não basta. Métricas de prática usam a última resposta por questão distinta; estudo mede minutos registrados; pontualidade usa somente revisões com datas válidas.

**Localizar trechos exatos** é uma busca no PC. **IA: indicar o que ler** precisa de conexão e permissão para enviar trechos locais, oferecida explicitamente na tela. As páginas de PDF vêm dos marcadores do extrato, quando existentes, não da invenção do modelo.

A busca direta no YouTube não exige chave. Para listar vídeos dentro do app, habilite **YouTube Data API v3** em seu projeto Google e salve sua chave na opção recolhida em Referências e vídeos do conteúdo. Ela é enviada à API oficial do YouTube no cabeçalho, guardada somente no arquivo privado de configuração e pode ser removida na tela. Não é a conexão OAuth de Gemini nem usa automaticamente sua chave de IA. A IA seleciona somente entre IDs recebidos do YouTube; sem a chave de busca, prepara apenas a consulta. Consulte [o guia completo](ESTUDO_INTEGRADO.md).

### Aparência global dos selects

Todos os campos de seleção, incluindo os criados em modais, usam `sistema/selects.js` e `sistema/selects.css`. A configuração central fica em `sistema/ui-config.js`: paletas clara/escura, largura e altura do menu e quantidade de opções que habilita a busca. Os textos longos quebram linha no menu; seleções múltiplas dispensam Ctrl/Cmd. O campo HTML original permanece responsável pelo valor e pela validação do formulário. Após alterações programáticas de valor sem evento `change`, use `OCSelect.refresh(campo)`.

## Inserir conteúdos pela interface

Acesse Estudar → Inserir conteúdos para cadastrar assuntos, enviar PDF/texto, baixar fontes HTTPS, buscar referências e revisar extrações de questões. Os arquivos ficam em dados/acervo, sem escrever nos seeds. Veja [fluxo, limites, busca e backup](IMPORTAR_CONTEUDOS.md).

## Concursos e estratégia

A nova aba usa o provedor/modelo já selecionado no Assistente IA. Busca e mapeamento exigem internet; análise local de incidência não exige IA. Não é necessário instalar a skill no computador: o protocolo acompanha a imagem. Veja [uso, limites, custos e backup privado](CONCURSOS_E_ENGENHARIA_REVERSA.md).

## Atualização 0.2.0

Preserve dados/ e atualize com docker compose up -d --build. Abra Concursos e conteúdos para o programa universal, Conversas com IA para o histórico persistente e Configurações para backup. A primeira abertura do catálogo salva snapshot antes de criar tabelas. [Manual da nova versão](VERSAO_0_2.md).

## Atualização 0.3.0 — trilha

Preserve dados/ e execute `docker compose up -d --build`. A primeira abertura de Meu estudo de hoje cria snapshot privado antes das tabelas da trilha. Não precisa preencher chaves para usar agenda, contador, classificação manual ou busca pública de vídeos. A IA é opcional e usa o provedor já configurado. [Uso e backup completo](TRILHA_DE_ESTUDOS.md).
