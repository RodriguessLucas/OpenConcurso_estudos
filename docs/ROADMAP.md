# Roadmap — OpenConcursos

Versão inicial voltada a TI para o Banco do Nordeste, com acervo complementar de outras seleções. Este documento registra intenção, sem cronograma ou promessa de entrega.

## Conteúdos mantidos pelo app: primeira entrega disponível

A aba Inserir conteúdos já permite cadastrar assuntos, importar PDF/texto/URL, buscar fontes e extrair questões com uma IA conectada, mantendo revisão humana antes de salvar. Os documentos e rascunhos ficam no acervo privado, sem editar seeds. Veja [uso e limites](IMPORTAR_CONTEUDOS.md).

A evolução seguinte inclui edição/exclusão completa dos materiais, OCR e melhor processamento visual.
Critérios de evolução (alguns parcialmente atendidos na primeira entrega):

- Criar, editar e organizar assuntos/disciplinas no app.
- Importar PDF/texto/link com título, origem e metadados.
- Validar tipo/tamanho e extrair texto com tratamento de falhas.
- Vincular material a assunto e questões, com confirmação do usuário.
- Separar acervo inicial de dados pessoais; atualizar seeds sem sobrescrever cadastros locais.
- Exportar/importar pacotes públicos de conteúdo sem progresso, segredos ou questões particulares por acidente.
- Documentar e testar migração, duplicatas e procedência.

O seed continuará sendo um pacote inicial reprodutível, não uma cópia da base de quem usa o sistema.

## Entrega 0.2.0

Cadastro universal com cargos/edições, programa hierárquico, grade revisável, vínculos de materiais e questões, propostas com evidências, conversas persistentes e backup em Configurações estão disponíveis. O estado legado foi preservado, conforme [decisão de transição e limites](VERSAO_0_2.md).

## Outras evoluções planejadas

| Área | Evolução pretendida |
| --- | --- |
| Concursos | Ampliar os perfis e o mapeamento com evidências já disponíveis; melhorar processamento visual e fontes |
| Acervo | Revisão editorial e melhor preservação de código, tabelas, figuras e textos compartilhados |
| Qualidade | Calibração e avaliação humana das questões próprias e da classificação |
| Experiência | Acessibilidade, avaliação com usuários e empacotamento do lançador |
| Engenharia | Integração contínua e ampliação de testes de instalação/migração |
| Pesquisa | Protocolo de usabilidade e avaliação de fidelidade das explicações com fontes |

## Fora das entregas atuais

Não há, nesta versão, hospedagem multiusuário, resultado comprovado de melhoria da aprendizagem, estimativa de aprovação ou garantia de equivalência das questões de IA às oficiais. Essas alegações exigiriam implementação e avaliação próprias.
