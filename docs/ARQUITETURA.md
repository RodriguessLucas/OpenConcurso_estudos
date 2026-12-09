# Arquitetura técnica — OpenConcursos, versão inicial

## Escopo e execução

Aplicação de uso pessoal, local e de um usuário, inicialmente organizada para estudos de TI voltados ao Banco do Nordeste. Não é um serviço multiusuário nem uma infraestrutura pronta para exposição na internet. O acesso HTTP local não exige conta de usuário. A publicação do código no GitHub não publica a aplicação em um servidor.

O serviço `oconcurso` do Compose reúne os três componentes: frontend estático HTML/CSS/JavaScript, backend HTTP Python e SQLite. O banco é um arquivo persistente, não um serviço de rede. A imagem usa Python 3.12; a execução direta requer Python 3.10+. `requirements.txt` fixa as dependências criptográficas utilizadas pelos fluxos de autenticação opcionais. Não há build de frontend, CDN obrigatória ou Node no runtime.

## Organização

| Caminho | Responsabilidade |
| --- | --- |
| `sistema/servidor.py` | HTTP, arquivos estáticos, validação, revisão do estado e persistência |
| `sistema/acervo.py`, `web_sources.py`, `ingest.js` | Acervo privado, importação, busca de fontes e revisão de extração pela interface |
| `sistema/seeding.py` | Leitura e validação do conteúdo público inicial |
| `sistema/exams.py` | Simulados, prazo no servidor e correção |
| `sistema/ai_routes.py`, `ai_service.py`, `connections.py`, `oauth_login.py` | Ações de IA, adaptadores, catálogo e autenticação |
| `sistema/knowledge.py`, `study_resources.py` | Busca lexical local, referências e vídeos |
| `sistema/quality.py` | Rubrica e avaliação em conversa independente |
| `sistema/app.js`, `bank.js`, `features.js`, `study.js` | Navegação, banco, relatórios e espaço de estudo |
| `sistema/chat.js`, `review.js`, `notifications.js` | Chat, revisão de rascunhos e atividades de IA |
| `sistema/theme.js`, `ui-config.js`, `selects.js`, `selects.css` | Tema e seleção padronizada globalmente |
| `seeds/` | Questões oficiais, tópicos iniciais e catálogo |
| `materiais/`, `conteudos/` | Documentos e cópias/textos extraídos de referência |
| `dados/` | Persistência privada, configurações e backups; fora do Git/build |
| `launcher/` | Janela Linux, zoom e ciclo de vida Docker |
| `scripts/`, `testes/` | Coleta/manutenção e verificação automatizada |

## Persistência

O SQLite guarda o estado principal em `estado`, com JSON e número de revisão. O estado inclui conteúdos, sessões, questões, tentativas, revisões e simulados. Gravações validam o formato e a revisão para detectar conflitos, usando transações; versões anteriores geram backups particulares. Histórico de chamadas e tarefas de revisão de qualidade usam persistência própria no mesmo arquivo, conforme os módulos de IA.

O primeiro início lê `seeds/` e cria a base vazia de progresso. Reinícios incorporam novos IDs e campos oficiais e preservam registros pessoais. Os JSONs de seed não são atualizados pelo uso do app. As questões de IA ou cadastradas manualmente pertencem à base particular.

A configuração de provedores, chaves e tokens fica em `dados/ia-config.json`, protegida por permissões de arquivo, sem criptografia em repouso. O frontend recebe configuração pública sem os segredos. Os backups de progresso não são backups das credenciais. Copiar a pasta particular inteira pode copiar credenciais: mantenha essas cópias privadas.

## Interface HTTP

| Rota | Uso |
| --- | --- |
| `GET /api/health` | Saúde do serviço |
| `GET /api/state` | Estado atual e revisão |
| `POST /api/state` | Gravação validada do estado |
| `GET /api/library` | Catálogo público e materiais particulares do computador |
| `POST /api/acervo` | Upload, pesquisa, páginas, extração, rascunhos e salvamento revisado |
| `/acervo/<id>/original.*`, `/acervo/<id>/pagina-*.jpg` | Originais e páginas particulares permitidos, sem acesso genérico a dados/ |
| `GET /api/backup` | Exportação do progresso |
| `POST /api/exams` | Criação, respostas e finalização de simulados |
| `GET /api/ai/config` | Configuração pública, sem chaves |
| `GET /api/ai/history` | Histórico privado de pedidos |
| `POST /api/ai` | Ações de conexão, chat, recursos e qualidade |
| `/auth/*` | Retornos de autorização de provedores |
| `/materiais/*` | Documentos locais permitidos |

Não há compromisso de estabilidade de API nesta versão inicial. Consulte os módulos e testes para os formatos de cada ação.

## IA e referências

Cada pedido usa a conexão selecionada. Adaptadores atendem Chat Completions compatível, Anthropic, Gemini e fluxos autorizados implementados no projeto. Catálogo disponível não garante cota ou capacidade de inferência; login não garante elegibilidade ou acesso gratuito. As integrações não foram certificadas pelos provedores.

A consulta de conhecimento local é lexical, com recortes e identificação da fonte, sem embeddings ou banco vetorial. PDFs precisam de texto previamente extraído. A configuração controla o envio de referências e do resumo de dificuldades; chamadas externas podem ter custo. A IA não lê automaticamente todos os documentos integrais.

Questões novas são rascunhos do banco próprio, com explicações, dificuldade declarada e revisão humana. A análise independente usa chamadas adicionais; não é uma comprovação de correção ou equivalência às bancas. Vídeos listados internamente precisam da API do YouTube; sem ela, o app oferece uma consulta de busca. Não há alegação de que o assistente assistiu aos vídeos.

## Contêiner e limites operacionais

O Docker monta `dados/` para escrita e seeds/materiais/textos para leitura. O processo usa UID/GID 1000, raiz somente leitura, `/tmp` temporário, capacidades removidas e porta no loopback. O `.dockerignore` impede enviar `dados/` ao build.

O frontend é servido pelo mesmo backend. O SQLite não é distribuído na imagem. APIs externas e Ollama são acessados pelo backend, e o endereço do host dentro do Docker pode ser `host.docker.internal`. Não exponha o serviço na internet apenas mudando o endereço: autenticação de usuários, autorização, TLS e uma revisão de segurança para esse cenário ainda não fazem parte do produto.

Backups locais não têm política de retenção automática. A base não foi testada para alta concorrência ou grande escala. Extração/classificação do acervo exige revisão editorial; tempo de estudo e acerto não estimam aprovação. A correção dos simulados segue a opção escolhida, sem reproduzir todas as condições de cada edital.

## Acervo inserido pela interface

Os arquivos do usuário são armazenados em dados/acervo, fora do Git e do build. O catálogo une referências do seed e uploads particulares; a busca lexical e o assistente podem consultar seus textos. PDFs são processados com Poppler, incluído na imagem; Pillow é usado somente na manutenção dos recortes públicos. A busca web usa resultados do feed público Bing; opcionalmente a IA prepara a consulta, mas não inventa a lista de URLs. Documentos remotos são baixados por HTTPS com resolução pública e IP fixado, limites e validação de redirecionamentos.

A extração assistida usa texto de páginas selecionadas e não constitui OCR ou análise dos pixels. Os rascunhos são persistidos particularmente e validados antes de salvar. Questões importadas mantêm origem, página e conferência humana e ficam separadas de sementes oficiais e de questões geradas. Novos conteúdos e questões entram pelos endpoints da interface; não existe necessidade de SQL manual.

## Perfis e mapeamento de concursos

`concursos.js` apresenta a aba Concursos e estratégia; `concursos.py` atende `/api/concursos`. Perfis, tarefas e cartões usam JSON privado em `dados/concursos/`. A fila de até dois trabalhadores fixa modelo/configuração no início, limita chamadas e marca tarefas interrompidas após reinício. Segredos não são serializados nos resultados.

A skill em `sistema/skills/engenharia-reversa/` orienta o mapeamento. O servidor valida citações literais por documento/página e atribuições por identificador antes de exibir propostas. Aplicar assuntos exige revisão explícita e transação no estado SQLite. Estatísticas usam contagem local; pesos dependem de confirmação humana. O catálogo externo é um seed separado, sem dados pessoais. Veja [fluxo detalhado](CONCURSOS_E_ENGENHARIA_REVERSA.md).

## Versão 0.2.0

O catálogo universal e as conversas usam tabelas relacionais no SQLite existente. Novas rotas: POST /api/catalog, GET /api/backup/full e POST /api/backup/restore. O estado de estudo legado mantém sua fonte de escrita; não há sincronização permanente com tabelas experimentais. Consulte [decisão e comportamento da transição](VERSAO_0_2.md).
