# Concursos universais — especificação funcional

Status: implementação iniciada, funcionalidades ainda pendentes.

## Cenários de aceite

1. Cadastrar dois concursos com edições/cargos e selecionar o plano ativo. Editar ou arquivar um não altera o outro; histórico permanece consultável.
2. Organizar disciplinas, tópicos e subtópicos, reordenar e associar materiais e questões. Rejeitar ciclos; reutilização entre concursos não duplica tentativas nem altera a origem oficial da questão.
3. Importar a grade BNB Pré-Edital 2026 como referência comercial particular, com prévia e ordem original. Reimportar não duplica; aviso não vira aula e PDF catalogado não aparece como arquivo baixado.
4. Enviar PDF ou buscar fontes com IA; conferir árvore e associações propostas com evidências; aplicar apenas itens aprovados. Falha/cancelamento não aplica proposta parcial silenciosamente.
5. Manter duas conversas independentes com anexos, títulos e contexto. Trocar abas durante geração não mistura mensagens; recarregar mantém histórico.
6. Exportar backup em Configurações e restaurar em instância limpa. Conferir contagens e anexos; pacote padrão não contém chaves; pacote inválido deixa a base atual intacta.
7. Usar interface por teclado, com menu e subitens recolhíveis, temas, zoom e ícones rotulados. A marca usa “Seu sistema gratuito para estudar para concurso”.
8. Migrar a base existente preservando IDs, progresso, notas, questões próprias e imagens; reiniciar a migração sem duplicar dados.

## Regras transversais

A skill de engenharia reversa continua orientando fontes, amostra de incidência, pesos conferidos e revisão de lacunas. IA não certifica editais vigentes, não inventa vínculos oficiais e não publica dados particulares. SQLite permanece local; o funcionamento básico independe de API paga.

## Validação

Cada cenário precisa de teste de serviço ou migração e verificação de interface apropriada. Docker e lançador são verificados no fechamento da entrega. Testes não consomem provedores pagos sem necessidade e não usam credenciais pessoais.
