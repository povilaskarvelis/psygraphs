"""
Structural Graph Metrics for Speech Analysis

Computes topological metrics from word-transition graphs that serve as
biomarkers for mental health disorders.

Based on the SpeechGraphs methodology and validated in studies on:
- Schizophrenia (Mota et al., 2012, 2014)
- Bipolar disorder (Mota et al., 2012)
- Alzheimer's disease (Bertola et al., 2014)

Key metrics and their clinical interpretation (standard metrics from Mota et al.):
- LCC: Largest Connected Component - measures global coherence
  Low LCC_ratio indicates fragmented/disconnected speech (schizophrenia marker)
- LSC: Largest Strongly Connected Component - measures recursive thinking
  Low LSC_ratio indicates inability to loop back to concepts
- L2, L3: 2-node and 3-node loops - measure recurrence/perseveration
  High L2/L3 ratios indicate recursive speech patterns (mania marker)
- Density: Edge density - measures repetitiveness
- ASP: Average Shortest Path - measures network efficiency
- Modularity: Community structure strength (high in healthy, low in disordered)

Z-Score Normalization:
  Metrics are compared against null model random graphs (Erdős-Rényi) with the
  same number of nodes and edges. This determines if observed values are
  statistically meaningful vs what you'd expect by chance given graph size.
  
  Z = (observed - mean_random) / std_random
  
  |Z| > 2: significant deviation from random
  |Z| > 3: highly significant

Note: We use only standard metrics from the literature. For fragmentation assessment,
use LCC_ratio and LSC_ratio directly. For recurrence assessment, use L2_ratio,
L3_ratio, and LSC_ratio directly.
"""

from dataclasses import dataclass, field
from typing import Optional
import statistics

import networkx as nx


@dataclass
class StructuralMetrics:
    """Container for all structural speech graph metrics."""
    
    # Basic counts
    nodes: int = 0  # Unique words (vocabulary richness)
    edges: int = 0  # Total transitions (verbosity indicator)
    word_count: int = 0  # Total words in transcript
    
    # Connectivity metrics
    lcc: int = 0  # Largest Connected Component (ignoring direction)
    lcc_ratio: float = 0.0  # LCC / nodes
    lsc: int = 0  # Largest Strongly Connected Component
    lsc_ratio: float = 0.0  # LSC / nodes
    num_components: int = 0  # Number of weakly connected components
    num_strong_components: int = 0  # Number of strongly connected components
    
    # Loop metrics (recurrence)
    l2: int = 0  # 2-node loops (A->B->A)
    l3: int = 0  # 3-node loops (A->B->C->A)
    l2_ratio: float = 0.0  # L2 / edges
    l3_ratio: float = 0.0  # L3 / edges
    
    # Density metrics
    density: float = 0.0  # edges / (nodes * (nodes-1))
    
    # Path metrics
    asp: Optional[float] = None  # Average Shortest Path (if graph is connected)
    diameter: Optional[int] = None  # Longest shortest path
    
    # Centralization metrics
    avg_in_degree: float = 0.0
    avg_out_degree: float = 0.0
    max_in_degree: int = 0
    max_out_degree: int = 0
    
    # Additional metrics
    clustering_coefficient: float = 0.0  # Average clustering
    modularity: float = 0.0  # Louvain modularity (cluster strength; high in healthy, low in disordered)
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            'nodes': self.nodes,
            'edges': self.edges,
            'word_count': self.word_count,
            'lcc': self.lcc,
            'lcc_ratio': round(self.lcc_ratio, 4),
            'lsc': self.lsc,
            'lsc_ratio': round(self.lsc_ratio, 4),
            'num_components': self.num_components,
            'num_strong_components': self.num_strong_components,
            'l2': self.l2,
            'l3': self.l3,
            'l2_ratio': round(self.l2_ratio, 4),
            'l3_ratio': round(self.l3_ratio, 4),
            'density': round(self.density, 4),
            'asp': round(self.asp, 4) if self.asp is not None else None,
            'diameter': self.diameter,
            'avg_in_degree': round(self.avg_in_degree, 4),
            'avg_out_degree': round(self.avg_out_degree, 4),
            'max_in_degree': self.max_in_degree,
            'max_out_degree': self.max_out_degree,
            'clustering_coefficient': round(self.clustering_coefficient, 4),
            'modularity': round(self.modularity, 4),
        }


@dataclass
class NullModelStats:
    """Statistics from null model (random graph) ensemble."""
    
    metric_name: str = ""
    observed: float = 0.0
    null_mean: float = 0.0
    null_std: float = 0.0
    z_score: float = 0.0
    n_permutations: int = 0
    
    def to_dict(self) -> dict:
        return {
            'metric': self.metric_name,
            'observed': round(self.observed, 4),
            'null_mean': round(self.null_mean, 4),
            'null_std': round(self.null_std, 4),
            'z_score': round(self.z_score, 4),
            'n_permutations': self.n_permutations,
        }


@dataclass
class NormalizedMetrics:
    """
    Structural metrics with z-score normalization against null model.
    
    Z-scores indicate how many standard deviations the observed metric
    deviates from what would be expected in a random graph with the
    same number of nodes and edges.
    
    Interpretation:
        |Z| > 2: significantly different from random (p < 0.05)
        |Z| > 3: highly significant (p < 0.003)
        
    For clinical metrics:
        - LCC z-score < -2: significant fragmentation (schizophrenia marker)
        - L2/L3 z-score > 2: significant recurrence (mania marker)
        - Modularity z-score > 2: significant clustering (healthy)
    """
    
    # Raw metrics
    raw: StructuralMetrics = field(default_factory=StructuralMetrics)
    
    # Z-scored metrics (key clinical indicators)
    lcc_z: NullModelStats = field(default_factory=NullModelStats)
    lsc_z: NullModelStats = field(default_factory=NullModelStats)
    l2_z: NullModelStats = field(default_factory=NullModelStats)
    l3_z: NullModelStats = field(default_factory=NullModelStats)
    modularity_z: NullModelStats = field(default_factory=NullModelStats)
    clustering_z: NullModelStats = field(default_factory=NullModelStats)
    
    def to_dict(self) -> dict:
        return {
            'raw': self.raw.to_dict(),
            'z_scores': {
                'lcc': self.lcc_z.to_dict(),
                'lsc': self.lsc_z.to_dict(),
                'l2': self.l2_z.to_dict(),
                'l3': self.l3_z.to_dict(),
                'modularity': self.modularity_z.to_dict(),
                'clustering': self.clustering_z.to_dict(),
            }
        }


def generate_null_graph(n_nodes: int, n_edges: int, seed: Optional[int] = None) -> nx.DiGraph:
    """
    Generate a random directed graph (Erdős-Rényi model) with given size.
    
    This is the standard null model for speech graph analysis - a random
    graph with the same number of nodes and edges as the observed graph.
    
    Args:
        n_nodes: Number of nodes
        n_edges: Number of edges
        seed: Random seed for reproducibility
        
    Returns:
        Random directed graph
    """
    if n_nodes < 2 or n_edges < 1:
        return nx.DiGraph()
    
    # Maximum possible edges in directed graph
    max_edges = n_nodes * (n_nodes - 1)
    n_edges = min(n_edges, max_edges)
    
    return nx.gnm_random_graph(n_nodes, n_edges, seed=seed, directed=True)


def compute_null_metrics(n_nodes: int, n_edges: int, n_permutations: int = 100) -> dict:
    """
    Compute metric distributions from null model ensemble.
    
    Generates n_permutations random graphs and computes metrics on each,
    returning mean and std for each metric.
    
    Args:
        n_nodes: Number of nodes in observed graph
        n_edges: Number of edges in observed graph
        n_permutations: Number of random graphs to generate (default 100)
        
    Returns:
        Dict with mean/std for each metric
    """
    if n_nodes < 2 or n_edges < 1:
        return {
            'lcc_ratio': {'mean': 0.0, 'std': 0.0},
            'lsc_ratio': {'mean': 0.0, 'std': 0.0},
            'l2_ratio': {'mean': 0.0, 'std': 0.0},
            'l3_ratio': {'mean': 0.0, 'std': 0.0},
            'modularity': {'mean': 0.0, 'std': 0.0},
            'clustering': {'mean': 0.0, 'std': 0.0},
        }
    
    # Collect metrics from random graphs
    lcc_vals = []
    lsc_vals = []
    l2_vals = []
    l3_vals = []
    mod_vals = []
    clust_vals = []
    
    for i in range(n_permutations):
        G_rand = generate_null_graph(n_nodes, n_edges, seed=i)
        
        # LCC ratio
        lcc, _ = compute_lcc(G_rand)
        lcc_vals.append(lcc / n_nodes if n_nodes > 0 else 0.0)
        
        # LSC ratio
        lsc, _ = compute_lsc(G_rand)
        lsc_vals.append(lsc / n_nodes if n_nodes > 0 else 0.0)
        
        # L2 ratio
        l2 = count_loops_2(G_rand)
        l2_vals.append(l2 / n_edges if n_edges > 0 else 0.0)
        
        # L3 ratio
        l3 = count_loops_3(G_rand)
        l3_vals.append(l3 / n_edges if n_edges > 0 else 0.0)
        
        # Modularity
        mod_vals.append(compute_modularity(G_rand))
        
        # Clustering
        clust_vals.append(compute_clustering(G_rand))
    
    def safe_stats(vals):
        if not vals:
            return {'mean': 0.0, 'std': 0.0}
        mean = statistics.mean(vals)
        std = statistics.stdev(vals) if len(vals) > 1 else 0.0
        return {'mean': mean, 'std': std}
    
    return {
        'lcc_ratio': safe_stats(lcc_vals),
        'lsc_ratio': safe_stats(lsc_vals),
        'l2_ratio': safe_stats(l2_vals),
        'l3_ratio': safe_stats(l3_vals),
        'modularity': safe_stats(mod_vals),
        'clustering': safe_stats(clust_vals),
    }


def compute_z_score(observed: float, null_mean: float, null_std: float) -> float:
    """
    Compute z-score: how many standard deviations from null model mean.
    
    Args:
        observed: Observed metric value
        null_mean: Mean from null model ensemble
        null_std: Standard deviation from null model
        
    Returns:
        Z-score (0 if std is 0)
    """
    if null_std == 0 or null_std is None:
        return 0.0
    return (observed - null_mean) / null_std


def compute_normalized_metrics(
    G: nx.DiGraph, 
    n_permutations: int = 100
) -> NormalizedMetrics:
    """
    Compute structural metrics with z-score normalization against null model.
    
    This is the recommended function for clinical analysis as it determines
    whether observed patterns are statistically meaningful vs random.
    
    Args:
        G: NetworkX DiGraph built from speech transcript
        n_permutations: Number of random graphs for null model (default 100)
        
    Returns:
        NormalizedMetrics with both raw values and z-scores
        
    Example:
        >>> G = build_speech_graph("I feel anxious and worried...")
        >>> norm = compute_normalized_metrics(G)
        >>> print(f"LCC z-score: {norm.lcc_z.z_score:.2f}")  # < -2 = fragmented
        >>> print(f"L3 z-score: {norm.l3_z.z_score:.2f}")   # > 2 = recursive
    """
    result = NormalizedMetrics()
    
    # Compute raw metrics
    result.raw = compute_structural_metrics(G)
    
    n_nodes = result.raw.nodes
    n_edges = result.raw.edges
    
    # Compute null model statistics
    null_stats = compute_null_metrics(n_nodes, n_edges, n_permutations)
    
    # LCC z-score
    result.lcc_z = NullModelStats(
        metric_name='lcc_ratio',
        observed=result.raw.lcc_ratio,
        null_mean=null_stats['lcc_ratio']['mean'],
        null_std=null_stats['lcc_ratio']['std'],
        z_score=compute_z_score(
            result.raw.lcc_ratio,
            null_stats['lcc_ratio']['mean'],
            null_stats['lcc_ratio']['std']
        ),
        n_permutations=n_permutations
    )
    
    # LSC z-score
    result.lsc_z = NullModelStats(
        metric_name='lsc_ratio',
        observed=result.raw.lsc_ratio,
        null_mean=null_stats['lsc_ratio']['mean'],
        null_std=null_stats['lsc_ratio']['std'],
        z_score=compute_z_score(
            result.raw.lsc_ratio,
            null_stats['lsc_ratio']['mean'],
            null_stats['lsc_ratio']['std']
        ),
        n_permutations=n_permutations
    )
    
    # L2 z-score
    result.l2_z = NullModelStats(
        metric_name='l2_ratio',
        observed=result.raw.l2_ratio,
        null_mean=null_stats['l2_ratio']['mean'],
        null_std=null_stats['l2_ratio']['std'],
        z_score=compute_z_score(
            result.raw.l2_ratio,
            null_stats['l2_ratio']['mean'],
            null_stats['l2_ratio']['std']
        ),
        n_permutations=n_permutations
    )
    
    # L3 z-score
    result.l3_z = NullModelStats(
        metric_name='l3_ratio',
        observed=result.raw.l3_ratio,
        null_mean=null_stats['l3_ratio']['mean'],
        null_std=null_stats['l3_ratio']['std'],
        z_score=compute_z_score(
            result.raw.l3_ratio,
            null_stats['l3_ratio']['mean'],
            null_stats['l3_ratio']['std']
        ),
        n_permutations=n_permutations
    )
    
    # Modularity z-score
    result.modularity_z = NullModelStats(
        metric_name='modularity',
        observed=result.raw.modularity,
        null_mean=null_stats['modularity']['mean'],
        null_std=null_stats['modularity']['std'],
        z_score=compute_z_score(
            result.raw.modularity,
            null_stats['modularity']['mean'],
            null_stats['modularity']['std']
        ),
        n_permutations=n_permutations
    )
    
    # Clustering z-score
    result.clustering_z = NullModelStats(
        metric_name='clustering',
        observed=result.raw.clustering_coefficient,
        null_mean=null_stats['clustering']['mean'],
        null_std=null_stats['clustering']['std'],
        z_score=compute_z_score(
            result.raw.clustering_coefficient,
            null_stats['clustering']['mean'],
            null_stats['clustering']['std']
        ),
        n_permutations=n_permutations
    )
    
    return result


def count_loops_2(G: nx.DiGraph) -> int:
    """
    Count 2-node loops (reciprocal edges): A -> B -> A
    
    These represent immediate word repetition patterns like
    "I feel... feel anxious" creating a loop between "feel" and "anxious".
    
    High L2 indicates perseveration or recursive speech patterns.
    """
    count = 0
    for u, v in G.edges():
        if G.has_edge(v, u):
            count += 1
    # Each reciprocal pair is counted twice, so divide by 2
    return count // 2


def count_loops_3(G: nx.DiGraph) -> int:
    """
    Count 3-node loops: A -> B -> C -> A
    
    These represent short circular thought patterns like
    "worried about work... work is stressful... stress makes me worried"
    
    High L3 indicates "flight of ideas" characteristic of mania.
    """
    count = 0
    for u in G.nodes():
        # Get all successors of u
        for v in G.successors(u):
            if v == u:
                continue
            # Get all successors of v
            for w in G.successors(v):
                if w == u or w == v:
                    continue
                # Check if w connects back to u
                if G.has_edge(w, u):
                    count += 1
    # Each triangle is counted 3 times (once from each vertex)
    return count // 3


def compute_lcc(G: nx.DiGraph) -> tuple[int, int]:
    """
    Compute Largest Connected Component (treating graph as undirected).
    
    The LCC measures global coherence - whether all concepts in the
    speech are connected to each other, even indirectly.
    
    Low LCC relative to total nodes indicates fragmentation,
    characteristic of schizophrenia's "loosening of associations".
    
    Returns:
        Tuple of (LCC size, number of components)
    """
    if len(G) == 0:
        return 0, 0
    
    # Convert to undirected for weak connectivity
    undirected = G.to_undirected()
    
    # Get connected components
    components = list(nx.connected_components(undirected))
    num_components = len(components)
    
    # Find largest
    if components:
        lcc_size = max(len(c) for c in components)
    else:
        lcc_size = 0
    
    return lcc_size, num_components


def compute_lsc(G: nx.DiGraph) -> tuple[int, int]:
    """
    Compute Largest Strongly Connected Component.
    
    A strongly connected component requires a path in BOTH directions
    between all pairs of nodes. This represents true recursive loops
    in thought - the ability to return to previous concepts.
    
    High LSC indicates recursive, circling thought patterns
    characteristic of mania's "flight of ideas" (which is actually
    more organized than it appears - thoughts loop back).
    
    Low LSC with low LCC indicates truly disorganized thought.
    
    Returns:
        Tuple of (LSC size, number of strong components)
    """
    if len(G) == 0:
        return 0, 0
    
    # Get strongly connected components
    components = list(nx.strongly_connected_components(G))
    num_components = len(components)
    
    # Find largest
    if components:
        lsc_size = max(len(c) for c in components)
    else:
        lsc_size = 0
    
    return lsc_size, num_components


def compute_asp(G: nx.DiGraph) -> tuple[Optional[float], Optional[int]]:
    """
    Compute Average Shortest Path length and diameter.
    
    Only computed on the largest strongly connected component,
    as ASP requires all pairs to be reachable.
    
    Low ASP indicates efficient "small-world" semantic organization.
    High ASP indicates inefficient, fragmented thought.
    
    Returns:
        Tuple of (ASP, diameter) or (None, None) if not computable
    """
    if len(G) == 0:
        return None, None
    
    # Get largest strongly connected component
    sccs = list(nx.strongly_connected_components(G))
    if not sccs:
        return None, None
    
    largest_scc = max(sccs, key=len)
    
    # Need at least 2 nodes for path computation
    if len(largest_scc) < 2:
        return None, None
    
    # Create subgraph of largest SCC
    scc_graph = G.subgraph(largest_scc)
    
    try:
        asp = nx.average_shortest_path_length(scc_graph)
        diameter = nx.diameter(scc_graph)
        return asp, diameter
    except (nx.NetworkXError, ZeroDivisionError):
        return None, None


def compute_density(G: nx.DiGraph) -> float:
    """
    Compute edge density: E / (N * (N-1)) for directed graphs.
    
    High density indicates repetitive use of word transitions,
    which can signal:
    - In depression: restricted vocabulary and rumination
    - In Alzheimer's: reliance on generic words/pronouns
    
    Low density with high node count indicates rich vocabulary
    with few repetitions (healthy speech).
    """
    n = G.number_of_nodes()
    if n < 2:
        return 0.0
    
    e = G.number_of_edges()
    max_edges = n * (n - 1)  # Directed graph
    
    return e / max_edges


def compute_degree_stats(G: nx.DiGraph) -> dict:
    """Compute degree statistics."""
    if len(G) == 0:
        return {
            'avg_in_degree': 0.0,
            'avg_out_degree': 0.0,
            'max_in_degree': 0,
            'max_out_degree': 0,
        }
    
    in_degrees = [d for n, d in G.in_degree()]
    out_degrees = [d for n, d in G.out_degree()]
    
    return {
        'avg_in_degree': sum(in_degrees) / len(in_degrees) if in_degrees else 0.0,
        'avg_out_degree': sum(out_degrees) / len(out_degrees) if out_degrees else 0.0,
        'max_in_degree': max(in_degrees) if in_degrees else 0,
        'max_out_degree': max(out_degrees) if out_degrees else 0,
    }


def compute_clustering(G: nx.DiGraph) -> float:
    """
    Compute average clustering coefficient.
    
    Uses the undirected version of the graph.
    High clustering indicates semantic "neighborhoods" -
    groups of related words that frequently co-occur.
    
    Loss of clustering can indicate breakdown of categorical
    organization (seen in Alzheimer's and schizophrenia).
    """
    if len(G) < 3:
        return 0.0
    
    undirected = G.to_undirected()
    try:
        return nx.average_clustering(undirected)
    except ZeroDivisionError:
        return 0.0


def compute_modularity(G: nx.DiGraph) -> float:
    """
    Compute Louvain modularity on the undirected word-transition graph.
    
    Modularity measures strength of division into clusters. High in healthy
    speech (organized topics); low in disordered speech (e.g. schizophrenia).
    """
    if len(G) < 2:
        return 0.0
    
    undirected = G.to_undirected()
    try:
        communities = nx.community.louvain_communities(undirected, seed=42)
        if not communities:
            return 0.0
        return float(nx.community.modularity(undirected, communities))
    except (nx.NetworkXError, ZeroDivisionError, ValueError):
        return 0.0


def compute_structural_metrics(G: nx.DiGraph) -> StructuralMetrics:
    """
    Compute all structural metrics for a speech graph.
    
    Args:
        G: NetworkX DiGraph built from speech transcript
        
    Returns:
        StructuralMetrics dataclass with all computed values
        
    Example:
        >>> from psygraphs.structural import build_speech_graph
        >>> G = build_speech_graph("I feel anxious and worried")
        >>> metrics = compute_structural_metrics(G)
        >>> print(f"LCC ratio: {metrics.lcc_ratio}")
    """
    metrics = StructuralMetrics()
    
    # Basic counts
    metrics.nodes = G.number_of_nodes()
    metrics.edges = G.number_of_edges()
    metrics.word_count = G.graph.get('word_count', 0)
    
    # Connectivity
    metrics.lcc, metrics.num_components = compute_lcc(G)
    metrics.lcc_ratio = metrics.lcc / metrics.nodes if metrics.nodes > 0 else 0.0
    
    metrics.lsc, metrics.num_strong_components = compute_lsc(G)
    metrics.lsc_ratio = metrics.lsc / metrics.nodes if metrics.nodes > 0 else 0.0
    
    # Loops (recurrence)
    metrics.l2 = count_loops_2(G)
    metrics.l3 = count_loops_3(G)
    metrics.l2_ratio = metrics.l2 / metrics.edges if metrics.edges > 0 else 0.0
    metrics.l3_ratio = metrics.l3 / metrics.edges if metrics.edges > 0 else 0.0
    
    # Density
    metrics.density = compute_density(G)
    
    # Path metrics
    metrics.asp, metrics.diameter = compute_asp(G)
    
    # Degree stats
    degree_stats = compute_degree_stats(G)
    metrics.avg_in_degree = degree_stats['avg_in_degree']
    metrics.avg_out_degree = degree_stats['avg_out_degree']
    metrics.max_in_degree = degree_stats['max_in_degree']
    metrics.max_out_degree = degree_stats['max_out_degree']
    
    # Clustering
    metrics.clustering_coefficient = compute_clustering(G)
    
    # Modularity (Louvain on undirected graph)
    metrics.modularity = compute_modularity(G)
    
    # Note: We use only standard metrics from Mota et al. (2012):
    # - LCC, LSC (connectivity measures)
    # - L2, L3 (recurrence/loops)
    # - Density, ASP, diameter (global structure)
    # - Modularity, clustering (community structure)
    # No custom composite indices (fragmentation_index, recurrence_index) are computed.
    # For fragmentation assessment, use LCC_ratio and LSC_ratio directly.
    # For recurrence assessment, use L2_ratio, L3_ratio, and LSC_ratio directly.
    
    return metrics


def compute_windowed_metrics(graphs: list[nx.DiGraph]) -> list[StructuralMetrics]:
    """
    Compute metrics for a series of windowed graphs.
    
    This allows analysis of how metrics fluctuate over the course
    of a conversation, which can reveal:
    - Transient fragmentation episodes
    - Gradual deterioration of coherence
    - Cyclical patterns in thought organization
    
    Args:
        graphs: List of DiGraphs from build_speech_graph_windowed()
        
    Returns:
        List of StructuralMetrics, one per window
    """
    return [compute_structural_metrics(G) for G in graphs]


def summarize_windowed_metrics(metrics_list: list[StructuralMetrics]) -> dict:
    """
    Summarize windowed metrics with mean, std, min, max.
    
    Useful for characterizing overall patterns and variability.
    """
    if not metrics_list:
        return {}
    
    import statistics
    
    def summarize_field(values):
        values = [v for v in values if v is not None]
        if not values:
            return {'mean': None, 'std': None, 'min': None, 'max': None}
        return {
            'mean': statistics.mean(values),
            'std': statistics.stdev(values) if len(values) > 1 else 0.0,
            'min': min(values),
            'max': max(values),
        }
    
    return {
        'lcc_ratio': summarize_field([m.lcc_ratio for m in metrics_list]),
        'lsc_ratio': summarize_field([m.lsc_ratio for m in metrics_list]),
        'l2_ratio': summarize_field([m.l2_ratio for m in metrics_list]),
        'l3_ratio': summarize_field([m.l3_ratio for m in metrics_list]),
        'density': summarize_field([m.density for m in metrics_list]),
        'modularity': summarize_field([m.modularity for m in metrics_list]),
    }
