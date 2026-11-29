`solution_report` monta a saída do comando `simplex` (veja `simplex.main`)
para um problema lido de um arquivo TOML (`simplex.problem.Problem.from_toml`):

- um título com o nome do arquivo e a regra anticiclagem
  (`simplex.solver.PivotingRule`);
- o problema como escrito no papel (`str(problem)`);
- o status (`STATUS_LABELS`), em verde se a solução é ótima e em vermelho
  se não é. Num problema ilimitado, diz se o valor ótimo é $-\infty$
  (min) ou $+\infty$ (max);
- com solução ótima, uma tabela com o valor $x_j^*$ de cada variável
  original;
- uma tabela com o valor ótimo $c^\top x^*$, o número de iterações da
  Fase 2 e a duração da solução (Fases 1 e 2, formatada por
  `simplex.display.format_duration`).

Por exemplo, para `examples/pequeno.toml`:

```text
───────────────────────── pequeno.toml · regra: bland ──────────────────────────
max   3 x1 + 2 x2
s.a.    x1 +   x2 <= 4
        x1 + 3 x2 <= 6
        x1        >= 1
      x1, x2 >= 0

Status: solução ótima (optimal)
┏━━━━━━━━━━┳━━━━━━━━┓
┃ Variável ┃  Valor ┃
┡━━━━━━━━━━╇━━━━━━━━┩
│ x1       │ 4,0000 │
│ x2       │ 0,0000 │
└──────────┴────────┘
┏━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━┓
┃ Valor ótimo ┃ Iterações (Fase 2) ┃ Simplex ┃
┡━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━┩
│     12,0000 │                  2 │  1,6 ms │
└─────────────┴────────────────────┴─────────┘
```

Os números seguem o padrão brasileiro (`simplex.display.format_br`), com
4 casas decimais.
