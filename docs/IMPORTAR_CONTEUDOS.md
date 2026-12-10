# Inserir conteúdos, buscar fontes e extrair questões

Use **Estudar → Inserir conteúdos**. O fluxo é feito pela interface; não exige SQL, edição de seed nem acesso ao banco.

PDFs agora são convertidos em segundo plano: acompanhe o status e leia/baixe o Markdown na Biblioteca. [Detalhes, limites e uso pela IA](PDF_E_MARKDOWN.md).

## Cadastro e material

1. Cadastre a disciplina e o assunto. O conteúdo aparece imediatamente em Conteúdos, sessões, revisões e vínculos.
2. Importe um PDF, TXT ou Markdown; cole texto; ou marque a opção de baixar uma URL HTTPS pública. Informe título e, opcionalmente, o conteúdo relacionado.
3. O material aparece na Biblioteca e no conteúdo vinculado. A biblioteca local consultada pela IA também passa a considerar o texto extraído, quando essa consulta estiver habilitada.

Limites iniciais: 12 MB por arquivo, 250 páginas por PDF e oito páginas de prova por pedido de extração. Textos precisam estar em UTF-8. PDFs com senha, corrompidos ou somente digitalizados podem não fornecer texto. Esta versão não faz OCR. A imagem Docker inclui Poppler; fora do Docker, instale `poppler-utils` no sistema para processar PDFs.

O arquivo original é preservado. URLs HTML são convertidas em texto, sem incorporar scripts. Arquivos idênticos são reconhecidos por hash e reutilizados. Não há navegação automática em páginas com login ou quebra de restrições de download.

## Busca na web com apoio de IA

**Buscar na web** consulta um feed público do Bing e apresenta os títulos, domínios e links que ele retornou. **IA: preparar e buscar** usa a conexão selecionada para preparar os termos e então realiza a mesma consulta real. A IA não fornece uma lista livre de links supostamente encontrados.

Confira a pertinência: use nome da banca, ano, cargo, prova/gabarito e, quando útil, `site:dominio-oficial`. O botão **Usar este endereço para importar** preenche a origem e o título; clique em **Importar** para baixar o documento escolhido. Encontrar algo na web não confirma que seja oficial ou que o gabarito corresponda ao caderno.

O buscador pode limitar ou bloquear consultas, retornar poucos resultados ou links pouco pertinentes. Nesse caso, o app oferece uma busca para abrir no navegador, e você pode importar o arquivo ou uma URL diretamente. A pesquisa não equivale a um navegador autônomo e não reproduz todas as capacidades deste chat do Codex.

O download permite somente HTTPS para endereços públicos e revalida redirecionamentos; destinos privados, loopback e credenciais na URL são recusados. O IP validado é usado na conexão TLS, com validação do nome e certificado. Consultas ao buscador e chamadas de IA são externas; evite colocar informações particulares nos termos de pesquisa.

## Extração e conferência

Selecione o material da prova e seu intervalo de páginas. Se houver um gabarito, importe-o também e selecione seu intervalo. **Ver páginas e texto** permite conferir a fonte antes de gastar uma chamada de IA.

**Extrair com a IA conectada** envia os textos escolhidos e solicita somente transcrição de questões existentes, sem criar questões ou resolver para deduzir respostas. Até 20 itens podem ser preparados por pedido. O rascunho guarda página, número, material e eventual trecho de gabarito indicado pelo modelo.

Se não houver gabarito e página correspondente, o campo de resposta começa vazio; preencha apenas após conferir uma fonte confiável. Páginas fora dos intervalos enviados são recusadas. A validação estrutural não prova que o modelo associou corretamente a prova ao gabarito.

A IA recebe texto, não as imagens. Em diagramas, fórmulas, tabelas e códigos, confira o PDF e as páginas renderizadas. Alternativas visuais podem precisar de conferência manual no original; esta primeira entrega não faz recortes automáticos confiáveis de todo novo diagrama. O banco conserva as páginas da fonte para esse caso.

Também é possível importar JSON de outra ferramenta, com o mesmo fluxo de revisão. Não é preciso conectar uma IA para cadastrar assuntos, importar materiais, consultar originais ou revisar JSON.

## Salvar e praticar

No rascunho, edite contexto, enunciado, alternativas, gabarito e observações. Desmarque os itens que não deseja incluir. Para cada item selecionado, marque **Conferi enunciado, alternativas, figuras e gabarito desta questão no original**. Sem essa confirmação ou sem um gabarito válido, o app recusa salvar.

As questões entram como **Importada · conferência humana**, com filtro próprio de origem. Não são rotuladas como questões novas geradas por IA nem automaticamente incorporadas ao acervo oficial compartilhado. O selo oficial dos seeds continua reservado ao pacote de referência mantido pelo projeto.

Depois de salvar, **Responder às questões importadas** abre aquele lote. Repetir o salvamento do mesmo rascunho não duplica as questões já incluídas. Rascunhos persistidos podem ser reabertos em **Atualizar rascunhos**; confirme novamente a revisão. Edições ainda não salvas na página devem ser concluídas antes de fechar o navegador.

## Persistência particular e backup

Originais, textos extraídos, imagens de páginas, catálogo e rascunhos ficam em `dados/acervo/`. Conteúdos, questões e progresso permanecem no SQLite particular. Os seeds nunca são escritos por esse fluxo, e nada em `dados/` entra no Git ou no contexto de build Docker.

O backup JSON de progresso não inclui arquivos do acervo, rascunhos ou credenciais. Para backup completo, encerre o app e copie `dados/` com seus arquivos; mantenha a cópia privada, pois essa pasta também pode conter conexões de IA.

Esta versão inclui cadastro e importação inicial. Edição/exclusão completa de documentos, OCR, extração visual multimodal, processamento autônomo de sites e exportação de pacotes públicos revisados continuam como evoluções futuras.
