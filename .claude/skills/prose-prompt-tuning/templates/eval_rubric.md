# Prose evaluation rubric

Score each generated paragraph 1–5 on:

| Criterion | 1 | 3 | 5 |
|-----------|---|---|---|
| Factuality | Invents fields not in source | Mostly faithful | All facts traceable to row |
| Completeness | < 50 % of input signals | Most signals | All signals present |
| Compression | Long, verbose | OK | ≤ 4 sentences, dense |
| Salary leakage | Mentions a number | -- | Never mentions a salary |
| Embedding-friendliness | Filler-heavy | OK | Noun-phrase rich, no opinions |

Aggregate = unweighted mean. Promote a variant only if aggregate ≥ baseline
AND downstream accuracy ≥ baseline − 0.5 pp.
