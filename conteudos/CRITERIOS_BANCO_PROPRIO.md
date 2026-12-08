A revisão visual e automática usa agora a [rubrica Concurso TI v2](../docs/CRITERIOS_DE_QUALIDADE.md). Os princípios abaixo continuam como referência.

### Critérios do banco próprio oConcurso — Concurso TI v1

As questões geradas são identificadas como **Banco próprio · IA**, separadas de provas oficiais. Devem conter:

1. Enunciado autossuficiente, claro, pertinente ao conteúdo e com dados/códigos completos.
2. Cinco alternativas distintas, uma única correta e distratores plausíveis, sem pistas de tamanho ou linguagem.
3. Gabarito coerente, solução explicada e justificativa individual de A, B, C, D e E.
4. Dificuldade estimada **Fácil**, **Média** ou **Difícil**; pedidos mistos devem distribuir níveis. Não é dificuldade calibrada por uma banca.
5. Originalidade, rigor de concurso, referências reais quando usadas e ausência de apresentação como item oficial.
6. Revisão explícita do usuário antes de salvar, inclusive ambiguidade, correção técnica, gabarito, distratores e nível de dificuldade.

As validações automáticas conferem formato, quantidade, alternativas distintas, dificuldade declarada e presença das justificativas. Elas **não provam correção semântica, originalidade ou equivalência à qualidade de uma banca oficial**. A revisão continua necessária. Rascunhos inválidos não são incluídos; duplicatas exatas são ignoradas no importador do chat. Questões revisadas passam a aparecer nos filtros de origem e dificuldade e podem ser usadas em simulados.

Formato de importação de outra IA:

```json
[
  {
    "prompt": "Enunciado completo da questão",
    "options": {"A": "Alternativa A", "B": "Alternativa B", "C": "Alternativa C", "D": "Alternativa D", "E": "Alternativa E"},
    "answer": "A",
    "explanation": "Resolução e fundamento técnico",
    "difficulty": "Média",
    "rationale": {"A": "Por que é correta", "B": "Por que é incorreta", "C": "Por que é incorreta", "D": "Por que é incorreta", "E": "Por que é incorreta"}
  }
]
```

