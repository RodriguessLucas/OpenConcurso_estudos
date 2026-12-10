# Feedback das alternativas — 0.3.2

Correção visual no banco, estudo por conteúdo, resultado de simulado e prévia do banco próprio.

- Antes de conferir, seleção azul/neutra, sem indicar gabarito. Simulado ativo não revela resposta.
- Após conferir: escolha errada vermelha e gabarito verde; escolha correta verde, sem vermelho.
- Rótulos textuais e símbolos distinguem os estados sem depender apenas das cores.
- Em branco: mostra somente o gabarito correto, sem inventar uma resposta escolhida.
- Limpar questão remove a correção visual e preserva o histórico de tentativas.
- Alternativas de imagem mantêm seus arquivos e recebem o mesmo feedback no cartão.
- O resumo do resultado errado também é vermelho, inclusive no tema escuro.

Sem migração ou mudança de questões, respostas e pontuação. Estados são calculados para exibição; dados pessoais e chaves ficam fora do Git. Branch codex/feedback-alternativas.

Validação: regressão em DOM para todas as condições acima; suíte de interface e 144 testes Python passaram. Docker isolado e navegador conferiram erro/acerto/branco nos temas claro/escuro. Captura usa somente dados sintéticos.
