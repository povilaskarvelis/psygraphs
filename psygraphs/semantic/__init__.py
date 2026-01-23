"""
Semantic Knowledge Graph Analysis

Extract clinical and semantic entities from transcripts using LLMs,
store in Neo4j, and compute semantic metrics.

Entity types:
- Clinical: symptoms, DSM criteria, treatments, triggers
- Semantic: people, places, objects, topics

Key metrics (from background doc section 10.2):
- Semantic Variability: Entity type diversity (low in depression)
- Closeness Centrality: How central are self/negative nodes
- Modularity: Strength of semantic clusters
- Small-Worldness: Clustering / ASP ratio
- PageRank: Node importance by link structure

Features:
- DSM-5 criteria guided extraction
- Optional UMLS entity linking (requires scispacy)
- Speaker attribution (doctor vs patient)
"""

from psygraphs.semantic.extractor import (
    extract_entities,
    ExtractionResult,
    Entity,
    Relationship,
    Participant,
)
from psygraphs.semantic.neo4j_store import (
    Neo4jStore,
    store_extraction,
)
from psygraphs.semantic.centrality import (
    compute_semantic_metrics,
    compute_centrality_metrics,  # Legacy
    SemanticGraphMetrics,
)

# UMLS linker is optional (requires scispacy)
try:
    from psygraphs.semantic.umls_linker import (
        extract_umls_entities,
        normalize_symptom,
        get_umls_hints,
        is_available as umls_available,
    )
    _UMLS_AVAILABLE = True
except ImportError:
    _UMLS_AVAILABLE = False
    def umls_available(): return False

__all__ = [
    "extract_entities",
    "ExtractionResult",
    "Entity",
    "Relationship",
    "Participant",
    "Neo4jStore",
    "store_extraction",
    "compute_semantic_metrics",
    "compute_centrality_metrics",
    "SemanticGraphMetrics",
    "umls_available",
]

if _UMLS_AVAILABLE:
    __all__.extend([
        "extract_umls_entities",
        "normalize_symptom",
        "get_umls_hints",
    ])
