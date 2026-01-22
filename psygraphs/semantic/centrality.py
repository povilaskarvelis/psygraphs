"""
Centrality metrics for semantic (entity–relationship) graphs.

Computes closeness centrality on the extracted entity graph. In depression,
"Self" and "Negative Affect" nodes show high closeness centrality; the
network collapses around self and suffering (§4.3 of background).
"""

from typing import Optional

import networkx as nx

from psygraphs.semantic.extractor import ExtractionResult


# Heuristic: entities whose names suggest "self" or "negative" (case-insensitive).
SELF_KEYWORDS = frozenset({"i", "my", "me", "self"})
NEGATIVE_KEYWORDS = frozenset({"sad", "anxiety", "anxious", "worried", "depressed", "hopeless", "lonely", "guilty", "worthless"})


def _build_entity_graph(extraction: ExtractionResult) -> nx.Graph:
    """Build undirected NetworkX graph from entities and relationships."""
    G = nx.Graph()
    seen = set()
    for e in extraction.clinical_entities + extraction.semantic_entities:
        if e.name not in seen:
            G.add_node(e.name, type=e.type, category=e.category)
            seen.add(e.name)
    for r in extraction.relationships:
        if r.from_entity != r.to_entity and G.has_node(r.from_entity) and G.has_node(r.to_entity):
            G.add_edge(r.from_entity, r.to_entity)
    return G


def _is_self_like(name: str) -> bool:
    """Heuristic: entity name suggests self-reference."""
    lower = name.lower()
    return any(kw in lower for kw in SELF_KEYWORDS)


def _is_negative_like(name: str) -> bool:
    """Heuristic: entity name suggests negative affect."""
    lower = name.lower()
    return any(kw in lower for kw in NEGATIVE_KEYWORDS)


def compute_centrality_metrics(extraction: ExtractionResult) -> dict:
    """
    Compute closeness centrality metrics on the entity–relationship graph.
    
    Returns dict with centrality_mean, centrality_max, centrality_std,
    and optionally centrality_self, centrality_negative (mean centrality
    over heuristic self/negative nodes, or None if none found).
    """
    out = {
        "centrality_mean": 0.0,
        "centrality_max": 0.0,
        "centrality_std": 0.0,
        "centrality_self": None,
        "centrality_negative": None,
    }
    G = _build_entity_graph(extraction)
    if G.number_of_nodes() < 2 or G.number_of_edges() == 0:
        return out
    try:
        cc = nx.closeness_centrality(G)
    except (nx.NetworkXError, ZeroDivisionError):
        return out
    if not cc:
        return out
    vals = list(cc.values())
    import statistics
    out["centrality_mean"] = statistics.mean(vals)
    out["centrality_max"] = max(vals)
    out["centrality_std"] = statistics.stdev(vals) if len(vals) > 1 else 0.0
    self_vals = [cc[n] for n in G.nodes() if _is_self_like(n)]
    neg_vals = [cc[n] for n in G.nodes() if _is_negative_like(n)]
    if self_vals:
        out["centrality_self"] = statistics.mean(self_vals)
    if neg_vals:
        out["centrality_negative"] = statistics.mean(neg_vals)
    return out
