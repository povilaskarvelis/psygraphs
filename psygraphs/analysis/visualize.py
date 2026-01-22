"""
Visualization Module for PsyGraphs

Provides visualization for:
- Structural speech graphs (word-transition networks)
- Semantic knowledge graphs (via Neo4j)
- Metrics summary charts and summary reports with interpretation
"""

import os
from pathlib import Path
from typing import Optional, Any

import networkx as nx

# Make matplotlib optional
try:
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    plt = None

from psygraphs.structural.speech_graph import build_speech_graph, build_patient_speech_graph
from psygraphs.structural.metrics import compute_structural_metrics


def visualize_speech_graph(
    text: str,
    title: str = "Speech Graph",
    output_path: Optional[str] = None,
    exclude_clinician: bool = True,
    figsize: tuple = (14, 10),
    node_size_base: int = 300,
    show_weights: bool = False,
    layout: str = "spring",
) -> Optional[nx.DiGraph]:
    """
    Visualize a structural speech graph from text.
    
    Requires matplotlib to be installed.
    
    Args:
        text: Transcript text
        title: Plot title
        output_path: Save to file if provided
        exclude_clinician: Exclude clinician speech
        figsize: Figure size
        node_size_base: Base size for nodes
        show_weights: Show edge weights
        layout: Layout algorithm (spring, kamada_kawai, circular)
        
    Returns:
        The NetworkX DiGraph
    """
    if not MATPLOTLIB_AVAILABLE:
        print("matplotlib not installed. Install with: pip install matplotlib")
        print("Returning graph without visualization.")
        if exclude_clinician:
            return build_patient_speech_graph(text)
        return build_speech_graph(text)
    # Build graph
    if exclude_clinician:
        G = build_patient_speech_graph(text)
    else:
        G = build_speech_graph(text)
    
    # Compute metrics for annotation
    metrics = compute_structural_metrics(G)
    
    # Create figure
    fig, ax = plt.subplots(1, 1, figsize=figsize)
    
    # Choose layout
    if layout == "spring":
        pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
    elif layout == "kamada_kawai":
        pos = nx.kamada_kawai_layout(G)
    elif layout == "circular":
        pos = nx.circular_layout(G)
    else:
        pos = nx.spring_layout(G, seed=42)
    
    # Node sizes based on degree
    degrees = dict(G.degree())
    node_sizes = [node_size_base + degrees[node] * 100 for node in G.nodes()]
    
    # Color nodes by in-degree (more connections = darker)
    in_degrees = dict(G.in_degree())
    max_in = max(in_degrees.values()) if in_degrees else 1
    node_colors = [plt.cm.Blues(0.3 + 0.7 * in_degrees[n] / max_in) for n in G.nodes()]
    
    # Draw nodes
    nx.draw_networkx_nodes(
        G, pos, ax=ax,
        node_size=node_sizes,
        node_color=node_colors,
        edgecolors='black',
        linewidths=0.5,
    )
    
    # Draw edges with arrows
    nx.draw_networkx_edges(
        G, pos, ax=ax,
        edge_color='gray',
        arrows=True,
        arrowsize=10,
        alpha=0.6,
        connectionstyle="arc3,rad=0.1",
    )
    
    # Draw labels
    nx.draw_networkx_labels(
        G, pos, ax=ax,
        font_size=8,
        font_weight='bold',
    )
    
    # Add edge weights if requested
    if show_weights:
        edge_labels = nx.get_edge_attributes(G, 'weight')
        nx.draw_networkx_edge_labels(G, pos, edge_labels, font_size=6)
    
    # Add metrics annotation
    metrics_text = f"""Structural Metrics:
Words: {metrics.word_count}
Nodes: {metrics.nodes}
Edges: {metrics.edges}
LCC: {metrics.lcc} ({metrics.lcc_ratio:.1%})
LSC: {metrics.lsc} ({metrics.lsc_ratio:.1%})
L2/L3: {metrics.l2} / {metrics.l3} (ratios: {metrics.l2_ratio:.3f} / {metrics.l3_ratio:.3f})
Modularity: {metrics.modularity:.4f}
Density: {metrics.density:.4f}"""
    
    ax.text(
        0.02, 0.98, metrics_text,
        transform=ax.transAxes,
        fontsize=9,
        verticalalignment='top',
        fontfamily='monospace',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8),
    )
    
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.axis('off')
    
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"Saved to: {output_path}")
    
    plt.close(fig)  # Close figure to free memory
    return G


def visualize_comparison(
    conversations: list[dict],
    output_path: Optional[str] = None,
    figsize: tuple = (16, 12),
):
    """
    Visualize multiple speech graphs side by side for comparison.
    
    Args:
        conversations: List of conversation dicts with 'name', 'content', 'diagnosis'
        output_path: Save to file if provided
        figsize: Figure size
    """
    if not MATPLOTLIB_AVAILABLE:
        print("matplotlib not installed. Install with: pip install matplotlib")
        return
    
    n = len(conversations)
    cols = min(3, n)
    rows = (n + cols - 1) // cols
    
    fig, axes = plt.subplots(rows, cols, figsize=figsize)
    
    # Helper to get axis at index i
    def get_axis(i):
        if n == 1:
            return axes
        elif rows == 1:
            return axes[i] if hasattr(axes, '__getitem__') else axes
        else:
            row, col = i // cols, i % cols
            return axes[row, col]
    
    for i, conv in enumerate(conversations):
        ax = get_axis(i)
        
        # Build graph
        G = build_patient_speech_graph(conv.get('content', ''))
        metrics = compute_structural_metrics(G)
        
        # Layout
        pos = nx.spring_layout(G, k=2, iterations=30, seed=42)
        
        # Draw
        nx.draw_networkx_nodes(G, pos, ax=ax, node_size=100, node_color='lightblue', alpha=0.7)
        nx.draw_networkx_edges(G, pos, ax=ax, edge_color='gray', arrows=True, arrowsize=8, alpha=0.5)
        
        # Title with key metrics
        diagnosis = conv.get('diagnosis', 'Unknown')
        name = conv.get('name', f'conv_{i}')
        title = f"{name}\n{diagnosis}\nLCC:{metrics.lcc_ratio:.2f} LSC:{metrics.lsc_ratio:.2f} L2:{metrics.l2_ratio:.2f} Mod:{metrics.modularity:.2f}"
        ax.set_title(title, fontsize=9)
        ax.axis('off')
    
    # Hide unused axes
    for i in range(n, rows * cols):
        get_axis(i).axis('off')
    
    plt.suptitle("Speech Graph Comparison by Disorder", fontsize=14, fontweight='bold')
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"Saved to: {output_path}")
    plt.close(fig)


def _get_metric(s: Any, key: str, default: float = 0.0) -> float:
    """Get metric from DisorderSummary or dict."""
    if hasattr(s, key):
        return float(getattr(s, key, default))
    if isinstance(s, dict) and key in s:
        return float(s[key])
    return default


def visualize_metrics_summary(
    summaries: dict[str, Any],
    output_path: Optional[str] = None,
    figsize: tuple = (14, 10),
) -> None:
    """
    Bar chart of key metrics by disorder (structural + semantic).
    """
    if not MATPLOTLIB_AVAILABLE:
        print("matplotlib not installed. Install with: pip install matplotlib")
        return
    disorders = list(summaries.keys())
    if not disorders:
        return
    fig, axes = plt.subplots(2, 1, figsize=figsize, sharex=True)
    x = range(len(disorders))
    width = 0.15
    struct_metrics = ["avg_lcc_ratio", "avg_lsc_ratio", "avg_l2_ratio", "avg_l3_ratio", "avg_modularity"]
    struct_labels = ["LCC", "LSC", "L2", "L3", "Mod"]
    # Professional muted color palette for structural metrics
    struct_colors = ['#2E86AB', '#A23B72', '#6A994E', '#C73E1D', '#8B7355']  # Blue, Purple, Green, Red, Brown
    ax_struct = axes[0]
    for i, (key, label) in enumerate(zip(struct_metrics, struct_labels)):
        vals = [_get_metric(summaries[d], key) for d in disorders]
        off = (i - 2) * width
        ax_struct.bar([xi + off for xi in x], vals, width, label=label, color=struct_colors[i])
    ax_struct.set_ylabel("Structural")
    ax_struct.set_title("Structural Metrics by Disorder")
    ax_struct.set_xticks(list(x))
    ax_struct.set_xticklabels(disorders, rotation=15, ha="right")
    ax_struct.legend(loc="upper right", fontsize=8)
    ax_struct.grid(axis="y", alpha=0.3)
    ax_sem = axes[1]
    width_sem = 0.35
    sem_metrics = ["avg_clinical_ratio", "avg_centrality_mean"]
    sem_labels = ["Clinical ratio", "Centrality"]
    # Professional muted colors for semantic metrics (distinct from structural palette)
    sem_colors = ['#D2691E', '#708090']  # Chocolate and SlateGray - warm but muted
    for i, (key, label) in enumerate(zip(sem_metrics, sem_labels)):
        vals = [_get_metric(summaries[d], key) for d in disorders]
        off = (i - 0.5) * width_sem
        ax_sem.bar([xi + off for xi in x], vals, width_sem, label=label, color=sem_colors[i])
    ax_sem.set_ylabel("Semantic")
    ax_sem.set_xlabel("Disorder")
    ax_sem.set_title("Semantic Metrics by Disorder")
    ax_sem.set_xticks(list(x))
    ax_sem.set_xticklabels(disorders, rotation=15, ha="right")
    ax_sem.legend(loc="upper right", fontsize=8)
    ax_sem.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    if output_path:
        plt.savefig(output_path, dpi=150, bbox_inches="tight")
        print(f"Saved to: {output_path}")
    plt.close(fig)


def write_summary_report(
    summaries: dict[str, Any],
    output_path: str,
    analysis_path: str = "",
    generated_files: Optional[list[str]] = None,
    conversation_count: int = 0,
) -> None:
    """Write Markdown summary report with comparison table and interpretation."""
    lines = [
        "# PsyGraphs Analysis Summary",
        "",
        f"**Analysis:** `{analysis_path or 'N/A'}`  ",
        f"**Conversations:** {conversation_count}  ",
        "",
        "---",
        "",
        "## Comparison Table",
        "",
        "### Structural",
        "",
        "| Disorder | LCC | LSC | L2 | L3 | Mod |",
        "|----------|-----|-----|-----|-----|-----|",
    ]
    for d, s in summaries.items():
        lines.append(
            f"| {d} | {_get_metric(s,'avg_lcc_ratio'):.3f} | {_get_metric(s,'avg_lsc_ratio'):.3f} | "
            f"{_get_metric(s,'avg_l2_ratio'):.3f} | {_get_metric(s,'avg_l3_ratio'):.3f} | "
            f"{_get_metric(s,'avg_modularity'):.3f} |"
        )
    lines.extend([
        "",
        "### Semantic",
        "",
        "| Disorder | Clinical | Semantic | Ratio | Rels | Cent |",
        "|----------|----------|----------|-------|------|------|",
    ])
    for d, s in summaries.items():
        lines.append(
            f"| {d} | {_get_metric(s,'avg_clinical_count'):.1f} | {_get_metric(s,'avg_semantic_count'):.1f} | "
            f"{_get_metric(s,'avg_clinical_ratio'):.3f} | {_get_metric(s,'avg_relationships'):.1f} | {_get_metric(s,'avg_centrality_mean'):.4f} |"
        )
    lines.extend([
        "",
        "---",
        "",
        "## Interpretation",
        "",
        "**Structural:** LCC = coherence (low in schizophrenia = fragmentation); LSC = strong connectivity/recurrence; "
        "L2/L3 = loop counts (high in mania = recursive speech); Mod = clustering. "
        "Schizophrenia: low LCC/Mod; Mania: high LSC/L2/L3; Depression: medium, restricted.",
        "",
        "**Semantic:** Clinical ratio = symptom focus; Cent = entity centrality (high self/negative in depression).",
        "",
        "### This run",
        "",
    ])
    if summaries:
        names = list(summaries.keys())
        highest_rec = max(names, key=lambda d: _get_metric(summaries[d], "avg_recurrence"))
        highest_mod = max(names, key=lambda d: _get_metric(summaries[d], "avg_modularity"))
        highest_cent = max(names, key=lambda d: _get_metric(summaries[d], "avg_centrality_mean"))
        lines.append(f"- Highest **recurrence:** {highest_rec}")
        lines.append(f"- Highest **modularity:** {highest_mod}")
        lines.append(f"- Highest **centrality:** {highest_cent}")
    else:
        lines.append("- No disorders.")
    if generated_files:
        lines.extend(["", "---", "", "## Generated", ""])
        for f in generated_files:
            lines.append(f"- `{f}`")
    lines.append("")
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        f.write("\n".join(lines))
    print(f"Report saved to: {output_path}")


def store_to_neo4j(
    conversations: list[dict],
    clear_first: bool = False,
):
    """
    Store conversation extractions in Neo4j for visualization.
    
    Args:
        conversations: List of conversation dicts
        clear_first: Clear existing data first
    """
    from psygraphs.semantic.extractor import extract_entities
    from psygraphs.semantic.neo4j_store import Neo4jStore
    
    with Neo4jStore() as store:
        if clear_first:
            print("Clearing existing data...")
            store.clear_all()
        
        for i, conv in enumerate(conversations):
            name = conv.get('name', f'conv_{i}')
            diagnosis = conv.get('diagnosis', '')
            content = conv.get('content', '')
            
            print(f"[{i+1}/{len(conversations)}] Extracting {name}...")
            extraction = extract_entities(content)
            
            if extraction.error:
                print(f"  Error: {extraction.error}")
                continue
            
            print(f"  Found: {len(extraction.clinical_entities)} clinical, "
                  f"{len(extraction.semantic_entities)} semantic, "
                  f"{len(extraction.relationships)} relationships")
            
            result = store.store_extraction(
                episode_name=name,
                diagnosis=diagnosis,
                extraction=extraction,
                clear_existing=True,
            )
            
            if not result.success:
                print(f"  Storage error: {result.error}")
        
        # Print summary
        stats = store.get_all_stats()
        print(f"\nNeo4j Summary:")
        print(f"  Episodes: {stats['episodes']}")
        print(f"  Total entities: {stats['total_entities']}")
        print(f"  Clinical: {stats['clinical_entities']}")
        print(f"  Semantic: {stats['semantic_entities']}")
        print(f"  Relationships: {stats['total_relationships']}")


# Cypher queries for Neo4j Browser visualization
NEO4J_QUERIES = """
=== NEO4J BROWSER VISUALIZATION QUERIES ===

1. View ALL data:
   MATCH (n)-[r]->(m) RETURN n, r, m

2. View a specific conversation:
   MATCH (e:Episode {name: 'schizophrenia_synthetic_001'})-[:MENTIONS]->(n)
   OPTIONAL MATCH (n)-[r]->(m)
   RETURN e, n, r, m

3. View only Clinical entities:
   MATCH (e:Episode)-[:MENTIONS]->(n:Clinical)
   RETURN e, n

4. Compare two disorders:
   MATCH (e:Episode)-[:MENTIONS]->(n)
   WHERE e.diagnosis IN ['Schizophrenia', 'Major Depressive Disorder']
   OPTIONAL MATCH (n)-[r]->(m)
   RETURN e, n, r, m

5. Find symptom patterns:
   MATCH (e:Episode)-[:MENTIONS]->(s:Clinical {type: 'symptom'})
   RETURN e.name, e.diagnosis, collect(s.name) as symptoms

6. Count entities by disorder:
   MATCH (e:Episode)-[:MENTIONS]->(n)
   RETURN e.diagnosis, 
          sum(CASE WHEN n:Clinical THEN 1 ELSE 0 END) as clinical,
          sum(CASE WHEN n:Semantic THEN 1 ELSE 0 END) as semantic
   ORDER BY clinical DESC

7. Find most connected symptoms:
   MATCH (s:Clinical)-[r]-()
   RETURN s.name, s.type, count(r) as connections
   ORDER BY connections DESC
   LIMIT 10

8. Relationship patterns by disorder:
   MATCH (e:Episode)-[:MENTIONS]->(n1)-[r]->(n2)
   WHERE n1 <> n2
   RETURN e.diagnosis, type(r), count(*) as count
   ORDER BY e.diagnosis, count DESC
"""

def print_neo4j_queries():
    """Print helpful Neo4j queries for visualization."""
    print(NEO4J_QUERIES)
