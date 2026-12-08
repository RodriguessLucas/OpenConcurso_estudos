# Guia de uso da biblioteca — foco em TI

## O que precisamos agora

1. Uma referência oficial de conteúdo: usar o edital BNB TI 2022 como histórico e ajustar quando houver novo edital.
2. Diagnóstico técnico: fazer um bloco de 25 a 30 itens, sem consulta, antes de acumular teoria.
3. Uma fonte principal por lacuna: aprofundar o assunto em documentação ou livro aberto, registrar a regra e resolver novamente.
4. Revisões e medidas: registrar tempo, erros e chutes; revisar em 1, 7 e 30 dias. Reservar o domingo para o caderno de erros.

A lista atual vem do dossiê, não de um edital de 2027. A disciplina e o detalhamento definitivos deverão ser conferidos no documento oficial. O portal do BNB consultado informa que não há previsão de divulgação de novo edital: https://bancodonordeste.gov.br/acesso-a-informacao/perguntas-frequentes. Portanto, as datas, vagas de TI, remuneração projetada e Cesgranrio em 2027 no dossiê permanecem sem confirmação nesta coleta. O dossiê original foi preservado.

## Por onde começar em tecnologia

| Frente | Prioridade inicial | Referências da biblioteca |
| --- | --- | --- |
| Engenharia de software | Requisitos, Scrum/Kanban, testes, TDD/BDD, estimativas | Scrum Guide PT-BR, Manifesto Ágil e capítulos abertos de Engenharia de Software Moderna |
| Banco de dados | SQL, modelagem, normalização, transações e índices | PostgreSQL: tutorial, isolamento, índices e manual completo quando baixado; provas BNB/BNDES |
| Arquitetura e DevOps | Camadas, eventos, microsserviços, APIs, CI/CD e containers | Engenharia de Software Moderna, Twelve-Factor, RFC HTTP, Docker e Kubernetes |
| Programação | Estruturas, complexidade, POO/SOLID, Java, JS/TS e Python | Livro aberto de algoritmos quando baixado; capítulos de projeto do livro aberto; guias oficiais de linguagens |
| Segurança e nuvem | Controle de acesso, OAuth/OIDC/JWT, criptografia, serviços cloud | OWASP, RFC OAuth/JWT, AWS Well-Architected, Azure Architecture e LGPD |
| Infraestrutura complementar | Processos, threads, redes, protocolos | OSTEP processos, RFC TCP e prova BNB Perfil 2 |

As páginas oficiais de Java, Python, Spring, TypeScript, MDN, Git e cloud são pontos de entrada e consultas específicas. Não representam cópias integrais de toda a documentação desses ecossistemas. OWASP Top 10 é versionado; confira a edição indicada no arquivo e a exigência do edital. A referência API Security é a edição 2023.

## Questões que já estão aqui

- **BNB TI 2022:** edital, conhecimentos gerais, específicos de Desenvolvimento e de Infraestrutura/Segurança, gabaritos definitivos e justificativas de alterações.
- **BNDES 2024:** objetivas de Desenvolvimento, Cibersegurança, Suporte e Ciência de Dados; gabarito final; discursivas e padrões de resposta dessas áreas; edital retificado.
- **Banco interativo:** questões extraídas dos cadernos específicos de TI do BNB, BNDES, BB, BCB, Serpro, CNU Bloco 2 e Caixa RS. O catálogo informa as quantidades atuais. Gabaritos definitivos, imagens das páginas e PDFs completos ficam vinculados a cada item.

O BNB histórico permite reconhecer o conteúdo cobrado pelo órgão; o BNDES permite praticar TI com a Cesgranrio. Não assuma que formatos e pesos serão idênticos no próximo BNB. BB 2023 e Caixa TI RS 2024 agora integram a biblioteca e o banco interativo. As cópias da Caixa RS estão identificadas como fac-símiles públicos hospedados em espelho.

## Ciclo inicial proposto

Esta é uma sugestão operacional, sem alegar frequência estatística dos assuntos ou pesos do edital futuro:

- Dia 1: SQL e modelagem; 25 questões, correção e lacunas.
- Dia 2: engenharia de software, requisitos e testes.
- Dia 3: arquitetura, REST, eventos e DevOps.
- Dia 4: algoritmos, POO, Java e JavaScript.
- Dia 5: segurança e nuvem.
- Dia 6: bloco misto técnico ou prova completa; revisar erros e treinar discursiva técnica do BNDES.
- Dia 7: revisões pendentes e caderno de erros; ajustar a próxima semana pelos erros reais.

Os 1/7/30 dias são um ponto de partida configurado no painel, não uma previsão científica individual. Ajuste a agenda pela sua retenção. Português e lógica podem ter pequenos blocos de apoio sem deslocar o foco de TI.

## O que ainda precisa ser complementado

- Comentários pedagógicos para as questões oficiais; hoje o painel apresenta o gabarito e a origem.
- Um material dedicado para cada lacuna que aparecer: APF/IFPUG, modelagem/normalização, DAMA e padrões específicos podem exigir referências adicionais; o pacote não promete substituir todos os livros do dossiê.
- Conferência de código, figuras e textos compartilhados nas imagens e no PDF: a transcrição automática não preserva toda a diagramação.
- Refinamento do conteúdo e dos pesos após confirmação do edital de TI.

Sem necessidade de comprar uma plataforma para começar. O banco local aceita cadastro manual de questões que você tenha acesso autorizado para usar. Preserve sempre órgão, ano, banca, número e versão do gabarito.

## Fontes principais

- BNB/Cebraspe 2022: https://www.cebraspe.org.br/concursos/banco_do_nordeste_22
- BNDES 2024: https://www.bndes.gov.br/wps/portal/site/home/quem-somos/trabalhar-no-bndes/concursos-selecao-publica-2024/
- Scrum Guide: https://scrumguides.org/download
- Engenharia de Software Moderna, Marco Tulio Valente: https://engsoftmoderna.info/
- PostgreSQL: https://www.postgresql.org/docs/
- Twelve-Factor: https://12factor.net/pt_br/

URLs específicas de cada download, datas, integridade e eventuais erros estão em `dados/biblioteca.json`. Consulte o catálogo para saber o que realmente está disponível localmente.
