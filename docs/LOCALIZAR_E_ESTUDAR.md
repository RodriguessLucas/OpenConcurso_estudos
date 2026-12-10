# Localizar, ler e estudar — 0.5.0

## Onde encontrar o conteúdo

Use **Localizar conteúdo** no menu ou **Ctrl K**. A busca consulta o texto dos materiais cadastrados, não apenas seus títulos. Digite um termo específico: SQL, normalização, Scrum, recursividade. Pode filtrar referências de estudo, provas/editais ou todo o acervo, além do formato. A busca é local, sem IA e sem envio externo.

Cada ocorrência mostra fonte, trecho e página física do PDF. **Ler página N aqui** abre o texto formatado, com página anterior/próxima; **Abrir PDF nesta página** usa `#page=N`. O número corresponde à página física do arquivo, que pode diferir da numeração impressa no livro. HTML e texto não recebem números de página inventados. O reconhecimento de possíveis sumários é heurístico: eles são sinalizados e perdem prioridade.

A Biblioteca tem **Localizar texto nos materiais**, **Ver cobertura BNB TI** e **Ler aqui**. Conteúdos e Concursos e conteúdos oferecem acesso contextual à busca/leitura. Na trilha, **Estudar conteúdo** abre as referências do assunto e a busca, sem navegar para outro cadastro nem reiniciar o cronômetro. Feche a leitura para voltar aos resultados e à atividade.

## Markdown dos arquivos existentes

Em Localizar conteúdo, **Preparar Markdown de todo o acervo** coloca os PDFs cadastrados na fila e prepara os HTMLs/textos disponíveis. Arquivos originais não mudam. PDFs continuam com os estados e limites descritos em [PDF e Markdown](PDF_E_MARKDOWN.md). Referências sem arquivo local não têm conteúdo para converter.

Textos/HTMLs são guardados em `dados/acervo/textos/<sha256>/documento.md`. Não é uma reprodução visual da página web: menus/scripts são descartados e links/diagramação podem se perder. O leitor remove HTML ativo. A busca usa índice temporário em memória, invalidado quando os textos mudam. Não exige indexador externo ou migração do banco.

## Criar guia próprio com IA

1. Localize o assunto e clique em **Criar guia de estudo com IA**.
2. Filtre as fontes locais pelo título e selecione até seis referências.
3. Opcionalmente, expanda **Complementar com referências da internet**: busque fontes e escolha os resultados ou cole até três URLs HTTPS públicas.
4. Confirme o envio dos recortes ao provedor selecionado e gere o rascunho. A chamada pode consumir a cota da sua conexão.
5. Leia a prévia, confira fontes, edite o Markdown se necessário e confirme a revisão antes de salvar. Use **Ler guia salvo** para estudar no sistema.

O sistema seleciona até três páginas/trechos de cada material local por afinidade lexical, com até 9 mil caracteres por fonte. Da internet, lê o trecho inicial de HTML/texto ou até seis páginas de PDF, com download de até 4 MB. Não acessa login, conteúdo pago nem resolve CAPTCHA. O modelo não navega livremente nem pode inventar fontes: recebe referências reais e deve citá-las por ID. Referências ausentes e URLs geradas pelo modelo são recusadas. Isso reduz erros de atribuição, mas não comprova que cada afirmação seja sustentada; a revisão continua necessária.

Rascunhos, recortes e proveniência ficam em `dados/acervo/guias/`. Depois da confirmação, o guia entra no acervo com indicação **guia próprio (IA)** e referências. Não passa a ser material oficial. Não há geração automática de guias em lote, chamadas pagas na conversão ou alterações em questões/gabaritos. Guias e materiais particulares não acompanham o Git ou os seeds.

## Cobertura BNB

A avaliação datada disponível no app usa o edital de TI de 2022, perfil Desenvolvimento, com conhecimentos gerais e específicos. O acervo tem cobertura parcial. Ocorrências em sumários, links e questões não demonstram uma aula completa, e páginas iniciais de sites não equivalem à documentação inteira. A grade comercial pré-edital 2026 não é um novo edital oficial.

A análise é qualitativa e não calcula uma porcentagem automática de preparação. Materiais adicionados depois da data indicada precisam de nova revisão. Exemplos de busca no relatório consultam o acervo atual, mantendo a distinção entre evidência textual e cobertura pedagógica.
