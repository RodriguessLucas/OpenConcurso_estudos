# Acervo BNB e elementos visuais

## Cobertura oficial BNB TI 2022

O acervo inicial inclui as 190 questões únicas dos três cadernos objetivos de TI do BNB 2022, com os gabaritos definitivos correspondentes:

| Caderno | Numeração | Questões |
| --- | --- | --- |
| Conhecimentos gerais, compartilhados pelos cargos 1 e 2 | 1–50 | 30 de Língua Portuguesa e 20 de Raciocínio Lógico e Quantitativo |
| Perfil 1 — Desenvolvimento de Sistemas | 51–120 | 70 |
| Perfil 2 — Infraestrutura e Segurança da Informação | 51–120 | 70 |

Um conjunto completo por perfil corresponde a gerais (50) + específicas (70). As gerais não são duplicadas por cargo. Os IDs antigos de Desenvolvimento foram preservados; não é necessário limpar o banco local. Anuladas permanecem disponíveis para consulta e ficam fora de novos simulados. Discursivas, quando presentes nos documentos, não recebem correção automática.

A cobertura é dos cadernos objetivos, não uma alegação de que todo subassunto do edital está representado por uma questão. O edital de 2022 contém Português e Raciocínio Lógico e Quantitativo nos conhecimentos gerais; não contém Inglês nessa parte. Linguagens e tecnologias de programação integram o perfil de Desenvolvimento. Um edital futuro precisa ser conferido separadamente.

Fontes locais: edital `materiais/provas/edital-bnb-ti-2022-7efcf12.pdf`, provas e gabaritos identificados por cargo em `seeds/biblioteca.json`, com links de origem do Cebraspe. As cópias de referência também ficam em `conteudos/`.

## Alternativas inteiramente gráficas

Foram conferidas visualmente no PDF e recortadas as cinco alternativas de cada questão:

- **CNU 2024, Bloco 2, questão 39:** diagramas Entidade-Relacionamento, páginas 13–15.
- **BB 2023, Agente de Tecnologia, questão 67:** árvores binárias, páginas 22–23.

No BB, as letras ficam centralizadas verticalmente nos diagramas; cortar apenas entre os rótulos removeria partes das árvores. Os limites revisados estão em `scripts/pdf_visuais.py`. Os arquivos resultantes ficam em `materiais/questoes/<id>/`, com origem, página e coordenadas registradas no seed. Nenhum diagrama foi redesenhado ou gerado por IA.

`optionImages` relaciona cada letra às imagens correspondentes. O mesmo componente exibe as alternativas no banco, no conteúdo, no simulado e na correção. A escolha continua sendo A–E; o gabarito oficial não foi alterado. A descrição alternativa identifica a imagem e a página; ainda não existe transcrição semântica completa dos diagramas para leitores de tela.

## Demais questões e limites da conferência

Todos os 555 registros passaram pela checagem automática de alternativas vazias e resíduos reconhecidos de cabeçalho/rodapé. Esse exame localizou as duas questões inteiramente gráficas acima. A checagem não prova que todos os demais enunciados e alternativas estejam semanticamente completos nem substitui revisão editorial individual.

Nos itens já sinalizados como dependentes de figura, código ou contexto, as páginas originais aparecem abertas por padrão. Português e lógica do BNB também incluem os textos/situações compartilhados. Fórmulas extraídas podem perder expoentes e símbolos: a imagem do PDF deve ser usada para conferir a notação. Os diagramas com recortes próprios não precisam duplicar automaticamente as páginas inteiras, que continuam disponíveis para consulta e ampliação.

A IA recebe o contexto textual e um aviso explícito quando a questão depende de imagens. A integração atual não envia os pixels dos diagramas e não deve afirmar que os analisou. Para análise semântica de uma figura, forneça a descrição necessária ou use um fluxo de IA que suporte a imagem fora desta integração.

## Manutenção reproduzível

A manutenção de recortes usa Poppler e Pillow (`python3 -m pip install Pillow` no ambiente de manutenção). São dependências da extração, não do servidor Docker.

```bash
python3 scripts/extrair_questoes.py
python3 scripts/classificar_questoes.py
python3 scripts/validar_seeds.py --atualizar-manifesto
python3 scripts/atualizar_catalogo.py
python3 scripts/salvar_copia_conteudos.py
```

Depois de executar, examine os relatórios em `conteudos/extraidos/auditoria_visual.json`, `auditoria_paginacao.json` e `relatorio_importacao.json`. Novos diagramas sem limites revisados ficam para conferência no original, sem assumir que as letras marcam o início da imagem. Confira visualmente todos os novos recortes antes de compartilhar o seed. Dados de uso e credenciais permanecem exclusivamente em `dados/`, fora dos commits e do build.
