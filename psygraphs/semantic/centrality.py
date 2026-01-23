"""
Semantic Knowledge Graph Metrics

Computes standard graph metrics on entity-relationship graphs extracted from
clinical interviews. Based on the methodology described in Section 10.2 of
the background document.

Key metrics for clinical interpretation:

1. Semantic Variability (SV): Variance in entity types/categories
   - Low SV in Depression (fixation on limited themes)
   - High SV in Mania (flight of ideas across topics)

2. Closeness Centrality: How central are self/negative nodes
   - High for "Self"/"Negative" in Depression (network collapses around suffering)
   - High for "Fear"/"Future" in Anxiety

3. Modularity: Strength of semantic clusters
   - Low in Depression/Anxiety (rumination blurs distinctions)
   - High in healthy speech (organized semantic categories)

4. Small-Worldness: Clustering coefficient / Average shortest path
   - Altered in Depression (inefficient semantic search)
   - Loss of small-worldness in Alzheimer's

5. PageRank: Importance of nodes by link structure
   - High PageRank symptoms = central to patient's concerns
"""

from dataclasses import dataclass, field
from typing import Optional
import statistics

import networkx as nx

from psygraphs.semantic.extractor import ExtractionResult


# Heuristic keywords for node classification
SELF_KEYWORDS = frozenset({"i", "my", "me", "self", "myself"})
NEGATIVE_KEYWORDS = frozenset({
    "sad", "anxiety", "anxious", "worried", "depressed", "hopeless", 
    "lonely", "guilty", "worthless", "empty", "tired", "exhausted",
    "fear", "scared", "panic", "stress", "despair", "miserable"
})
FEAR_KEYWORDS = frozenset({"fear", "scared", "panic", "worry", "anxious", "dread", "terror"})
FUTURE_KEYWORDS = frozenset({"future", "tomorrow", "later", "will", "going to", "plan"})


@dataclass
class SemanticGraphMetrics:
    """
    Container for semantic knowledge graph metrics.
    
    These metrics characterize the structure and content of entity-relationship
    graphs extracted from clinical speech.
    """
    
    # Basic counts
    n_nodes: int = 0
    n_edges: int = 0
    n_clinical_entities: int = 0
    n_semantic_entities: int = 0
    n_relationships: int = 0
    
    # Entity diversity (semantic variability proxy)
    entity_type_count: int = 0  # Number of unique entity types
    clinical_ratio: float = 0.0  # clinical / total entities
    category_entropy: float = 0.0  # Shannon entropy of entity categories
    
    # Centrality metrics
    closeness_mean: float = 0.0
    closeness_max: float = 0.0
    closeness_std: float = 0.0
    closeness_self: Optional[float] = None  # Mean closeness of self-referential nodes
    closeness_negative: Optional[float] = None  # Mean closeness of negative affect nodes
    
    # PageRank (importance by link structure)
    pagerank_mean: float = 0.0
    pagerank_max: float = 0.0
    pagerank_top_nodes: list = field(default_factory=list)  # Top 5 by PageRank
    
    # Degree centrality
    degree_mean: float = 0.0
    degree_max: int = 0
    in_degree_max: int = 0  # Most targeted node
    out_degree_max: int = 0  # Most connected source
    
    # Clustering and modularity
    clustering_coefficient: float = 0.0
    modularity: float = 0.0
    n_communities: int = 0
    
    # Path metrics
    avg_shortest_path: Optional[float] = None
    diameter: Optional[int] = None
    
    # Small-worldness (clustering / ASP ratio, compared to random)
    small_worldness: Optional[float] = None
    
    # Density
    density: float = 0.0
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            'n_nodes': self.n_nodes,
            'n_edges': self.n_edges,
            'n_clinical_entities': self.n_clinical_entities,
            'n_semantic_entities': self.n_semantic_entities,
            'n_relationships': self.n_relationships,
            'entity_type_count': self.entity_type_count,
            'clinical_ratio': round(self.clinical_ratio, 4),
            'category_entropy': round(self.category_entropy, 4),
            'closeness_mean': round(self.closeness_mean, 4),
            'closeness_max': round(self.closeness_max, 4),
            'closeness_std': round(self.closeness_std, 4),
            'closeness_self': round(self.closeness_self, 4) if self.closeness_self else None,
            'closeness_negative': round(self.closeness_negative, 4) if self.closeness_negative else None,
            'pagerank_mean': round(self.pagerank_mean, 6),
            'pagerank_max': round(self.pagerank_max, 6),
            'pagerank_top_nodes': self.pagerank_top_nodes,
            'degree_mean': round(self.degree_mean, 4),
            'degree_max': self.degree_max,
            'in_degree_max': self.in_degree_max,
            'out_degree_max': self.out_degree_max,
            'clustering_coefficient': round(self.clustering_coefficient, 4),
            'modularity': round(self.modularity, 4),
            'n_communities': self.n_communities,
            'avg_shortest_path': round(self.avg_shortest_path, 4) if self.avg_shortest_path else None,
            'diameter': self.diameter,
            'small_worldness': round(self.small_worldness, 4) if self.small_worldness else None,
            'density': round(self.density, 4),
        }


def _build_entity_graph(extraction: ExtractionResult) -> nx.DiGraph:
    """
    Build directed NetworkX graph from entities and relationships.
    
    Returns DiGraph to preserve relationship directionality (e.g., CAUSES, TRIGGERS).
    Automatically adds nodes for any entities referenced in relationships that
    aren't in the entity lists (e.g., patient names, inferred concepts).
    """
    G = nx.DiGraph()
    seen = set()
    
    # Add all extracted entities as nodes
    for e in extraction.clinical_entities + extraction.semantic_entities:
        if e.name not in seen:
            G.add_node(e.name, 
                      type=e.type, 
                      category=e.category,
                      is_clinical=e.category == 'clinical')
            seen.add(e.name)
    
    # Add edges and auto-create missing nodes from relationships
    for r in extraction.relationships:
        if r.from_entity != r.to_entity:
            # Auto-add from_entity if not present
            if r.from_entity and r.from_entity not in seen:
                G.add_node(r.from_entity, type='inferred', category='semantic', is_clinical=False)
                seen.add(r.from_entity)
            
            # Auto-add to_entity if not present
            if r.to_entity and r.to_entity not in seen:
                G.add_node(r.to_entity, type='inferred', category='semantic', is_clinical=False)
                seen.add(r.to_entity)
            
            # Now add the edge (both nodes guaranteed to exist)
            if r.from_entity and r.to_entity:
                G.add_edge(r.from_entity, r.to_entity, relation=r.rel_type)
    
    return G


def _is_self_like(name: str) -> bool:
    """Check if entity name suggests self-reference."""
    lower = name.lower()
    return any(kw in lower for kw in SELF_KEYWORDS)


def _is_negative_like(name: str) -> bool:
    """Check if entity name suggests negative affect."""
    lower = name.lower()
    return any(kw in lower for kw in NEGATIVE_KEYWORDS)


def _compute_entropy(values: list) -> float:
    """Compute Shannon entropy of a categorical distribution."""
    if not values:
        return 0.0
    
    from collections import Counter
    import math
    
    counts = Counter(values)
    total = sum(counts.values())
    if total == 0:
        return 0.0
    
    entropy = 0.0
    for count in counts.values():
        if count > 0:
            p = count / total
            entropy -= p * math.log2(p)
    
    return entropy


def _compute_small_worldness(G: nx.Graph, clustering: float, asp: float) -> Optional[float]:
    """
    Compute small-worldness coefficient.
    
    σ = (C / C_rand) / (L / L_rand)
    
    Where C is clustering coefficient and L is average shortest path.
    For a random graph: C_rand ≈ k/n, L_rand ≈ ln(n)/ln(k)
    
    σ > 1 indicates small-world properties.
    """
    n = G.number_of_nodes()
    m = G.number_of_edges()
    
    if n < 4 or m < 2 or asp is None or asp == 0:
        return None
    
    import math
    
    # Average degree
    k = 2 * m / n
    if k < 1:
        return None
    
    # Expected random graph values
    c_rand = k / n if n > 0 else 0
    l_rand = math.log(n) / math.log(k) if k > 1 else 1
    
    if c_rand == 0 or l_rand == 0:
        return None
    
    # Small-worldness
    gamma = clustering / c_rand if c_rand > 0 else 0
    lamda = asp / l_rand if l_rand > 0 else 1
    
    if lamda == 0:
        return None
    
    return gamma / lamda


def compute_semantic_metrics(extraction: ExtractionResult) -> SemanticGraphMetrics:
    """
    Compute comprehensive metrics on the semantic entity-relationship graph.
    
    Args:
        extraction: ExtractionResult from LLM entity extraction
        
    Returns:
        SemanticGraphMetrics with all computed values
        
    Example:
        >>> from psygraphs.semantic import extract_entities
        >>> extraction = extract_entities(transcript)
        >>> metrics = compute_semantic_metrics(extraction)
        >>> print(f"Small-worldness: {metrics.small_worldness}")
    """
    metrics = SemanticGraphMetrics()
    
    # Basic counts
    metrics.n_clinical_entities = len(extraction.clinical_entities)
    metrics.n_semantic_entities = len(extraction.semantic_entities)
    metrics.n_relationships = len(extraction.relationships)
    
    total_entities = metrics.n_clinical_entities + metrics.n_semantic_entities
    metrics.clinical_ratio = metrics.n_clinical_entities / total_entities if total_entities > 0 else 0.0
    
    # Build graph
    G = _build_entity_graph(extraction)
    metrics.n_nodes = G.number_of_nodes()
    metrics.n_edges = G.number_of_edges()
    
    if metrics.n_nodes < 2:
        return metrics
    
    # Entity diversity (semantic variability proxy)
    entity_types = [e.type for e in extraction.clinical_entities + extraction.semantic_entities]
    entity_categories = [e.category for e in extraction.clinical_entities + extraction.semantic_entities]
    metrics.entity_type_count = len(set(entity_types))
    metrics.category_entropy = _compute_entropy(entity_categories)
    
    # Convert to undirected for some metrics
    G_undirected = G.to_undirected()
    
    # Density
    max_edges = metrics.n_nodes * (metrics.n_nodes - 1)
    metrics.density = metrics.n_edges / max_edges if max_edges > 0 else 0.0
    
    # Closeness centrality (on undirected)
    try:
        cc = nx.closeness_centrality(G_undirected)
        if cc:
            vals = list(cc.values())
            metrics.closeness_mean = statistics.mean(vals)
            metrics.closeness_max = max(vals)
            metrics.closeness_std = statistics.stdev(vals) if len(vals) > 1 else 0.0
            
            # Self and negative node centrality
            self_vals = [cc[n] for n in G.nodes() if _is_self_like(n)]
            neg_vals = [cc[n] for n in G.nodes() if _is_negative_like(n)]
            if self_vals:
                metrics.closeness_self = statistics.mean(self_vals)
            if neg_vals:
                metrics.closeness_negative = statistics.mean(neg_vals)
    except (nx.NetworkXError, ZeroDivisionError):
        pass
    
    # PageRank (on directed graph)
    try:
        pr = nx.pagerank(G, alpha=0.85)
        if pr:
            vals = list(pr.values())
            metrics.pagerank_mean = statistics.mean(vals)
            metrics.pagerank_max = max(vals)
            
            # Top 5 nodes by PageRank
            sorted_pr = sorted(pr.items(), key=lambda x: x[1], reverse=True)[:5]
            metrics.pagerank_top_nodes = [{'node': n, 'score': round(s, 4)} for n, s in sorted_pr]
    except (nx.NetworkXError, ZeroDivisionError):
        pass
    
    # Degree centrality
    try:
        degrees = [d for _, d in G_undirected.degree()]
        in_degrees = [d for _, d in G.in_degree()]
        out_degrees = [d for _, d in G.out_degree()]
        
        if degrees:
            metrics.degree_mean = statistics.mean(degrees)
            metrics.degree_max = max(degrees)
        if in_degrees:
            metrics.in_degree_max = max(in_degrees)
        if out_degrees:
            metrics.out_degree_max = max(out_degrees)
    except (nx.NetworkXError, ZeroDivisionError):
        pass
    
    # Clustering coefficient
    try:
        metrics.clustering_coefficient = nx.average_clustering(G_undirected)
    except (nx.NetworkXError, ZeroDivisionError):
        pass
    
    # Modularity (Louvain communities)
    try:
        if metrics.n_nodes >= 2:
            communities = list(nx.community.louvain_communities(G_undirected, seed=42))
            metrics.n_communities = len(communities)
            if communities:
                metrics.modularity = nx.community.modularity(G_undirected, communities)
    except (nx.NetworkXError, ZeroDivisionError, ValueError):
        pass
    
    # Path metrics (on largest connected component)
    try:
        if nx.is_connected(G_undirected):
            metrics.avg_shortest_path = nx.average_shortest_path_length(G_undirected)
            metrics.diameter = nx.diameter(G_undirected)
        else:
            # Use largest connected component
            largest_cc = max(nx.connected_components(G_undirected), key=len)
            if len(largest_cc) >= 2:
                subgraph = G_undirected.subgraph(largest_cc)
                metrics.avg_shortest_path = nx.average_shortest_path_length(subgraph)
                metrics.diameter = nx.diameter(subgraph)
    except (nx.NetworkXError, ZeroDivisionError):
        pass
    
    # Small-worldness
    if metrics.clustering_coefficient > 0 and metrics.avg_shortest_path:
        metrics.small_worldness = _compute_small_worldness(
            G_undirected, 
            metrics.clustering_coefficient, 
            metrics.avg_shortest_path
        )
    
    return metrics


# Legacy function for backwards compatibility
def compute_centrality_metrics(extraction: ExtractionResult) -> dict:
    """
    Compute closeness centrality metrics (legacy interface).
    
    For new code, use compute_semantic_metrics() instead.
    """
    metrics = compute_semantic_metrics(extraction)
    return {
        "centrality_mean": metrics.closeness_mean,
        "centrality_max": metrics.closeness_max,
        "centrality_std": metrics.closeness_std,
        "centrality_self": metrics.closeness_self,
        "centrality_negative": metrics.closeness_negative,
    }
