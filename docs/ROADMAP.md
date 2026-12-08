# Roadmap — OpenConcursos

Versão inicial voltada a TI para o Banco do Nordeste, com acervo complementar de outras seleções. Este documento registra intenção, sem cronograma ou promessa de entrega.

## Prioridade central: conteúdos mantidos pelo app

Hoje os tópicos e o catálogo inicial entram pelos seeds e pelos scripts de manutenção. A próxima evolução central é permitir cadastrar, editar e importar conteúdos e materiais pela interface, sem editar JSON ou executar coletores manualmente.

Critérios propostos de conclusão:

- Criar, editar e organizar assuntos/disciplinas no app.
- Importar PDF/texto/link com título, origem e metadados.
- Validar tipo/tamanho e extrair texto com tratamento de falhas.
- Vincular material a assunto e questões, com confirmação do usuário.
- Separar acervo inicial de dados pessoais; atualizar seeds sem sobrescrever cadastros locais.
- Exportar/importar pacotes públicos de conteúdo sem progresso, segredos ou questões particulares por acidente.
- Documentar e testar migração, duplicatas e procedência.

O seed continuará sendo um pacote inicial reprodutível, não uma cópia da base de quem usa o sistema.

## Outras evoluções planejadas

| Área | Evolução pretendida |
| --- | --- |
| Concursos | Perfis por edital, órgão e cargo, sem depender do foco inicial BNB |
| Acervo | Revisão editorial e melhor preservação de código, tabelas, figuras e textos compartilhados |
| Qualidade | Calibração e avaliação humana das questões próprias e da classificação |
| Experiência | Acessibilidade, avaliação com usuários e empacotamento do lançador |
| Engenharia | Integração contínua e ampliação de testes de instalação/migração |
| Pesquisa | Protocolo de usabilidade e avaliação de fidelidade das explicações com fontes |

## Fora das entregas atuais

Não há, nesta versão, hospedagem multiusuário, resultado comprovado de melhoria da aprendizagem, estimativa de aprovação ou garantia de equivalência das questões de IA às oficiais. Essas alegações exigiriam implementação e avaliação próprias.
