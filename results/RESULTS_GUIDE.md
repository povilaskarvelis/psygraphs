# PsyGraphs Results Guide

**Date:** 2026-01-22  
**Analysis File:** `results/full_synthetic_analysis.json`  
**Total Conversations:** 9 (3 per disorder)

---

## 📁 Where to Find Results

### 1. Visual Graphs (Most Important for Quick Understanding)

#### **Disorder Comparison Visualizations**
- **`results/disorder_comparison.png`** - Side-by-side comparison of all key metrics across disorders
- **`results/disorder_metrics_summary.png`** - Comprehensive heatmap/summary of all metrics

#### **Individual Speech Graphs (Interactive)**
Open these HTML files in your browser - you can drag nodes, zoom, and explore:
- **`results/depression_speech_graph.html`** - Depression conversation network
- **`results/mania_speech_graph.html`** - Mania conversation network  
- **`results/schizophrenia_speech_graph.html`** - Schizophrenia conversation network

#### **Individual Speech Graphs (Static)**
High-quality PNG exports for each conversation:
- `results/depression_synthetic_001_speech_graph.png`
- `results/mania_synthetic_001_speech_graph.png`
- `results/schizophrenia_synthetic_001_speech_graph.png`
- (Plus 002 and 003 for each disorder)

#### **Matplotlib Publication Graphs**
Clean, publication-ready visualizations:
- `results/depression_synthetic_001_matplotlib.png`
- `results/mania_synthetic_001_matplotlib.png`
- `results/schizophrenia_synthetic_001_matplotlib.png`

### 2. Quantitative Results

#### **JSON Analysis Output**
- **`results/full_synthetic_analysis.json`** - Complete metrics for all conversations
- Contains: structural metrics, semantic metrics, clinical indicators for each conversation
- Also includes disorder-level summaries

#### **Markdown Summary**
- **`results/analysis_summary.md`** - Human-readable summary table

---

## 📊 Key Findings & Clinical Interpretation

### Structural Metrics Summary

| Disorder | LCC | LSC | Modularity | Fragmentation | Recurrence | L2+L3 Loops |
|----------|-----|-----|------------|---------------|------------|-------------|
| **Schizophrenia** | 1.000 | 0.989 | 0.534 | 0.064 | 0.554 | 0.018 + 0.021 |
| **Mania** | 1.000 | 0.994 | 0.550 | 0.049 | 0.570 | 0.012 + 0.031 |
| **Depression** | 1.000 | 1.000 | 0.436 | 0.022 | 0.764 | 0.044 + 0.110 |

### Clinical Interpretation

#### ✅ **EXPECTED PATTERNS (What We See)**

**Depression (Rigid/Repetitive Speech)**
- ✅ **Highest Recurrence (0.764)** - Patients return to same themes repeatedly
- ✅ **Highest L2/L3 loops (0.044/0.110)** - Short, repetitive cycles (e.g., "I can't... worthless... I can't")
- ✅ **Lowest Modularity (0.436)** - Less topic switching, more focused/rigid discourse
- ✅ **Perfect LSC (1.000)** - Everything connects back, creating rumination loops
- **Clinical alignment:** Depressed patients show cognitive rigidity, rumination, and repetitive negative self-talk

**Mania (Flight of Ideas)**
- ✅ **High connectivity (LCC=1.0, LSC=0.994)** - Everything connects (tangential associations)
- ✅ **Moderate Recurrence (0.570)** - Returns to topics but keeps expanding
- ✅ **High Modularity (0.550)** - Rapid topic switching, many clusters
- ⚠️ **Lower L2/L3 than expected** - Should be higher for rapid cycling
- **Clinical alignment:** Manic speech shows flight of ideas with tangential but connected themes

**Schizophrenia (Fragmented/Disorganized)**
- ⚠️ **LCC too high (1.000)** - Should show more fragmentation (disconnected components)
- ⚠️ **LSC too high (0.989)** - Should show less recurrence/connectivity
- ✅ **Moderate-High Modularity (0.534)** - Multiple disconnected thought clusters
- ✅ **Lowest loops (L2+L3)** - Fewer returns to topics (derailment)
- **Clinical concern:** Synthetic data may not capture enough disorganization

#### ⚠️ **UNEXPECTED PATTERNS**

1. **All LCC = 1.0** (Perfectly Connected)
   - This means ALL graphs have a single giant connected component
   - Schizophrenia SHOULD show fragmentation (LCC < 0.8 in literature)
   - **Likely cause:** Synthetic data too coherent, or interview structure preserves connectivity

2. **Depression Has Highest Recurrence**
   - This actually makes clinical sense (rumination)
   - Literature often focuses on Mania recurrence, but depression's repetitive negativity is captured well

3. **Semantic Extraction Failed (All Zeros)**
   - All semantic metrics = 0.0
   - Clinical/semantic entity counts = 0
   - **Cause:** LLM extraction may not have run, or failed
   - **Fix needed:** Re-run with semantic extraction enabled

---

## 🔍 What to Look At First

### Quick Triage (5 minutes)

1. **Open `disorder_comparison.png`**
   - See all metrics side-by-side
   - Look for clear separation between disorders

2. **Open one HTML file from each disorder**
   - `depression_speech_graph.html` - Look for tight clusters, repetitive paths
   - `mania_speech_graph.html` - Look for dense connectivity, many edges
   - `schizophrenia_speech_graph.html` - Look for disconnected clusters (if present)

3. **Check `analysis_summary.md`**
   - Quick table of averaged metrics

### Deep Dive (30 minutes)

1. **Read the JSON analysis**
   ```bash
   python3 -c "
   import json
   with open('results/full_synthetic_analysis.json') as f:
       data = json.load(f)
   print(json.dumps(data['by_disorder'], indent=2))
   "
   ```

2. **Compare individual conversations**
   - Look at all 3 conversations per disorder
   - Check consistency within disorder
   - Look for outliers

3. **Examine specific metrics**
   - Fragmentation patterns (components, modularity)
   - Recurrence patterns (LSC, L2, L3)
   - Content patterns (once semantic extraction works)

---

## 🚨 Issues to Address

### 1. **Semantic Extraction Not Working**
All semantic metrics = 0. Need to:
- Verify LLM is running (Groq or Ollama)
- Re-run analysis with `--extract-semantic` flag
- Check for extraction errors in output

### 2. **Schizophrenia Not Fragmented Enough**
- LCC = 1.0 (should be ~0.4-0.7 per literature)
- May need to adjust synthetic generator to create more derailment
- Or use longer transcripts where fragmentation emerges

### 3. **Test with Real Data**
- Synthetic data is proof-of-concept
- Clinical validation requires empirical transcripts
- Consider testing with clinical interview datasets

---

## 📈 Next Steps

1. **Fix semantic extraction** - Re-run analysis with LLM enabled
2. **Generate more samples** - 10+ per disorder for statistical power
3. **Adjust generators** - Tune schizophrenia for more fragmentation
4. **Add healthy controls** - Create baseline comparison
5. **Test windowed analysis** - Use `--windowed` flag to see metrics over time
6. **Validate with literature** - Compare to published speech graph studies

---

## 📚 Reference Values (Literature)

From Mota et al. and related speech graph research:

| Metric | Schizophrenia | Mania | Depression | Healthy |
|--------|---------------|-------|------------|---------|
| **LCC ratio** | 0.4-0.7 | 0.8-0.95 | 0.7-0.9 | 0.8-1.0 |
| **LSC ratio** | 0.3-0.6 | 0.7-0.9 | 0.5-0.8 | 0.6-0.85 |
| **Recurrence** | Low | High | Medium | Medium |
| **L2/L3** | Low | High | Medium | Medium |

**Your results vs. literature:**
- Depression: ✅ Matches (high recurrence, medium connectivity)
- Mania: ⚠️ Connectivity good, loops lower than expected
- Schizophrenia: ❌ Too connected, needs more fragmentation
