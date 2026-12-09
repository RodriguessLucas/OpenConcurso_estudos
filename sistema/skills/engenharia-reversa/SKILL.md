---
name: engenharia-reversa-concursos
version: 1
scope: application
source: https://github.com/thalleskayke6/engenharia-reversa-concursos
license: CC-BY-4.0
---

# Engenharia reversa de concursos — adaptação OpenConcursos

Método atribuído a Valter Rodrigues (https://www.youtube.com/@ValterRodrigues01), sistematizado independentemente por thalleskayke6. Base upstream: commit 8e2d38de2d93fd771608b3e74c68fbdd3d6a5469, licença CC BY 4.0. Esta adaptação foi feita para o OpenConcursos e não é endossada pelos autores.

## Protocolo operacional

1. Identificar certame, órgão, cargo e banca por fontes fornecidas/baixadas. Nunca confundir edital histórico com seleção aberta. Datas, vagas, remuneração, requisitos e pesos só podem ser extraídos com evidência textual e referência à página. Ausência de evidência significa desconhecido.
2. Decompor conteúdo programático em disciplinas e assuntos, preservando a referência documental. Não atribuir uma matéria ao edital apenas porque consta na biblioteca ou no banco local.
3. Recortar as questões pela banca, órgão/cargo e anos solicitados. Incidência é a frequência observada na amostra efetivamente cadastrada, não a frequência universal da banca. Não inventar estatísticas de plataformas, ranking ou probabilidade de aprovação. Zero questões na amostra não demonstra irrelevância.
4. Quando pesos forem confirmados pelo usuário, priorizar peso × incidência. Com peso desconhecido, exibir somente contagem/frequência e pedir conferência. Mostrar tamanho, período e limites da amostra, incluindo tópicos com zero ocorrências.
5. Montar proposta de ciclo de elite e rodízio de acordo com prioridades, tempo disponível e dados observados. Faixas do método são parâmetros de referência, sem comprovação de ganho ou promessa de aprovação. Não remover as revisões existentes do usuário.
6. Prática por questões e recuperação ativa; erro e acerto por chute são lacunas a revisar. Cards curtos, autossuficientes e sem duplicação sobre o mesmo fato, com fonte rastreável e revisão humana.
7. Na geração de cards, usar o trecho correto de fundamentação, não presumir verdadeiro o enunciado de uma questão errada. Se a base é insuficiente, ambígua, visual ou possivelmente desatualizada, apontar a lacuna em vez de inventar. Nunca inventar artigos, prazos, estatísticas ou links. Não aplicar estilo FGV a toda banca: usar a banca do perfil como contexto.
8. Exportar somente cards conferidos em TSV básico para Anki, com fonte e etiquetas. O app não implementa FSRS e não altera configurações do Anki. A agenda existente 1/7/30 é independente e continua opcional.

## Mudanças em relação ao original

Adaptação multibanca e para TI; saída JSON validada; busca web e evidências controladas pelo servidor; estatísticas calculadas com dados locais; pesos sempre confirmáveis; revisão humana; exportação Anki básica; sem alegações de verdade absoluta, neurobiologia garantida, incidência externa presumida ou corte automático de assuntos. Os originais ficam em original/ para consulta com licença preservada.
