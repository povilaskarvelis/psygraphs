# PsyGraphs

A dual-graph analysis pipeline for mental health conversations, combining **structural speech graphs** (word-transition networks) with **semantic knowledge graphs** (entity-relationship extraction) to identify disorder-specific patterns.

## Purpose

Clinical interviews contain rich information at multiple levels:
- **Structural level**: How words connect and flow (thought organization, coherence, recurrence)
- **Semantic level**: What concepts are discussed (symptoms, triggers, treatments, relationships)

This project extracts both dimensions into complementary graph representations that can be:
- **Analyzed** to identify structural signatures of disorders (fragmentation, recursion, rigidity)
- **Queried** to find semantic patterns across patients or sessions
- **Visualized** to see both topology and content connections
- **Compared** across conditions, time points, or clinicians

The goal is to make clinical conversation data more accessible for research and analysis by capturing both *how* patients speak and *what* they discuss.

---

## Architecture

The pipeline uses a **dual-graph approach**:

### 1. Structural Speech Graphs
Word-to-word transition networks that capture the **topology** of speech:
- **Nodes**: Unique words (or lemmas)
- **Edges**: Sequential word transitions
- **Metrics**: Connectivity (LCC), recurrence (LSC, loops), fragmentation, density, modularity

**Theoretical basis**: Graph topology reflects cognitive organization. Disorders show distinct patterns:
- **Schizophrenia**: Fragmented (low L2/L3 loops, high modularity, thoughts don't return)
- **Mania**: Recursive (high L2/L3 loops, topics cycle back)
- **Depression**: Ruminative (very high L3 loops from circular negative thinking)

**Note on metrics**: For dialogue-based analysis, **L2/L3 loop ratios** and **Modularity** differentiate disorders better than LCC. LCC (Largest Connected Component) is most sensitive in free speech/monologue tasks where truly disconnected utterances can occur. In clinical interviews, the dialogue structure maintains sequential connectivity.

### 2. Semantic Knowledge Graphs
Entity-relationship networks that capture the **content** of speech:
- **Nodes**: Clinical entities (symptoms, criteria, treatments) + Semantic entities (people, places, topics)
- **Edges**: Relationships (HAS_SYMPTOM, TRIGGERS, OCCURS_WITH, etc.)
- **Storage**: Neo4j graph database

**Analysis**: Compare entity types, ratios, and relationship patterns across disorders.

### Pipeline Components

```
┌─────────────────────────────────────────────────────────────┐
│  Clinical Interview Transcript                               │
└───────────────┬─────────────────────────────────────────────┘
                │
                ├─────────────────────────────────────┐
                │                                     │
                ▼                                     ▼
    ┌───────────────────────┐          ┌───────────────────────┐
    │  STRUCTURAL GRAPH     │          │  SEMANTIC GRAPH        │
    │  (NetworkX)            │          │  (Neo4j + LLM)         │
    │                        │          │                        │
    │  • Word transitions    │          │  • Entity extraction  │
    │  • Topology metrics    │          │  • Relationship links  │
    │  • Connectivity        │          │  • Clinical content   │
    └───────────┬───────────┘          └───────────┬───────────┘
                │                                   │
                └───────────────┬───────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │  COMBINED ANALYSIS    │
                    │  • Compare metrics    │
                    │  • Disorder signatures│
                    │  • Visualization      │
                    └───────────────────────┘
```

---

## Quick Start

```bash
# 1. Make sure Neo4j and Ollama are running
docker start neo4j
ollama serve

# 2. Activate environment
source venv/bin/activate

# 3. Generate synthetic data for all disorders
python -m psygraphs generate --disorder depression --count 3
python -m psygraphs generate --disorder mania --count 3
python -m psygraphs generate --disorder schizophrenia --count 3

# 4. Analyze conversations (structural + semantic)
python -m psygraphs analyze --input data/synthetic/*.json --output results/full_analysis.json

# 5. Generate comparative visualizations
python -m psygraphs compare --input results/full_analysis.json

# 6. Explore visualizations
# - Speech graphs: View results/*_speech_graph.png
# - Comparison charts: View results/disorder_comparison.png and disorder_metrics_summary.png
# - Semantic graphs: Open http://localhost:7474 (Neo4j browser)
```

---

## Project Structure

```
psygraphs/
├── structural/          # Structural speech graph analysis
│   ├── speech_graph.py  # Build word-transition graphs
│   └── metrics.py       # Compute topology metrics
├── semantic/            # Semantic knowledge graph extraction
│   ├── extractor.py     # LLM-based entity extraction
│   └── neo4j_store.py  # Neo4j storage layer
├── synthetic/           # Synthetic data generation
│   ├── base.py          # Base generator
│   ├── schizophrenia.py # Fragmented speech patterns
│   ├── mania.py         # Recursive speech patterns
│   └── depression.py    # Rigid speech patterns
├── analysis/            # Combined analysis
│   ├── compare.py      # Compare disorders
│   └── visualize.py     # Visualization (matplotlib)
└── cli.py               # Command-line interface
```

---

## Setup Guide

### Prerequisites

| Tool | Purpose | Install |
|------|---------|---------|
| **Python 3.10+** | Runtime | `python3 --version` |
| **Docker** | Runs Neo4j | [Install Docker](https://docs.docker.com/get-docker/) |
| **Groq Account** | Free remote LLM (recommended) | [Sign up](https://console.groq.com) |
| **Ollama** (optional) | Local LLM | [Install Ollama](https://ollama.ai) |
| **scispaCy** (optional) | Biomedical NLP / UMLS entity linking | See setup below |

### Step 1: Clone and Setup

```bash
git clone <repository-url>
cd psygraphs

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Optional: Install spaCy model for lemmatization
python -m spacy download en_core_web_sm

# Optional: Install scispaCy for biomedical NLP / UMLS entity linking
pip install scispacy
pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.4/en_core_sci_md-0.5.4.tar.gz
```

### Step 2: Start Neo4j

```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 \
  -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password123 \
  neo4j:latest
```

### Step 3: Choose LLM Provider

**Option A: Groq (Recommended - Free, Powerful)**
- Get free API key: https://console.groq.com
- Supports **Llama 3.1 70B** (much more powerful than 8B)
- No installation needed, works remotely
- Free tier with generous limits

**Option B: Ollama (Local)**
```bash
ollama serve
ollama pull llama3.1:8b  # Or llama3.2
```

### Step 4: Configure

Create `.env` file:

**For Groq (recommended):**
```bash
# Groq - Free, powerful Llama 3.1 70B
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.1-70b-versatile

# Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password123
```

**For Ollama (local):**
```bash
# Ollama (local)
OLLAMA_URL=http://localhost:11434/api/generate
OLLAMA_MODEL=llama3.1:8b

# Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password123
```

**Note:** If `GROQ_API_KEY` is set, Groq will be used automatically. Otherwise, it falls back to Ollama.

---

## CLI Commands

### Generate Synthetic Data

```bash
# Generate conversations for a disorder
python -m psygraphs generate --disorder depression --count 3

# Available disorders: schizophrenia, mania, depression
# Output location: data/synthetic/<disorder>_synthetic.json
```

**What it generates:**
- Realistic interview transcripts with disorder-specific speech patterns
- Depression: Rigid structure, self-focused content, hopelessness
- Mania: Flight of ideas, rapid topic changes, grandiosity  
- Schizophrenia: Fragmented speech, loose associations, derailment

### Analyze Conversations

```bash
# Full analysis (structural + semantic)
python -m psygraphs analyze --input data/synthetic/schizophrenia_synthetic.json

# Structural only (faster, no LLM needed)
python -m psygraphs analyze --input data/synthetic/schizophrenia_synthetic.json --structural-only

# Output to specific file
python -m psygraphs analyze --input data/synthetic/*.json --output results/my_analysis.json
```

### Compare Disorders

```bash
# Generate comparison visualizations from analysis results
python -m psygraphs compare --input results/full_analysis.json

# This creates:
# - disorder_comparison.png: Side-by-side metric comparisons
# - disorder_metrics_summary.png: Comprehensive metrics overview
# - Console output with statistical summaries
```

### Structural Analysis Only

```bash
# Analyze a single text file
python -m psygraphs structural --file transcript.txt

# Or provide text directly
python -m psygraphs structural --text "Patient says..."
```

---

## Visualization

The pipeline generates visualization types to explore both structural and semantic dimensions of speech data.

### Structural Speech Graphs

**Speech Graph Visualizations**
- **Location**: `results/*_speech_graph.png`
- **Features**: Clear 2D network visualizations showing word-transition networks with node sizes and colors indicating word frequency and connectivity
- **Generated**: During analysis via `psygraphs visualize` command
- **Examples**:
  - `depression_synthetic_001_speech_graph.png` - Shows rigid, self-focused patterns
  - `mania_synthetic_001_speech_graph.png` - Shows flight of ideas and high connectivity
  - `schizophrenia_synthetic_001_speech_graph.png` - Shows fragmented, disconnected structure

### Comparative Visualizations

**Disorder Comparison Plots**
- **Location**: `results/disorder_comparison*.png`
- **Features**: Side-by-side metrics across disorders
- **What it shows**: 
  - Structural metrics (LCC, LSC, L2, L3, Modularity)
  - Semantic metrics (Clinical ratio, Entity counts, Relationships)
  - Clear differentiation between disorder signatures

**Metrics Summary**
- **Location**: `results/disorder_metrics_summary.png`
- **Features**: Comprehensive heatmap or summary visualization
- **What it shows**: All key metrics at a glance across all analyzed conversations

### Semantic Knowledge Graphs

**Neo4j Browser (Interactive):**
1. Open http://localhost:7474
2. Run Cypher queries to explore semantic graphs:

```cypher
# View all episodes and entities
MATCH (n)-[r]->(m) RETURN n, r, m

# View specific conversation's semantic graph
MATCH (e:Episode {name: 'schizophrenia_synthetic_001'})-[:MENTIONS]->(n)
OPTIONAL MATCH (n)-[r]->(m)
RETURN e, n, r, m

# Compare clinical content across disorders
MATCH (e:Episode)-[:MENTIONS]->(c:Clinical)
WHERE e.diagnosis IN ['Schizophrenia', 'Major Depressive Disorder', 'Bipolar Disorder - Manic Episode']
RETURN e.diagnosis, c.entity_name, count(*) as mentions
ORDER BY e.diagnosis, mentions DESC

# Find symptom co-occurrences
MATCH (s1:Clinical)-[:OCCURS_WITH]->(s2:Clinical)
RETURN s1.entity_name, s2.entity_name, count(*) as co_occurrence
ORDER BY co_occurrence DESC
```

### Visualization Workflow

```bash
# 1. Generate synthetic data
python -m psygraphs generate --disorder depression --count 3
python -m psygraphs generate --disorder mania --count 3
python -m psygraphs generate --disorder schizophrenia --count 3

# 2. Run full analysis (creates structural visualizations)
python -m psygraphs analyze --input data/synthetic/*.json --output results/full_analysis.json

# 3. Generate comparison visualizations
python -m psygraphs compare --input results/full_analysis.json

# 4. Explore results
# - View PNG files for speech graph visualizations
# - Open Neo4j browser for semantic graphs
```

---

## Key Metrics

### Structural Metrics

| Metric | Description | Best For | Disorder Signature |
|--------|-------------|----------|-------------------|
| **L3 Loops** | 3-node cycles (ratio) | **Dialogue** | **High in Depression** (rumination), Low in Schizophrenia |
| **L2 Loops** | 2-node cycles (ratio) | **Dialogue** | Higher in Depression, Low in Schizophrenia |
| **Modularity** | Community structure | **Dialogue** | **High in Schizophrenia** (disconnected thought clusters) |
| **LCC** (Largest Connected Component) | Global connectivity | **Monologue** | Low in Schizophrenia (fragmentation) |
| **LSC** (Largest Strongly Connected Component) | Strong connectivity | Both | High in Mania (recursive speech) |
| **Density** | Edge density | Both | Varies by disorder |

**Important findings from our analysis:**

| Disorder | L3 Ratio | Modularity | Interpretation |
|----------|----------|------------|----------------|
| **Depression** | 0.338 (highest) | 0.312 (lowest) | Circular rumination on negative themes |
| **Mania** | 0.138 (medium) | 0.358 (medium) | Topics cycle back but with forward momentum |
| **Schizophrenia** | 0.014 (lowest) | 0.686 (highest) | Thoughts don't return; disconnected clusters |

**Note on LCC**: In dialogue-based analysis, LCC often remains high (~1.0) because the interview structure maintains sequential word flow. **L2/L3 loop ratios** and **Modularity** are more discriminating for clinical interviews. LCC is most sensitive in free speech tasks (dream narratives, picture descriptions) where truly disconnected utterances can occur.

### Z-Score Normalization

Metrics are compared against **null model random graphs** (Erdős-Rényi) with the same number of nodes and edges. This determines if observed values are statistically meaningful vs what you'd expect by chance.

```
Z = (observed - mean_random) / std_random
```

| Z-Score | Interpretation |
|---------|----------------|
| \|Z\| > 2 | Significantly different from random (p < 0.05) |
| \|Z\| > 3 | Highly significant (p < 0.003) |

**Clinical interpretation of z-scores:**
- **LCC z < -2**: Significant fragmentation (schizophrenia marker)
- **L2/L3 z > 2**: Significant recurrence/rumination (mania/depression marker)
- **Modularity z > 2**: Significant clustering (healthy organization)

```python
from psygraphs.structural import build_speech_graph, compute_normalized_metrics

G = build_speech_graph(patient_text)
norm = compute_normalized_metrics(G, n_permutations=100)

print(f"LCC z-score: {norm.lcc_z.z_score:.2f}")  # < -2 = fragmented
print(f"L3 z-score: {norm.l3_z.z_score:.2f}")   # > 2 = recursive
```

### Semantic Metrics

Standard metrics for characterizing semantic knowledge graphs (from literature):

| Metric | Description | Clinical Interpretation |
|--------|-------------|------------------------|
| **Semantic Variability** | Entity type diversity (category_entropy) | **Low in Depression** (fixation on limited themes) |
| **Closeness Centrality** | How central are self/negative nodes | **High self/negative in Depression** (network collapses around suffering) |
| **Modularity** | Strength of semantic clusters | **Low in Depression/Anxiety** (rumination blurs distinctions) |
| **Small-Worldness** | Clustering / ASP ratio | **Altered in Depression** (inefficient semantic search); Loss in Alzheimer's |
| **PageRank** | Node importance by link structure | High PageRank = central symptoms |
| **Clinical Ratio** | Clinical entities / Total entities | High in Depression (symptom-focused) |

**Usage:**
```python
from psygraphs.semantic import compute_semantic_metrics

metrics = compute_semantic_metrics(extraction)
print(f"Small-worldness: {metrics.small_worldness}")  # > 1 = small-world
print(f"Closeness self: {metrics.closeness_self}")    # High in depression
print(f"Top PageRank nodes: {metrics.pagerank_top_nodes}")
```

---

## Methodological Notes

### Dialogue vs Monologue Analysis

The structural speech graph methodology (Mota et al., 2012) was originally developed for **free speech tasks** (dream narratives, picture descriptions). When applying to **clinical dialogue**:

1. **Patient speech is extracted** - Clinician turns are filtered out
2. **Sequential flow is preserved** - Patient responses maintain word-to-word transitions
3. **Interview structure affects metrics** - Q&A format segments speech naturally

**Implications:**
- **LCC** remains high in dialogue (sequential connectivity maintained)
- **L2/L3 loops** capture whether thoughts return (rumination vs tangentiality)
- **Modularity** captures thought clustering/fragmentation
- **Response length matters** - Longer responses reveal more patterns

### Stopwords and Preprocessing

Following standard practice (Mota et al.):
- **Stopwords are KEPT** (part of natural speech flow)
- **Interjections retained** (um, uh signal cognitive loading)
- **Lemmatization optional** (increases connectivity)

Use `--remove-stopwords` flag if analyzing content words only.

---

## Troubleshooting

### Neo4j won't connect
```bash
docker ps          # Check if running
docker start neo4j # Start if stopped
```

### Ollama errors
```bash
ollama serve       # Make sure it's running
ollama list        # Check available models
```

### Clear Neo4j database
```bash
python -c "
from neo4j import GraphDatabase
driver = GraphDatabase.driver('bolt://localhost:7687', auth=('neo4j', 'password123'))
with driver.session() as s: s.run('MATCH (n) DETACH DELETE n')
driver.close()
print('Cleared!')
"
```

---

