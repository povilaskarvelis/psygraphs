# PsyGraphs Analysis Summary

**Analysis:** `results/full_synthetic_analysis.json`  
**Conversations:** 9  

---

## Comparison Table

### Structural

| Disorder | LCC | LSC | L2 | L3 | Mod |
|----------|-----|-----|-----|-----|-----|
| Schizophrenia | 1.000 | 0.997 | 0.018 | 0.051 | 0.557 |
| Bipolar Disorder - Manic Episode | 1.000 | 0.995 | 0.007 | 0.023 | 0.560 |
| Major Depressive Disorder | 1.000 | 0.994 | 0.041 | 0.094 | 0.437 |

### Semantic

| Disorder | Clinical | Semantic | Ratio | Rels | Cent |
|----------|----------|----------|-------|------|------|
| Schizophrenia | 11.7 | 4.3 | 0.729 | 10.7 | 0.2712 |
| Bipolar Disorder - Manic Episode | 11.0 | 8.7 | 0.560 | 10.7 | 0.1464 |
| Major Depressive Disorder | 8.7 | 4.3 | 0.450 | 7.3 | 0.0976 |

---

## Interpretation

**Structural:** LCC = coherence (low in schizophrenia = fragmentation); LSC = strong connectivity/recurrence; L2/L3 = loop counts (high in mania = recursive speech); Mod = clustering. Schizophrenia: low LCC/Mod; Mania: high LSC/L2/L3; Depression: medium, restricted.

**Semantic:** Clinical ratio = symptom focus; Cent = entity centrality (high self/negative in depression).

### This run

- Highest **recurrence:** Schizophrenia
- Highest **modularity:** Bipolar Disorder - Manic Episode
- Highest **centrality:** Schizophrenia

---

## Generated

- `disorder_metrics_summary.png`
- `analysis_summary.md`
