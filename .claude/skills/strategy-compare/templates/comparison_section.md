### Resultados

#### Tabla comparativa

| Metrica | Hybrid (Emb + Tabular) | Unified Text | Ganador |
|---------|:----------------------:|:------------:|:-------:|
| **Accuracy** | {{hybrid_accuracy}}% | {{unified_accuracy}}% | {{winner_accuracy}} |
| **F1 (weighted)** | {{hybrid_f1w}} | {{unified_f1w}} | {{winner_f1w}} |
| **F1 (macro)** | {{hybrid_f1m}} | {{unified_f1m}} | {{winner_f1m}} |
| **Precision** | {{hybrid_precision}} | {{unified_precision}} | {{winner_precision}} |
| **Recall** | {{hybrid_recall}} | {{unified_recall}} | {{winner_recall}} |
| **Dimensiones** | {{hybrid_dims}} | {{unified_dims}} | -- |

![Comparacion de estrategias](reports/figures/strategy_comparison_bar.png)

#### Confusion Matrices

![Confusion Matrices lado a lado](reports/figures/confusion_matrices_side_by_side.png)

**Ganador general**: {{overall_winner}} ({{delta_accuracy}} pp en accuracy).
