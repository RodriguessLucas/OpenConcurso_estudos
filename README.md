# OpenConcursos

Aplicação local para organizar estudos, praticar questões oficiais de tecnologia e acompanhar revisões e desempenho, com assistência opcional de IA.

**A versão 0.5.1 aceita concursos e programas de estudo próprios. O acervo inicial tem foco em TI para o Banco do Nordeste (BNB).** O acervo inclui provas anteriores do BNB e de outros órgãos como referências de treino. O projeto é independente, sem vínculo com o Banco do Nordeste ou com bancas organizadoras. Os conteúdos iniciais não substituem a conferência do edital aplicável.

O nome público é **OpenConcursos**. Nesta versão, a interface, o executável `oConcurso` e o serviço Docker `oconcurso` ainda mantêm o nome original.

![Visão geral da versão inicial no tema escuro](docs/imagens/visao-geral-escuro.jpg)

A captura acima mostra a versão inicial. A [trilha 0.3.0, com captura de demonstração](docs/TRILHA_DE_ESTUDOS.md), está documentada no manual.

## Filtros múltiplos e simulados mistos

Combine várias bancas, disciplinas, provas e origens no banco e nos simulados. O atalho BNB reúne oficiais e próprias, com recorte por perfil incluindo as matérias gerais. O chat também entende essa combinação e abre os IDs exatos. [Como selecionar e exemplos para a IA](docs/FILTROS_MULTIPLOS.md).

## Qualidade do acervo BNB TI

Acompanhe vínculos ao programa, alertas estruturais das questões próprias e revisões de conteúdo com evidências por critério. Escolha o perfil, filtre pendências e registre fonte/página/teste. Mudanças no item, arquivo ou programa tornam revisões desatualizadas. [Como medir e interpretar](docs/QUALIDADE_BNB_TI.md).

## Ajuste 0.5.1 — pacotes pessoais de treino

Pacotes particulares podem oferecer atalhos por assunto para praticar e configurar simulados. A interface distingue revisão editorial, revisão registrada e revisão pendente; materiais próprios são identificados como material de estudo. Livros e questões pessoais não integram os seeds públicos. [Uso e limites do treino Cesgranrio](docs/PREPARACAO_CESGRANRIO.md).

## Nova versão 0.5.0 — localizar, ler e estudar

Busque dentro dos materiais com **Localizar conteúdo / Ctrl K**, abra a página exata do PDF e leia dentro do app. A trilha tem acesso direto ao conteúdo, e a Biblioteca mostra a análise de cobertura BNB. Crie guias Markdown próprios com IA e fontes locais/web, com prévia e revisão antes de salvar. [Como usar e limites](docs/LOCALIZAR_E_ESTUDAR.md).

## Nova versão 0.4.0 — PDFs em Markdown

PDFs importados são convertidos localmente em segundo plano, com status na Biblioteca, leitura formatada, download e uso textual pela IA com referência por página. Originais são preservados; não há OCR nem transcrição automática de imagens. [Uso, limites e armazenamento](docs/PDF_E_MARKDOWN.md).

## Ajuste 0.3.1 — chat com ações

Peça simulados por órgão/cargo/área, consulte seu desempenho ou solicite questões inéditas pelo chat. Botões levam à configuração de simulado, relatório filtrado e revisão dos rascunhos, com dados do aplicativo já carregados. [Exemplos e critérios](docs/CHAT_E_ACOES.md).

## Nova versão 0.3.0

**Meu estudo de hoje** conecta a trilha ao programa do concurso: atividades com contador, revisões de memória, diagnóstico de erros conferido pelo estudante e cronograma por disponibilidade com prévia. Referências em vídeo podem ser buscadas e vinculadas aos tópicos. [Como usar, dados e limites](docs/TRILHA_DE_ESTUDOS.md).

## Nova versão 0.2.0

Cadastro universal de concursos e programas hierárquicos, referências por conteúdo, grade revisável, conversas persistentes com abas e backup em Configurações. A grade comercial do BNB permanece particular; os seeds públicos continuam somente com o acervo permitido. Veja [uso, arquitetura de transição e limites](docs/VERSAO_0_2.md).

## O que já funciona

- Banco com **555 questões oficiais**, filtros, busca, ordem aleatória, favoritas, anotações e acesso aos documentos de origem. Anuladas ficam fora do treino por padrão.
- **47 tópicos iniciais** e catálogo de **106 materiais**, com PDFs e referências locais.
- **Concursos e estratégia:** perfis, busca e mapeamento de editais com evidências, incidência da amostra local, ciclos de estudo e cartões revisados para Anki. [Fluxo e limites](docs/CONCURSOS_E_ENGENHARIA_REVERSA.md).
- **50 referências externas** catalogadas do edital-bb, separadas das questões oficiais e dos materiais locais.
- **Inserir conteúdos:** cadastro de assuntos, importação de PDF/texto/URL, busca web e extração assistida de questões com revisão obrigatória.
- Espaço de estudo por conteúdo: materiais relacionados, questões, sessões, notas e agendamento de revisões na mesma página.
- Simulados com cronômetro, cartão de respostas, persistência e correção conforme a regra escolhida.
- Revisões, caderno de erros e relatórios de estudo e desempenho.
- Chat de IA com Markdown, múltiplos provedores, referências locais, explicações e geração de questões próprias, identificadas separadamente das oficiais.
- Revisão de qualidade das questões geradas, com rubrica e confirmação humana antes de salvar.
- Temas claro/escuro, selects globais pesquisáveis e lançador Linux com ícone, zoom e encerramento do Docker ao fechar.

IA é opcional: banco de questões, PDFs, estudos, revisões e simulados funcionam sem conectar um provedor. Serviços externos podem exigir internet, credenciais, cota ou pagamento.

## Pré-requisitos

| Uso | Necessário |
| --- | --- |
| Docker, recomendado | Git, Docker Engine com Compose v2 ou Docker Desktop, navegador atualizado e permissão para executar Docker |
| Sem Docker | Python 3.10+, `pip`, ambiente virtual e dependências de `requirements.txt` |
| Janela com ícone, opcional | Linux, Python GI, GTK 3, WebKitGTK 4.1 e Docker/Compose |
| Testes de interface | Node.js 20+ e npm; dispensáveis para usar o app |
| Importar PDFs sem Docker ou recoletar/extrair | Internet, `curl` e Poppler (`pdftotext`, `pdftoppm`, `pdfinfo`) |
| IA remota / vídeos | Conta e acesso ao provedor; YouTube Data API v3 é opcional para resultados dentro do app |

Internet é necessária para clonar o repositório e construir a imagem na primeira execução. A aplicação não instala modelos locais. Requisitos de RAM/GPU de Ollama dependem do modelo escolhido; não há benchmark de hardware mínimo publicado para o projeto.

## Início rápido com Docker

```bash
git clone https://github.com/RodriguessLucas/OpenConcurso_estudos.git
cd OpenConcurso_estudos
docker compose up -d --build
```

Abra **http://127.0.0.1:8765**.

```bash
docker compose ps                  # verificar saúde
docker compose logs --tail=50      # diagnóstico
docker compose down               # encerrar, preservando dados
```

O Compose executa **um serviço**, com frontend estático, backend Python e SQLite persistente. Não há servidor separado de banco. A porta é publicada somente em `127.0.0.1`; esta versão é pessoal e local, sem contas de usuários para hospedagem pública.

`dados/` precisa ser gravável pelo UID/GID **1000**, usado no contêiner. Em Linux com outro UID, ajuste `user` no `compose.yaml` e as permissões da pasta. Não use permissões globais de escrita. A porta 8765 precisa estar livre. Docker Desktop deve estar iniciado no Windows/macOS; o lançador de janela desta versão é específico de Linux.

Para atualizar, encerre o lançador, execute `git pull` e `docker compose up -d --build`. Preserve `dados/`; os seeds são reaplicados na inicialização sem substituir os registros pessoais.

## Executar sem Docker

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 sistema/servidor.py --host 127.0.0.1 --port 8765
```

No PowerShell, ative com `.venv\Scripts\Activate.ps1`. Alternativamente, no Linux, use `./iniciar.sh` com o ambiente ativo. Não execute duas instâncias sobre o mesmo banco simultaneamente.

## Janela e ícone no Linux

Em Debian/Ubuntu, instale os pacotes do sistema:

```bash
sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1
python3 scripts/instalar_atalho.py
./oConcurso
```

O script cria `oConcurso.desktop` na pasta clonada, com caminhos deste computador. Abra-o ou copie-o para seu menu de aplicativos conforme seu ambiente gráfico. Ao mover o projeto, gere novamente o atalho. A janela inicia `docker compose up -d --build`; fechar a janela ou clicar em **Sair** executa `compose down`, preservando os dados. O ícone está em `launcher/icone.svg`.

## Seeds oficiais e dados privados

O clone inclui os seeds em [seeds/](seeds/README.md). O primeiro início cria `dados/estudos.sqlite3` e injeta **somente as questões oficiais e os tópicos iniciais**, com progresso vazio. A imagem Docker não inclui um banco de usuário pronto.

| Compartilhado | Mantido apenas no seu computador |
| --- | --- |
| Código, testes, documentação e prints com base limpa | SQLite em uso e backups |
| `seeds/questoes.json`: oficiais, com origem | Questões próprias/IA e tentativas |
| `seeds/conteudos.json`: tópicos iniciais | Notas, sessões, revisões e simulados |
| `seeds/biblioteca.json`: catálogo de referências | Histórico de IA, chaves, tokens e conexões |
| `seeds/referencias_externas.json`: links atribuídos do edital-bb | Perfis de concursos, mapas e cartões revisados |
| Documentos e textos de referência catalogados | Preferências privadas em `dados/` |

```bash
python3 scripts/validar_seeds.py
# Opcional: aplicar sem abrir a interface
python3 scripts/aplicar_seeds.py
```

**Não exporte o banco pessoal para gerar seeds.** Todo `dados/` é ignorado pelo Git e pelo build Docker; somente `dados/.gitkeep` é versionado. Antes de copiar o SQLite manualmente, pare o app. O backup JSON da interface guarda progresso, sem incluir PDFs ou credenciais de IA. Não apague `dados/` ao atualizar.

Os documentos de terceiros conservam suas autorias e condições de uso; veja [fontes e atribuições](docs/FONTES_E_ATRIBUICOES.md). A extração de questões e a classificação temática ainda podem conter falhas: confira os PDFs e gabaritos originais, especialmente figuras, códigos e tabelas.

## Arquitetura e configuração

```mermaid
flowchart LR
    U[Navegador ou janela Linux] --> S[HTTP Python · 8765]
    S --> F[HTML · CSS · JavaScript]
    S --> D[(SQLite privado em dados/)]
    J[Seeds oficiais JSON] --> S
    M[PDFs e textos locais] --> S
    S -->|opcional| A[Provedor de IA escolhido]
    S -->|opcional| Y[YouTube Data API]
```

Frontend sem framework ou etapa de build; backend baseado na biblioteca padrão do Python; SQLite com revisão de estado e backups locais. Adaptadores de IA suportam serviços remotos e APIs compatíveis, incluindo 9Router e Ollama. Chaves ficam no backend em arquivo privado, não em JavaScript. Login depende das condições e permissões de cada provedor e não reutiliza a sessão do Codex.

Os selects compartilham `sistema/ui-config.js`, `sistema/selects.js` e `sistema/selects.css`; a configuração de cores, dimensões e busca é global.

- [Inserir conteúdos, buscar fontes e extrair questões](docs/IMPORTAR_CONTEUDOS.md)
- [Descrição técnica, rotas, persistência e limites](docs/ARQUITETURA.md)
- [Configuração, Docker, provedores, 9Router e OAuth](docs/CONFIGURACAO_E_EXECUCAO.md)
- [Manual de uso completo](docs/MANUAL_DE_USO.md)
- [Conteúdos, biblioteca, métricas e revisões integrados](docs/ESTUDO_INTEGRADO.md)
- [Critérios de qualidade do banco próprio](docs/CRITERIOS_DE_QUALIDADE.md)
- [Guia de modelos](docs/MODELOS_RECOMENDADOS.md)
- [Catálogo de materiais](CATALOGO.md)

## Telas do aplicativo

Capturas reais de uma instância separada criada com os seeds oficiais, sem progresso pessoal, conexões ou credenciais. Os nomes dos produtos exibidos ainda pertencem à interface oConcurso.

| Conteúdos | Estudo integrado |
| --- | --- |
| ![Mapa de conteúdos](docs/imagens/conteudos.jpg) | ![Página de estudo](docs/imagens/estudo-integrado.jpg) |

| Questões oficiais do BNB | Tema claro |
| --- | --- |
| ![Questões e filtros](docs/imagens/questoes-bnb.jpg) | ![Visão geral clara](docs/imagens/visao-geral-claro.jpg) |

| Inserir conteúdos | Alternativa com diagrama |
| --- | --- |
| ![Cadastro e importação](docs/imagens/inserir-conteudos.jpg) | ![Diagrama oficial selecionável](docs/imagens/alternativa-diagrama.jpg) |

## Verificação

```bash
python3 -m pip install -r requirements.txt
python3 scripts/validar_seeds.py
python3 -m unittest discover -s testes -p 'test_*.py'
npm ci --prefix testes --ignore-scripts
npm test --prefix testes
```

Os testes usam bases temporárias e respostas simuladas dos provedores; não precisam das suas chaves e não consomem APIs pagas. Node é necessário apenas para a suíte JavaScript. Os testes não demonstram eficácia pedagógica nem equivalência das questões próprias às de uma banca.

## Acervo BNB TI 2022 e questões visuais

O banco reúne os três cadernos objetivos de TI do BNB 2022: **50 questões gerais compartilhadas** (30 de Português e 20 de Raciocínio Lógico e Quantitativo), **70 de Desenvolvimento de Sistemas** e **70 de Infraestrutura e Segurança da Informação**. São 190 questões únicas, com gabaritos definitivos, incluindo anuladas para consulta. Em cada perfil, o treino completo usa as 50 gerais e as 70 específicas. Isso não significa que cada subassunto do edital tenha uma questão própria.

Alternativas gráficas da CNU 2024/39 e BB 2023/67 usam recortes conferidos do PDF oficial. Itens sinalizados como dependentes de figura, código ou contexto mostram as páginas originais abertas, inclusive nos simulados; Português e lógica incluem seus textos/situações de referência. A integração textual de IA é avisada quando não recebe as figuras. Veja [conferência do acervo](docs/ACERVO_E_ELEMENTOS_VISUAIS.md).

## Próximos passos

A primeira entrega de **cadastro e importação de conteúdos pelo aplicativo** já está disponível em Inserir conteúdos, incluindo busca de fontes e extração assistida com conferência antes de salvar. O acervo pessoal não depende de editar seeds. Veja [o fluxo e seus limites](docs/IMPORTAR_CONTEUDOS.md). Edição/exclusão completa de documentos, OCR e melhor extração visual seguem como próximos passos; os seeds continuam disponíveis para iniciar uma instalação nova.

Perfis por concurso e mapeamento assistido já estão disponíveis em **Concursos e estratégia**. Também estão previstos aprimoramentos para outros concursos, melhor preservação de figuras/código na extração, revisão editorial do acervo, avaliação com estudantes e empacotamento mais simples. São planos, sem prazo anunciado; veja o [roadmap](docs/ROADMAP.md).
