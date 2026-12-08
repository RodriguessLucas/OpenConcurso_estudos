# Modelos sugeridos para o oConcurso

Consulta às fontes oficiais: 08/12/2026. Sugestões editoriais para testar no nosso banco, sem benchmark próprio. IDs via roteadores podem ser diferentes. Gratuidade e preços mudam; confirme a página do fornecedor antes de usar.

## Nemotron 3.5 Lightning

- Modalidade: API com opção gratuita.
- ID direto: `nvidia/nemotron-3.5-lightning-30b-a3b`.
- Uso sugerido: Primeiro teste sem pagar: rascunhos de questões, classificação e explicações de TI.
- Custo: Endpoint gratuito para prototipagem; limites e disponibilidade da NVIDIA.
- Limites: Revise o português, a resposta única e a validade do JSON. A oferta gratuita pode mudar.
- [Fonte oficial](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b).

## Nemotron 3 Ultra

- Modalidade: API com opção gratuita.
- ID direto: `nvidia/nemotron-3-ultra-550b-a55b`.
- Uso sugerido: Alternativa para analisar questões técnicas mais trabalhosas pela API.
- Custo: Endpoint gratuito para prototipagem, sujeito a cota e fila.
- Limites: A página não anuncia saída estruturada. Para gerar questões, nosso validador pode exigir nova tentativa. Não é sugestão de instalação em PC comum.
- [Fonte oficial](https://build.nvidia.com/nvidia/nemotron-3-ultra-550b-a55b).

## Gemini 3.5 Flash-Lite

- Modalidade: API com opção gratuita.
- ID direto: `gemini-3.5-flash-lite`.
- Uso sugerido: Resumos, etiquetas de assunto e explicações curtas com os materiais locais.
- Custo: Tem camada gratuita e paga, conforme a conta, a região e as cotas.
- Limites: Para questões difíceis, prefira revisão por outro modelo e pelo usuário. Na camada gratuita, os termos informam uso do conteúdo para melhoria dos produtos.
- [Fonte oficial](https://ai.google.dev/gemini-api/docs/pricing).

## DeepSeek Flash

- Modalidade: API paga.
- ID direto: `deepseek-flash`.
- Uso sugerido: Minha sugestão de partida paga para o uso diário: gerar rascunhos e explicar alternativas.
- Custo: API paga de menor custo relativo; cobrança por tokens e condições de cache/horário.
- Limites: A recomendação é de custo/uso, não resultado de avaliação no nosso banco. Faça um lote piloto antes de gerar em volume.
- [Fonte oficial](https://api-docs.deepseek.com/quick_start/pricing/).

## GPT-6.2 Sol

- Modalidade: API paga.
- ID direto: `gpt-6.2-sol`.
- Uso sugerido: Revisar gabaritos próprios, ambiguidades, código e questões médias/difíceis.
- Custo: API paga; também pode aparecer no login ChatGPT conforme o catálogo e a elegibilidade da conta.
- Limites: Eu reservaria um modelo deste porte para revisão e pedidos mais difíceis. Confirme o custo atual antes de usar em lote.
- [Fonte oficial](https://developers.openai.com/api/docs/pricing).

## Claude Sonnet 5.5

- Modalidade: API paga.
- ID direto: `claude-sonnet-5-5`.
- Uso sugerido: Alternativa para revisão técnica e explicações detalhadas das alternativas.
- Custo: API paga. Assinatura de chat Claude não é uma chave de API.
- Limites: Sugestão de avaliador de um segundo fornecedor. Não tratamos uma resposta concordante entre duas IAs como garantia de gabarito.
- [Fonte oficial](https://platform.claude.com/docs/en/models/overview).

## Claude Opus 5.5

- Modalidade: API paga.
- ID direto: `claude-opus-5-5`.
- Uso sugerido: Revisão pontual de itens complexos e enunciados que continuem ambíguos.
- Custo: Mais caro que Sonnet na tabela consultada; uso seletivo.
- Limites: Eu começaria com Sonnet e só subiria para Opus se os testes do nosso banco justificarem.
- [Fonte oficial](https://platform.claude.com/docs/en/models/overview).

## Qwen 3.5 · 4B

- Modalidade: Local.
- ID direto: `qwen3.5:4b`.
- Uso sugerido: Começo local mais leve para dúvidas simples, resumos e classificação.
- Custo: Sem cobrança por token local; usa seu hardware, energia e armazenamento.
- Limites: Download aproximado de 3,3–4 GB; RAM/VRAM necessária é maior que o arquivo e cresce com o contexto. Não escolheria como único revisor de questões difíceis.
- [Fonte oficial](https://ollama.com/library/qwen3.5).

Instalação manual: `ollama pull qwen3.5:4b`.

## Qwen 3.5 · 9B

- Modalidade: Local.
- ID direto: `qwen3.5:9b`.
- Uso sugerido: Minha primeira opção local a testar, se o PC tiver memória suficiente.
- Custo: Local, sem API paga. Pode ficar lento em CPU.
- Limites: Download aproximado de 6,6–7,6 GB. Contexto, cache e o sistema exigem memória extra. Não confirmamos desempenho neste PC.
- [Fonte oficial](https://ollama.com/library/qwen3.5).

Instalação manual: `ollama pull qwen3.5:9b`.

## Gemma 4 · 12B

- Modalidade: Local.
- ID direto: `gemma4:12b`.
- Uso sugerido: Segundo modelo local para comparar explicações, código e raciocínio.
- Custo: Local; download aproximado de 7,7–8 GB, além de memória de execução.
- Limites: Teste o português e a fidelidade às referências nas mesmas questões usadas para avaliar Qwen. Um modelo local maior depende do hardware disponível.
- [Fonte oficial](https://ollama.com/library/gemma4).

Instalação manual: `ollama pull gemma4:12b`.

## Como escolher

Comece com um lote idêntico de 20 questões oficiais por candidato, escondendo o gabarito. Compare acerto, explicações, fidelidade às referências, JSON válido, latência e custo. Modelos que raciocinam podem consumir tokens de pensamento e demorar mais. Use contexto curto, lotes pequenos e confira a resposta de cada alternativa.

Para banco próprio, duas IAs concordarem não substitui revisão humana. Nenhum modelo é banca oficial. Questões geradas permanecem rascunhos até a revisão exigida pelo app. O app envia trechos de texto extraídos; capacidade multimodal anunciada pelo fornecedor não significa leitura visual automática dos PDFs neste fluxo.

Nemotron 3 Super não foi escolhido como opção gratuita: a página oficial consultada marca seu Free Endpoint como Deprecated. [Fonte](https://build.nvidia.com/nvidia/nemotron-3-super-120b-a12b).
