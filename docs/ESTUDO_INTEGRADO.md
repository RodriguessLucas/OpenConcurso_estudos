# Espaço de estudo por conteúdo

## Abrir e estudar

**Conteúdos** apresenta cartões com disciplina, andamento, tempo registrado, quantidade de questões distintas praticadas, último resultado e revisões para retomar. A ordenação pode priorizar revisões atrasadas, revisões de hoje e dificuldades registradas. Há filtros por disciplina/andamento e busca textual.

**Abrir conteúdo** reúne na mesma página:

- Materiais da biblioteca, com links para o arquivo no PC e para sua origem.
- Vínculos manuais e sugestões automáticas por termos dos títulos/caminhos ou dos trechos encontrados localmente. A correspondência automática não é uma classificação oficial.
- Questões com o mesmo ID de conteúdo (considerando a classificação pessoal). É possível responder, conferir, limpar e fazer novas tentativas ali mesmo, sem abrir outra aba do app. O histórico é preservado.
- Registro de minutos, aprendizado e dúvidas, com opção de criar revisões em 1/7/30 dias.
- Agendamento de uma revisão em data escolhida, conclusão das revisões e avaliação da lembrança.
- Anotações particulares e vídeos salvos.

**Fixar neste conteúdo** faz um vínculo manual. A lista completa da biblioteca também permite **Vincular e estudar**, inclusive quando a busca automática não identificou a relação. Nenhum vínculo pessoal modifica o catálogo público ou os seeds.

Formulários de sessão, anotações, agendamento e vínculos preservam seu texto durante atualizações de referências em segundo plano. Após registrar uma sessão, o formulário de sessão é limpo para a próxima, e o conteúdo passa de Não iniciado para Em estudo.

## Métricas e interpretação

- **Tempo estudado:** soma dos minutos informados nas sessões; não é estimado pelo tempo de janela aberta.
- **Prática:** questões distintas com pelo menos uma tentativa / total relacionado ao conteúdo.
- **Acerto:** última tentativa registrada de cada questão distinta; inclui respostas no chute. Não soma repetidamente a mesma questão ao denominador e não representa chance de aprovação.
- **Revisões:** atrasadas (antes de hoje), de hoje, futuras e concluídas.
- **Pontualidade:** concluídas até a data prevista / concluídas com datas de conclusão e previsão registradas. Registros sem data não entram na medida. Não é uma medida de retenção.
- **Ritmo semanal:** minutos registrados em cada um dos últimos sete dias.
- **Conclusão do conteúdo:** marcação pessoal, independente de acerto e de domínio comprovado.

A página **Revisões** mostra os totais, agenda e histórico, filtros de pendentes/hoje/próximos sete dias/concluídas e links para o espaço do conteúdo. Avaliar Difícil, Boa ou Fácil agenda a próxima em 1, 7 ou 30 dias. Datas pendentes repetidas para o mesmo conteúdo não são criadas pelo registro integrado.

## Referências locais com IA

**Localizar trechos exatos** funciona sem enviar dados para uma IA externa. A busca lexical devolve título, caminho, origem, texto do trecho e sua posição no extrato.

**IA: indicar o que ler** envia esses trechos apenas se a preferência de compartilhamento local estiver habilitada. Se não estiver, a interface oferece um botão explícito para permitir e continuar. Sem conexão de IA, os trechos continuam disponíveis e há acesso à configuração. Os IDs citados precisam pertencer ao conjunto fornecido.

A página do PDF é calculada a partir dos separadores de página do texto extraído quando disponíveis, e identificada como a página inicial do trecho. Sem esses marcadores, o app não inventa página: informa a posição do trecho e permite conferir o arquivo original. A orientação da IA não substitui a conferência da referência completa.

## YouTube

Há dois fluxos diferentes:

1. **Buscar direto no YouTube:** abre uma busca do assunto no navegador, sem configuração de chave nem promessa de que os resultados já foram avaliados.
2. **IA: buscar vídeos:** com a conexão de IA, prepara a consulta. Para exibir resultados reais dentro do app, configure uma chave própria da **YouTube Data API v3**, habilitada no Google Cloud. O app consulta `search.list`, usa somente IDs de vídeo retornados pela API e pode pedir à IA que selecione candidatos entre esses resultados. Sem essa chave, apresenta uma consulta para abrir no YouTube, não links inventados de vídeos.

A chave de busca do YouTube é separada da conexão Gemini/Google e não é reaproveitada automaticamente. Ela fica no arquivo privado `dados/ia-config.json` (0600), fora do Git, dos seeds e do build. A tela permite salvar e remover essa chave. A busca consome a cota do projeto Google, e a orientação da IA pode consumir sua API.

A indicação é baseada em título e descrição: o app não assiste à aula, não verifica integralmente seu conteúdo, não baixa vídeos nem faz reprodução automática. **Salvar no conteúdo** guarda o link e metadados no estado pessoal do tópico.

Fontes da integração: [YouTube search.list](https://developers.google.com/youtube/v3/docs/search/list) e [parâmetros de API do Google](https://cloud.google.com/apis/docs/system-parameters).

## Persistência e privacidade

Sessões, revisões, notas, vínculos manuais e vídeos salvos permanecem no banco SQLite local e nos backups pessoais do progresso. Não entram em arquivos de seed nem no Git. As sugestões de busca ficam em memória durante o uso; os vídeos só são persistidos quando você escolhe salvar.
