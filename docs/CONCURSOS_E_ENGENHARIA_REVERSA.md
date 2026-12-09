# Concursos e estratégia

A aba reúne perfis de concurso, busca de fontes, mapeamento documental com IA e análise das questões disponíveis no computador. A entrega inicial continua focada no BNB TI; criar um perfil não importa automaticamente provas de outro concurso.

## Uso

1. Conecte e selecione um modelo em Assistente IA.
2. Em Concursos e estratégia, crie um perfil com cargo, banca, órgão, anos e provas. O atalho BNB TI 2022 é histórico, sem afirmar inscrições abertas.
3. Busque fontes, selecione documentos da biblioteca ou informe URLs HTTPS públicas; salve o perfil. Resultados de busca são pistas, não confirmação de edital vigente.
4. Clique em **IA: buscar, ler e mapear este concurso**. A tarefa lê as fontes, propõe disciplinas e assuntos e mostra citações por documento/página. Confira o edital original, selecione os assuntos e confirme a revisão para adicioná-los aos Conteúdos. A operação preserva progresso e notas e evita repetir tópicos existentes.
5. Confira os pesos no edital e marque sua confirmação antes de usá-los na prioridade. Treine a amostra, acompanhe erros e acertos por chute e use a proposta de ciclo de estudo como orientação ajustável.

A incidência local usa a classificação existente. O mapa por assunto usa classificações propostas pela IA em até 60 questões da amostra, com evidência textual, sem forçar itens não classificados. As tabelas informam os respectivos denominadores. Prioridade com peso confirmado usa peso × quantidade observada / tamanho da amostra. Ausência de questões não significa irrelevância, e esses números não estimam probabilidade de aprovação ou incidência nacional.

O perfil histórico de Desenvolvimento BNB tem 120 itens possíveis e 115 elegíveis após excluir anuladas. Filtros e acervo pessoal podem alterar esse total. Questões geradas por IA não compõem a amostra oficial; importadas só entram quando revisadas e habilitadas explicitamente.

## Evidências e limites da IA

O servidor confere referências, citações literais e identificadores de questões. Isso não certifica a interpretação semântica: a revisão humana continua necessária. Pesos sugeridos pela IA não são aplicados automaticamente. Prazos e situação do concurso só devem ser aceitos após conferir a fonte oficial.

Cada mapeamento lê até 96.000 caracteres, divididos em lotes, e analisa até 60 exemplos de questões. O limite conservador é de 13 chamadas ao modelo; fontes parciais são indicadas. A integração atual é textual, sem OCR ou leitura dos pixels dos diagramas. PDFs protegidos, digitalizados e páginas incompatíveis podem não ser aproveitados.

A tarefa fixa o provedor/modelo selecionado no início, registra a versão/hash da skill e guarda resultados localmente. Cancelar impede as próximas chamadas, mas uma chamada já enviada pode consumir cota. Reiniciar o servidor interrompe tarefas pendentes; não há repetição paga automática. Nenhuma chave é gravada nos resultados das tarefas.

## Erros, chutes e Anki

Selecione até cinco erros ou acertos por chute e forneça o trecho correto da referência quando solicitado. Um enunciado errado não vira uma afirmação verdadeira apenas por ter sido respondido. Itens sem evidência suficiente são omitidos; figuras exigem uma referência textual adequada.

A IA propõe cartões curtos, um por questão. Edite, confira e marque cada cartão como revisado antes de salvar. O download TSV contém somente cartões revisados e é compatível com importação como cartões básicos no Anki. O app não executa FSRS: configure-o no Anki, se desejar. As revisões existentes no aplicativo continuam independentes.

## Método, autoria e adaptação

Integração baseada em [engenharia-reversa-concursos](https://github.com/thalleskayke6/engenharia-reversa-concursos), revisão `8e2d38de2d93fd771608b3e74c68fbdd3d6a5469`, sob **CC BY 4.0**. Método creditado a [Valter Rodrigues](https://www.youtube.com/@ValterRodrigues01), com sistematização independente de thalleskayke6. Não há endosso dos autores ao aplicativo.

O protocolo adaptado está em `sistema/skills/engenharia-reversa/SKILL.md`; textos e licença originais ficam em `original/`. É uma skill interna da aplicação, não uma instalação no Codex. Nenhum código do repositório foi executado. Os textos originais arquivados podem referenciar imagens/links relativos disponíveis apenas na origem.

A adaptação amplia o método para outras bancas, exige evidência e confirmação de pesos, trata a frequência como amostra observada e separa recomendações de resultados demonstrados. Não reproduz promessas de aprendizagem ou uma implementação FSRS.

## Referências edital-bb

[programacaodinamica/edital-bb](https://github.com/programacaodinamica/edital-bb), revisão `9c0e60049ba94520462010c2f1d477dc3e90331c`, oferece uma lista de links para o BB Agente de Tecnologia 2022/2023. Não é uma base SQL nem um banco de questões/gabaritos. O catálogo integrado contém **50 links únicos**, com procedência, categoria e indicação de links comerciais; não copia livros ou cursos. BB e BNB são concursos diferentes.

Vídeos e produtos comerciais abrem na origem. Documentos compatíveis podem ser importados por ação explícita para a biblioteca privada. Disponibilidade, atualização e gratuidade de cada destino precisam ser conferidas. Para regenerar o catálogo a partir de uma cópia do README de origem:

```bash
python3 scripts/importar_referencias_edital_bb.py /caminho/README.md --commit REVISAO_DA_ORIGEM
python3 scripts/validar_seeds.py
```

## Persistência e privacidade

Perfis, tarefas e cartões ficam em `dados/concursos/`, ignorado pelo Git e pela construção Docker. Assuntos aplicados ficam no banco pessoal. Os seeds e o catálogo público não recebem resultados, credenciais ou cartões particulares. O backup JSON de progresso não inclui os perfis/tarefas/cartões: para uma cópia completa, encerre o aplicativo e copie a pasta privada `dados/` com suas permissões preservadas. Ela pode conter credenciais; não publique essa cópia.

![Perfil histórico e estratégia](imagens/concursos-estrategia.jpg)
