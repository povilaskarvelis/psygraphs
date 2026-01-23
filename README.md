# PsyGraphs

Dual-graph analysis pipeline for mental health conversations, combining **structural speech graphs** (word-transition networks) with **semantic entity extraction** to identify disorder-specific patterns.

## What It Does

- **Structural analysis**: Builds word-transition graphs to measure thought organization, coherence, and recurrence
- **Semantic analysis**: Extracts clinical entities (symptoms, treatments) and relationships using LLMs
- **Comparison**: Compares metrics across disorders to identify signatures

---

## Setup

### Prerequisites

- Python 3.10+
- Docker (for Neo4j)
- Groq API key (free) OR Ollama (local)

### Installation

```bash
git clone <repository-url>
cd psygraphs

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Optional: spaCy model for lemmatization
python -m spacy download en_core_web_sm
```

### Start Neo4j

```bash
docker run -d --name neo4j -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password123 neo4j:latest
```

### Configure LLM Provider

Create `.env`:

```bash
# Option 1: Groq (recommended - free, powerful 70B model)
GROQ_API_KEY=your_key_here
GROQ_MODEL=llama-3.3-70b-versatile

# Option 2: Ollama (local)
# OLLAMA_URL=http://localhost:11434/api/generate
# OLLAMA_MODEL=llama3.1:8b

# Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password123
```

**Note:** If Groq fails (rate limits), the system automatically falls back to Ollama.

---

## Usage

```bash
# Generate synthetic conversations
python -m psygraphs generate --disorder depression --count 3
python -m psygraphs generate --disorder mania --count 3
python -m psygraphs generate --disorder schizophrenia --count 3

# Analyze (structural + semantic)
python -m psygraphs analyze --input data/synthetic/*.json --output results/analysis.json

# Structural only (faster, no LLM)
python -m psygraphs analyze --input data/synthetic/*.json --structural-only

# Visualize comparison
python -m psygraphs visualize --analysis results/analysis.json --output-dir results/
```

---

## Metrics

### Structural Speech Graph Metrics

| Metric | Description | Disorder Signature |
|--------|-------------|-------------------|
| **LCC** | Largest Connected Component (coherence) | Low in schizophrenia (fragmentation) |
| **LSC** | Largest Strongly Connected Component | High in mania (recursive speech) |
| **L2/L3** | 2/3-node loops (recurrence ratios) | High in depression (rumination), Low in schizophrenia |
| **Modularity** | Community structure | High in schizophrenia (disconnected thought clusters) |

**Theoretical basis**: Disorders show distinct graph topologies:
- **Schizophrenia**: Fragmented, low loops, high modularity (thoughts don't return)
- **Mania**: Recursive, high loops (flight of ideas with return)
- **Depression**: Ruminative, high L3 loops (circular negative thinking)

### Z-Score Normalization

Metrics are compared against null model random graphs (Erdős-Rényi) to determine statistical significance:

```
Z = (observed - mean_random) / std_random
```

- |Z| > 2: Significantly different from random (p < 0.05)
- |Z| > 3: Highly significant (p < 0.003)

### Semantic Entity Metrics

| Metric | Description |
|--------|-------------|
| **Clinical Entities** | Count of symptoms, criteria, treatments extracted |
| **Semantic Entities** | Count of people, places, topics |
| **Clinical Ratio** | Clinical / Total entities (symptom focus) |
| **Category Entropy** | Diversity of entity types |
| **Relationships** | Count of extracted relationships |

**Note**: Graph-theoretic metrics (clustering, modularity, small-worldness) are not meaningful for interview-extracted KGs because the data naturally forms hub-and-spoke structures (patient reports symptoms, not symptom-to-symptom relationships).

---

## Project Structure

```
psygraphs/
├── structural/          # Speech graph analysis
│   ├── speech_graph.py  # Build word-transition graphs
│   └── metrics.py       # Topology metrics + z-scores
├── semantic/            # Entity extraction
│   ├── extractor.py     # LLM-based extraction
│   └── neo4j_store.py   # Neo4j storage
├── synthetic/           # Data generation
│   ├── depression.py    # Rigid speech patterns
│   ├── mania.py         # Recursive patterns
│   └── schizophrenia.py # Fragmented patterns
├── analysis/            # Combined analysis
│   ├── compare.py       # Disorder comparison
│   └── visualize.py     # Matplotlib charts
└── cli.py               # Command-line interface
```

---

## Example Visualizations

### Structural Speech Graph

Example word-transition network visualization:

![Structural Graph](images/structural_example.png)

### Semantic Knowledge Graph

Entity-relationship network in Neo4j:

![Semantic Graph](images/semantic_example.png)

### Metrics Summary

Comparison of structural and semantic metrics across disorders:

![Metrics Summary](images/metrics_summary_example.png)

---

## Troubleshooting

```bash
# Neo4j not connecting
docker ps && docker start neo4j

# Check Ollama
ollama serve && ollama list

# Clear Neo4j database
python -c "from neo4j import GraphDatabase; d=GraphDatabase.driver('bolt://localhost:7687',auth=('neo4j','password123')); d.session().run('MATCH (n) DETACH DELETE n'); print('Cleared')"
```

