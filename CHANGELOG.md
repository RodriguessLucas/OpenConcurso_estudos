# Filtros múltiplos e matérias gerais

- Seletores múltiplos no banco e simulados, com OU/E explícitos, aplicação por Buscar e formulário de simulado preservado.
- Conjunto BNB oficiais + próprias e filtro por perfil com conhecimentos gerais compartilhados.
- Chat aceita múltiplas origens/bancas/disciplinas e listas validadas; informa mistura/faltas e conserva IDs exatos, sem iniciar o relógio.
- Português e Matemática/Raciocínio Lógico entram nos filtros e nos critérios de avaliação das próprias. Conteúdo e histórico existentes preservados.

# Qualidade do acervo BNB TI

- Painel por perfil com tópicos, materiais e questões próprias relacionados, alertas estruturais e medidas de evidência sem nota global artificial.
- Revisão humana por critério com fonte/página/teste; histórico privado, validade por hash e controle de versões concorrentes.
- Atalhos para leitor, referências e questões exatas; exportação de diagnóstico e inclusão no backup completo SQLite.
- Nenhuma alteração dos seeds, questões, gabaritos ou histórico de estudo; nenhuma chamada de IA automática.

# Ajuste — comentários compactos

- Justificativas em texto deixam de aparecer como uma lista numerada de caracteres.
- Comentários longos têm prévia e Ler mais / Ler menos, com o mesmo comportamento no banco, estudo, simulados e prévia de qualidade.
- Mapas de alternativas válidos são preservados; dados de estudo e questões não são alterados.

# 0.5.1 — pacotes pessoais de treino

- Atalhos por assunto na visão geral e Biblioteca para praticar um pacote pessoal ou configurar simulados com seus IDs exatos.
- Recorte separado de oficiais Cesgranrio textuais, não anuladas, sem dependência de original marcada no catálogo.
- Origem própria, limites da hipótese de banca e estágio de revisão explícitos; revisão editorial não recebe selo de validação independente.
- Livros, banco próprio e scripts de elaboração ficam locais; seeds oficiais e dados anteriores preservados.

# 0.5.0 — localizar, ler e estudar

- Busca textual por página, filtros, trechos e leitura interna; PDFs com navegação entre páginas.
- Acesso contextual à leitura pela trilha, assunto e programa; busca global com Ctrl K.
- Conferência qualitativa da cobertura BNB TI / Desenvolvimento baseada no edital de 2022, com lacunas explícitas.
- Preparação de Markdown para todos os materiais locais cadastrados, incluindo HTML/texto.
- Guias próprios com IA, fontes locais e URLs públicas escolhidas, consentimento, prévia e revisão antes de salvar.
- Materiais, guias, recortes, banco e credenciais permanecem privados.

# 0.4.0 — PDFs em Markdown

- Fila local de conversão por página, retomada de tarefas, cache por SHA-256 e nova tentativa.
- Biblioteca com status, leitor formatado e download do Markdown; originais preservados.
- IA e organização de concursos utilizam o texto convertido, mantendo referências verificáveis.
- Backup aguarda conversões; materiais privados continuam fora do Git e do build Docker.
- Sem OCR ou interpretação de diagramas; extrações e questões exigem conferência.

# Histórico de versões

## 0.3.3 — 10/12/2026

- Buscar/Enter no banco libera novas tentativas para todos os resultados do filtro, inclusive outras páginas.
- Limpeza reaproveita a ação individual, preserva tentativas e não afeta questões fora da busca ou respostas de simulados.
- Aviso de histórico preservado após a busca; marcadores de limpeza são gravados em lote no navegador.

## 0.3.2 — 10/12/2026

- Alternativa errada escolhida em vermelho e gabarito correto em verde, com rótulos textuais.
- Acerto marcado mantém destaque verde; escolha antes de conferir fica azul/neutra.
- Mesmo feedback no banco, estudo por conteúdo, correção de simulados e prévia de rascunhos.
- Resumo de erro deixa de aparecer verde; temas claro/escuro e alternativas de imagem preservados.

## 0.3.1 — 10/12/2026

- Chat interpreta pedidos de simulado, seleção, desempenho e geração inédita sem usar a frase inteira como filtro.
- Simulados por área usam questões existentes e exibem faltas; abrem com seleção e configuração preenchidas.
- Estatísticas reais no chat com relatório no mesmo período e recorte.
- Geração inédita pelo pedido digitado abre revisão de qualidade; explicações mantêm seu contexto.
- Filtros de ano funcionam também com anos numéricos dos seeds oficiais.

## 0.3.0 — 10/12/2026

- Trilha por plano/cargo ligada à árvore de conteúdos, materiais e questões existentes.
- Meu estudo de hoje com contador, registro de tempo e revisões de lembrança.
- Raciocínio/confiança antes do gabarito, diagnóstico revisável e recuperação dos erros.
- Cronograma por disponibilidade, pesos confirmados e lacunas, com prévia e alerta de insuficiência.
- Busca de referências em vídeo, vínculo ao conteúdo e atividade na trilha.
- Snapshot antes da migração e inclusão da trilha no backup completo; dados pessoais e chaves seguem privados.

## 0.2.3 — 09/12/2026

- Popup simplificado: mensagens, compositor e ações rápidas; opções secundárias recolhidas.
- Ações registram pedido e resultado no chat, com indicadores de carregamento e prevenção de duplicatas.
- Abas com fechamento individual e histórico preservado; resultados não invadem outra conversa.
- Pedidos de ajuda contextuais automáticos e geração com botão de revisão.

## 0.2.2 — 09/12/2026

- Enunciados, contextos e alternativas fluem pela largura disponível, sem manter colunas artificiais do PDF.
- Recomposição visual de palavras partidas entre linhas; código, listas e tabelas preservam sua estrutura.
- Dados originais e gabaritos permanecem intactos.

## 0.2.1 — 09/12/2026

- Chat flutuante com ícone, popup e abas persistentes sem abandonar a página.
- Seleção de questões reais pelo assistente, com botões para lote exato e configuração de simulado.
- Histórico seguro para o provedor e navegação por ações validadas.
- Página ocupa a largura disponível ao reduzir zoom; popup limitado ao viewport.

Veja docs/CHAT_E_ACOES.md para exemplos e limites.

## 0.2.0 — 09/12/2026

- Concursos universais com cargos/edições e programas hierárquicos.
- Grade estruturada revisável e vínculos de materiais/questões por conteúdo.
- Propostas de organização por IA com citações e aplicação conferida.
- Conversas persistentes com abas, contexto e migração do cache antigo.
- Configurações com backup completo de estudos, prévia e restauração recuperável.
- Navegação recolhível, SVGs, temas e atalhos desativáveis.
- Estado de estudo legado preservado; catálogo/chat relacionais no mesmo SQLite.

Consulte docs/VERSAO_0_2.md para limites de backup, IA textual, transição e verificação visual pendente. Dados particulares e grade comercial não acompanham o repositório.
