# PsyGraphs Analysis Summary

**Analysis:** `results/full_analysis_with_semantic.json`  
**Conversations:** 9  

---

## Comparison Table

### Structural

| Disorder | LCC | LSC | L2 | L3 | Mod |
|----------|-----|-----|-----|-----|-----|
| Major Depressive Disorder | 1.000 | 1.000 | 0.069 | 0.338 | 0.310 |
| Bipolar Disorder - Manic Episode | 1.000 | 1.000 | 0.026 | 0.137 | 0.362 |
| Schizophrenia | 1.000 | 0.999 | 0.011 | 0.014 | 0.685 |

### Semantic

| Disorder | Clinical | Semantic | Ratio | Rels | Cent |
|----------|----------|----------|-------|------|------|
| Major Depressive Disorder | 8.3 | 3.0 | 0.735 | 6.0 | 0.0967 |
| Bipolar Disorder - Manic Episode | 8.7 | 2.7 | 0.765 | 6.7 | 0.1368 |
| Schizophrenia | 11.3 | 3.0 | 0.784 | 7.0 | 0.1064 |

---

## Interpretation

**Structural:** LCC = coherence (low in schizophrenia = fragmentation); LSC = strong connectivity/recurrence; L2/L3 = loop counts (high in mania = recursive speech); Mod = clustering. Schizophrenia: low LCC/Mod; Mania: high LSC/L2/L3; Depression: medium, restricted.

**Semantic:** Entity counts and ratios from LLM extraction. Clinical ratio = symptom focus (high in depression); Category entropy = diversity of entity types (low = narrow focus). Note: Graph-theoretic metrics (clustering, modularity) are not meaningful for interview data as it naturally forms hub-and-spoke structures.

### This run

- Highest **recurrence:** Major Depressive Disorder
- Highest **modularity:** Schizophrenia
- Highest **centrality:** Bipolar Disorder - Manic Episode

---

## Generated

- `disorder_metrics_summary.png`
- `analysis_summary.md`
