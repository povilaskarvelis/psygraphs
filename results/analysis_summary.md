# PsyGraphs Analysis Summary

**Analysis:** `results/full_analysis_with_semantic.json`  
**Conversations:** 9  

---

## Comparison Table

### Structural

| Disorder | LCC | LSC | L2 | L3 | Mod |
|----------|-----|-----|-----|-----|-----|
| Major Depressive Disorder | 1.000 | 1.000 | 0.069 | 0.338 | 0.311 |
| Bipolar Disorder - Manic Episode | 1.000 | 1.000 | 0.026 | 0.137 | 0.357 |
| Schizophrenia | 1.000 | 0.999 | 0.011 | 0.014 | 0.684 |

### Semantic

| Disorder | Clinical | Semantic | Ratio | Rels | Cent |
|----------|----------|----------|-------|------|------|
| Major Depressive Disorder | 11.3 | 2.7 | 0.812 | 11.3 | 0.0159 |
| Bipolar Disorder - Manic Episode | 13.0 | 4.3 | 0.753 | 7.3 | 0.0076 |
| Schizophrenia | 0.0 | 0.0 | 0.000 | 0.0 | 0.0000 |

---

## Interpretation

**Structural:** LCC = coherence (low in schizophrenia = fragmentation); LSC = strong connectivity/recurrence; L2/L3 = loop counts (high in mania = recursive speech); Mod = clustering. Schizophrenia: low LCC/Mod; Mania: high LSC/L2/L3; Depression: medium, restricted.

**Semantic:** Clinical ratio = symptom focus; Cent = entity centrality (high self/negative in depression).

### This run

- Highest **recurrence:** Major Depressive Disorder
- Highest **modularity:** Schizophrenia
- Highest **centrality:** Major Depressive Disorder

---

## Generated

- `disorder_metrics_summary.png`
- `analysis_summary.md`
