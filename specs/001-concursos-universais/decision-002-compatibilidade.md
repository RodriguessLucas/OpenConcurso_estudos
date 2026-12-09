# Decisão 002 — entregar programa relacional sem duplicar o estado legado

Implementação altera o plano inicial de corte integral. Questões/tentativas/sessões/revisões/simulados continuam com uma única fonte de escrita na API atual. Novas entidades do programa e chat usam tabelas e índices no mesmo SQLite; associações usam IDs legados, sem copiar enunciados ou histórico para as tabelas experimentais da migração.

Motivo: evitar duas cópias divergentes ou uma reescrita simultânea de todos os consumidores do JSON. O catálogo só armazena vínculos; a projeção para estudar usa o ID de conteúdo e mantém o progresso existente. A importação experimental segue restrita a cópias, com testes, sem cortar produção.

A entrega funcional cobre os novos fluxos; normalização integral do legado fica explicitamente fora da versão 0.2.0. A limitação de verificação visual nesta sessão também está registrada, sem alegar que DOM simulado equivale a revisão em navegador.
