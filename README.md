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
- **Metrics**: Connectivity (LCC), recurrence (LSC, loops), fragmentation, density

**Theoretical basis**: Graph topology reflects cognitive organization. Disorders show distinct patterns:
- **Schizophrenia**: Fragmented (low LCC, disconnected components)
- **Mania**: Recursive (high LSC, many loops, high recurrence)
- **Depression**: Rigid (self-focused, restricted variability)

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
# - Interactive graphs: Open results/*_speech_graph.html in browser
# - Static graphs: View results/*_matplotlib.png and results/disorder_comparison*.png
# - Semantic graphs: Open http://localhost:7474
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
│   └── visualize.py     # Visualization (Pyvis, matplotlib)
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

### Step 1: Clone and Setup

```bash
git clone <repository-url>
cd psygraphs

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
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

The pipeline generates multiple visualization types to explore both structural and semantic dimensions of speech data.

### Structural Speech Graphs

**1. Interactive Network Graphs (Pyvis/HTML)**
- **Location**: `results/*_speech_graph.html`
- **Features**: Interactive drag, zoom, hover for node details
- **Generated**: Automatically during analysis
- **Examples**:
  - `depression_speech_graph.html` - Shows rigid, self-focused patterns
  - `mania_speech_graph.html` - Shows flight of ideas and high connectivity
  - `schizophrenia_speech_graph.html` - Shows fragmented, disconnected structure

**2. Static Network Visualizations (Matplotlib)**
- **Location**: `results/*_matplotlib.png`
- **Features**: Publication-quality static images with layouts optimized for different graph topologies
- **Examples**:
  - `depression_synthetic_001_matplotlib.png`
  - `mania_synthetic_001_matplotlib.png`
  - `schizophrenia_synthetic_001_matplotlib.png`

**3. Individual Speech Graph Snapshots**
- **Location**: `results/*_speech_graph.png`
- **Features**: Quick PNG exports of individual conversation graphs
- Generated for each conversation during analysis

### Comparative Visualizations

**4. Disorder Comparison Plots**
- **Location**: `results/disorder_comparison*.png`
- **Features**: Side-by-side metrics across disorders
- **What it shows**: 
  - Structural metrics (LCC, LSC, L2, L3, Modularity)
  - Semantic metrics (Clinical ratio, Entity counts, Relationships)
  - Clear differentiation between disorder signatures

**5. Metrics Summary**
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
# - Open HTML files in browser for interactive graphs
# - View PNG files for static snapshots
# - Open Neo4j browser for semantic graphs
```

---

## Key Metrics

### Structural Metrics

| Metric | Description | Disorder Signature |
|--------|-------------|-------------------|
| **LCC** (Largest Connected Component) | Global connectivity | Low in Schizophrenia (fragmentation) |
| **LSC** (Largest Strongly Connected Component) | Strong connectivity/recurrence | High in Mania (recursive speech) |
| **L2/L3 Loops** | 2-3 node cycles (ratios) | High in Mania (rapid topic cycling) |
| **Density** | Edge density | Varies by disorder |
| **Modularity** | Community structure | High in healthy, low in disordered |
| **ASP** | Average Shortest Path | Network efficiency measure |

**Note:** We use only standard metrics from Mota et al. (2012). For fragmentation assessment, use **LCC_ratio** and **LSC_ratio** directly (low values indicate fragmentation). For recurrence assessment, use **L2_ratio**, **L3_ratio**, and **LSC_ratio** directly (high values indicate recursive speech patterns).

### Semantic Metrics

| Metric | Description | Disorder Signature |
|--------|-------------|-------------------|
| **Clinical Ratio** | Clinical entities / Total entities | High in Depression (symptom-focused) |
| **Relationship Density** | Connections per entity | Varies by disorder |
| **Entity Diversity** | Unique entity types | Reflects speech content |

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

