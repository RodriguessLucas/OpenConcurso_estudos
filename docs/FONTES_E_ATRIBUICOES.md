# Fontes e atribuições

OpenConcursos é um projeto independente. Banco do Nordeste, órgãos e bancas mencionados não são autores nem patrocinadores da aplicação. Nomes e marcas identificam as fontes das provas e os serviços integrados.

## Acervo inicial

O catálogo em `CATALOGO.md`, os registros em `seeds/biblioteca.json` e os arquivos de procedência em `conteudos/` identificam as referências coletadas. O seed de questões guarda órgão, banca, prova, número e ligações para caderno/gabarito quando disponíveis. As cópias da Caixa RS hospedadas no Qconcursos são identificadas como espelhos de documentos; não incluem banco privado de questões ou comentários pagos.

Os documentos técnicos, editais, provas, gabaritos, textos e imagens de terceiros mantêm sua autoria e suas condições originais. Estarem disponíveis publicamente não atribui ao projeto a propriedade nem uma licença geral sobre esses conteúdos. Consulte a fonte original antes de reutilizar ou redistribuir materiais fora deste acervo. Não se aplica automaticamente ao acervo uma eventual licença do código.

A extração e a classificação automática são auxiliares. Figuras, código, tabelas e enunciados compartilhados podem exigir a leitura do PDF; o gabarito original deve ser conferido. As questões próprias ou geradas por IA não integram os seeds oficiais.

## Dependências incluídas

Markdown usa Marked e DOMPurify incluídos em `sistema/vendor/`, com versões, origens e licenças descritas no README desse diretório e nos respectivos arquivos de licença. As dependências Python estão em `requirements.txt`; as dependências de testes JavaScript, em `testes/package.json` e `package-lock.json`.

## Licença do código

Uma licença geral do código ainda não foi definida pelo mantenedor. A visibilidade pública do repositório não deve ser apresentada como concessão de uma licença permissiva. A escolha e publicação de uma licença explícita é uma pendência para facilitar contribuições e reutilização.

## Método de engenharia reversa e referências BB

O protocolo interno adapta [engenharia-reversa-concursos](https://github.com/thalleskayke6/engenharia-reversa-concursos), sob CC BY 4.0, com método creditado a Valter Rodrigues e sistematização independente de thalleskayke6. Textos originais e licença estão em `sistema/skills/engenharia-reversa/original/`; o SKILL.md identifica a adaptação. Os autores não endossam este projeto. A atribuição e a licença desse material continuam válidas independentemente da licença geral do aplicativo.

O catálogo `seeds/referencias_externas.json` reúne metadados factuais de 50 links da lista [edital-bb](https://github.com/programacaodinamica/edital-bb), com revisão de origem registrada. Não foi encontrada licença no repositório consultado; seu README, livros e cursos não foram redistribuídos. Trata-se de referências históricas do Banco do Brasil, não de um banco de questões nem de um edital do BNB. Disponibilidade dos destinos não foi verificada. Veja [adaptação, procedência e limites](CONCURSOS_E_ENGENHARIA_REVERSA.md).
