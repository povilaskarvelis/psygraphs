"""
Structural Speech Graph Analysis

Build word-transition directed graphs from transcripts and compute
topological metrics that distinguish mental health disorders.

Key metrics:
- LCC (Largest Connected Component): Global coherence
- LSC (Largest Strongly Connected Component): Recursive thinking  
- L2/L3 loops: Recurrence rates
- Density: Repetitiveness
- ASP (Average Shortest Path): Network efficiency
"""

from psygraphs.structural.speech_graph import (
    build_speech_graph,
    preprocess_text,
    extract_speaker_text,
)
from psygraphs.structural.metrics import (
    compute_structural_metrics,
    StructuralMetrics,
)

__all__ = [
    "build_speech_graph",
    "preprocess_text",
    "extract_speaker_text",
    "compute_structural_metrics",
    "StructuralMetrics",
]
