# Configurar e executar

## Requisitos

Docker Engine com Compose v2, ou Python 3.10+ para executar sem Docker. O lançador de janela no Linux requer Python GI, GTK 3 e WebKitGTK 4.1. Em Debian/Ubuntu: `python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1`. O frontend não requer Node nem build; Node é usado apenas nos testes JavaScript.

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

Abra http://127.0.0.1:8765. Para usar a janela com ícone, execute `./oConcurso`: ela inicia o Compose e o encerra ao fechar ou clicar em Sair. O arquivo `oConcurso.desktop` contém caminhos deste PC; ajuste Exec, Path e Icon caso mova a pasta.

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

As chaves ficam em `dados/ia-config.json`, com permissão 0600, e não são retornadas ao frontend, exportadas em backups do progresso ou versionadas no Git. O arquivo usa proteção por permissão do sistema, não criptografia. Login Google/OTP não está integrado: obtenha a chave na conta oficial do provedor. A conexão anterior é reconhecida como “Minha conexão”.

## Dados incluídos e restauração

O repositório contém os JSONs canônicos em `dados/`, os PDFs e arquivos em `materiais/`, suas cópias e textos em `conteudos/`, e uma cópia consistente do SQLite atual em `dados/base-inicial.sqlite3`. Veja `dados/BASE_ATUAL.md` para o inventário e SHA-256.

Para usar essa cópia em uma nova instalação, antes de abrir o app:

```bash
python3 scripts/restaurar_base.py
```

O script recusa substituir um banco existente. Para substituir deliberadamente, encerre primeiro o aplicativo/Compose e execute `python3 scripts/restaurar_base.py --substituir`; ele cria uma cópia datada do banco anterior antes de restaurar. Não copie o SQLite manualmente enquanto o app estiver gravando. Sem restauração, o primeiro acesso cria uma base nova a partir dos JSONs.

`dados/estudos.sqlite3` é a base de trabalho, ignorada pelo Git. O snapshot versionado não se atualiza a cada resposta. Backups do progresso também podem ser feitos pela interface. Materiais são cópias de referências externas e conservam suas origens no catálogo; banco próprio e questões oficiais permanecem identificados separadamente.

## Verificação

```bash
python3 -m unittest discover -s testes -p 'test_*.py'
node testes/features.test.cjs
node testes/chat.test.cjs
```

Os testes Python abrem servidores HTTP locais temporários. Os testes de IA usam respostas simuladas e não consomem uma API paga.
