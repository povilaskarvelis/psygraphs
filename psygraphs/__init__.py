"""
PsyGraphs: Mental Health Conversation Analysis using Knowledge Graphs

This package provides tools for analyzing clinical conversations using both:
- Structural Speech Graphs: Word-transition networks capturing thought topology
- Semantic Knowledge Graphs: Entity-relationship extraction for clinical content

Key modules:
- structural: Word-transition graph building and metrics (LCC, LSC, loops)
- semantic: LLM-based entity extraction and Neo4j storage
- synthetic: Test data generators for various disorders
- analysis: Combined metrics and visualization
"""

__version__ = "0.2.0"
__author__ = "psygraphs"

from psygraphs.structural.speech_graph import build_speech_graph
from psygraphs.structural.metrics import compute_structural_metrics
from psygraphs.semantic.extractor import extract_entities
from psygraphs.analysis.compare import analyze_transcript, CombinedMetrics

__all__ = [
    "build_speech_graph",
    "compute_structural_metrics", 
    "extract_entities",
    "analyze_transcript",
    "CombinedMetrics",
]
