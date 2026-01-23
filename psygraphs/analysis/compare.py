"""
Combined Analysis Module

Integrates structural speech graph metrics with semantic knowledge graph
metrics for comprehensive disorder differentiation analysis.

This module provides:
- Combined metrics computation from both graph types
- Disorder comparison utilities
- Statistical summaries and reporting
"""

import json
from dataclasses import dataclass, field
from typing import Optional
from collections import defaultdict

from psygraphs.structural.speech_graph import (
    build_speech_graph,
    build_patient_speech_graph,
    build_speech_graph_windowed,
    SpeechGraphConfig,
)
from psygraphs.structural.metrics import (
    compute_structural_metrics,
    compute_windowed_metrics,
    summarize_windowed_metrics,
    StructuralMetrics,
)
from psygraphs.semantic.extractor import (
    extract_entities,
    ExtractionResult,
)
from psygraphs.semantic.centrality import (
    compute_centrality_metrics, 
    compute_semantic_metrics as compute_kg_metrics,  # Renamed to avoid collision with local function
)


def _round_windowed_summary(d: dict, decimals: int = 4) -> dict:
    """Round float values in nested windowed summary for JSON export."""
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out[k] = _round_windowed_summary(v, decimals)
        elif isinstance(v, (int, float)) and v is not None:
            out[k] = round(v, decimals)
        else:
            out[k] = v
    return out


@dataclass
class SemanticMetrics:
    """Container for semantic graph metrics."""
    clinical_count: int = 0
    semantic_count: int = 0
    total_entities: int = 0
    relationship_count: int = 0
    clinical_ratio: float = 0.0
    
    # Density metrics (when stored in Neo4j)
    clinical_density: float = 0.0
    semantic_density: float = 0.0
    cross_density: float = 0.0
    overall_density: float = 0.0
    
    # Entity type breakdown
    symptom_count: int = 0
    criterion_count: int = 0
    treatment_count: int = 0
    trigger_count: int = 0
    person_count: int = 0
    place_count: int = 0
    
    # Centrality (closeness on entity–relationship graph)
    centrality_mean: float = 0.0
    centrality_max: float = 0.0
    centrality_std: float = 0.0
    centrality_self: Optional[float] = None
    centrality_negative: Optional[float] = None
    
    # NEW: Standard KG metrics from centrality.py
    # Semantic variability (entity diversity)
    entity_type_count: int = 0
    category_entropy: float = 0.0  # Shannon entropy - low in depression
    
    # PageRank centrality
    pagerank_mean: float = 0.0
    pagerank_max: float = 0.0
    pagerank_top_nodes: list = field(default_factory=list)
    
    # Graph structure
    kg_modularity: float = 0.0  # Louvain modularity - low in depression/anxiety
    n_communities: int = 0
    clustering_coefficient: float = 0.0
    
    # Path metrics
    avg_shortest_path: Optional[float] = None
    kg_diameter: Optional[int] = None
    
    # Small-worldness (clustering / ASP ratio)
    small_worldness: Optional[float] = None  # > 1 = small-world; altered in depression
    
    def to_dict(self) -> dict:
        d = {
            'clinical_count': self.clinical_count,
            'semantic_count': self.semantic_count,
            'total_entities': self.total_entities,
            'relationship_count': self.relationship_count,
            'clinical_ratio': round(self.clinical_ratio, 4),
            'clinical_density': round(self.clinical_density, 4),
            'semantic_density': round(self.semantic_density, 4),
            'cross_density': round(self.cross_density, 4),
            'overall_density': round(self.overall_density, 4),
            'symptom_count': self.symptom_count,
            'criterion_count': self.criterion_count,
            'treatment_count': self.treatment_count,
            'trigger_count': self.trigger_count,
            'person_count': self.person_count,
            'place_count': self.place_count,
        }
        d['centrality_mean'] = round(self.centrality_mean, 4)
        d['centrality_max'] = round(self.centrality_max, 4)
        d['centrality_std'] = round(self.centrality_std, 4)
        d['centrality_self'] = round(self.centrality_self, 4) if self.centrality_self is not None else None
        d['centrality_negative'] = round(self.centrality_negative, 4) if self.centrality_negative is not None else None
        # New KG metrics
        d['entity_type_count'] = self.entity_type_count
        d['category_entropy'] = round(self.category_entropy, 4)
        d['pagerank_mean'] = round(self.pagerank_mean, 6)
        d['pagerank_max'] = round(self.pagerank_max, 6)
        d['pagerank_top_nodes'] = self.pagerank_top_nodes
        d['kg_modularity'] = round(self.kg_modularity, 4)
        d['n_communities'] = self.n_communities
        d['clustering_coefficient'] = round(self.clustering_coefficient, 4)
        d['avg_shortest_path'] = round(self.avg_shortest_path, 4) if self.avg_shortest_path else None
        d['kg_diameter'] = self.kg_diameter
        d['small_worldness'] = round(self.small_worldness, 4) if self.small_worldness else None
        return d


@dataclass
class CombinedMetrics:
    """
    Combined structural and semantic metrics for a transcript.
    
    This is the primary output type for the analysis pipeline,
    containing all metrics needed for disorder differentiation.
    """
    name: str
    diagnosis: str = ""
    
    # Component metrics
    structural: StructuralMetrics = field(default_factory=StructuralMetrics)
    semantic: SemanticMetrics = field(default_factory=SemanticMetrics)
    
    # Derived clinical indicators
    clinical_content_ratio: float = 0.0  # From semantic
    
    # Processing metadata
    word_count: int = 0
    extraction_error: Optional[str] = None
    llm_provider: Optional[str] = None  # "groq" or "ollama"
    llm_model: Optional[str] = None  # Model name used
    
    # Windowed structural summary (when --windowed)
    windowed_summary: Optional[dict] = None
    
    # Store full extraction for Neo4j visualization
    extraction_data: Optional[dict] = None
    
    def to_dict(self) -> dict:
        d = {
            'name': self.name,
            'diagnosis': self.diagnosis,
            'word_count': self.word_count,
            'structural': self.structural.to_dict(),
            'semantic': self.semantic.to_dict(),
            'llm_provider': self.llm_provider,
            'llm_model': self.llm_model,
            'clinical_indicators': {
                'clinical_content_ratio': round(self.clinical_content_ratio, 4),
            },
            'extraction_error': self.extraction_error,
        }
        if self.windowed_summary is not None:
            d['windowed_summary'] = _round_windowed_summary(self.windowed_summary)
        if self.extraction_data is not None:
            d['extraction'] = self.extraction_data
        return d


def compute_semantic_metrics(extraction: ExtractionResult) -> SemanticMetrics:
    """
    Compute semantic metrics from an extraction result.
    
    Args:
        extraction: ExtractionResult from entity extraction
        
    Returns:
        SemanticMetrics with computed values
    """
    metrics = SemanticMetrics()
    
    metrics.clinical_count = len(extraction.clinical_entities)
    metrics.semantic_count = len(extraction.semantic_entities)
    metrics.total_entities = metrics.clinical_count + metrics.semantic_count
    metrics.relationship_count = len(extraction.relationships)
    
    if metrics.total_entities > 0:
        metrics.clinical_ratio = metrics.clinical_count / metrics.total_entities
    
    # Count by entity type
    for entity in extraction.clinical_entities:
        etype = entity.type.lower()
        if 'symptom' in etype:
            metrics.symptom_count += 1
        elif 'criterion' in etype or 'criteria' in etype:
            metrics.criterion_count += 1
        elif 'treatment' in etype or 'medication' in etype:
            metrics.treatment_count += 1
        elif 'trigger' in etype:
            metrics.trigger_count += 1
    
    for entity in extraction.semantic_entities:
        etype = entity.type.lower()
        if 'person' in etype:
            metrics.person_count += 1
        elif 'place' in etype:
            metrics.place_count += 1
    
    # Compute comprehensive semantic graph metrics using centrality.py
    sem_metrics = compute_kg_metrics(extraction)
    
    # Closeness centrality (legacy)
    metrics.centrality_mean = sem_metrics.closeness_mean
    metrics.centrality_max = sem_metrics.closeness_max
    metrics.centrality_std = sem_metrics.closeness_std
    metrics.centrality_self = sem_metrics.closeness_self
    metrics.centrality_negative = sem_metrics.closeness_negative
    
    # NEW: Standard KG metrics
    metrics.entity_type_count = sem_metrics.entity_type_count
    metrics.category_entropy = sem_metrics.category_entropy
    metrics.pagerank_mean = sem_metrics.pagerank_mean
    metrics.pagerank_max = sem_metrics.pagerank_max
    metrics.pagerank_top_nodes = sem_metrics.pagerank_top_nodes
    metrics.kg_modularity = sem_metrics.modularity
    metrics.n_communities = sem_metrics.n_communities
    metrics.clustering_coefficient = sem_metrics.clustering_coefficient
    metrics.avg_shortest_path = sem_metrics.avg_shortest_path
    metrics.kg_diameter = sem_metrics.diameter
    metrics.small_worldness = sem_metrics.small_worldness
    
    return metrics


def _config_for_exclude_clinician(exclude_clinician: bool) -> SpeechGraphConfig:
    """Build SpeechGraphConfig that excludes clinician when requested."""
    config = SpeechGraphConfig()
    if exclude_clinician:
        config.exclude_speakers = [
            "Dr.", "Doctor", "Interviewer", "Clinician",
            "Therapist", "Todd Grande", "Dr. Todd Grande", "Dr. Williams",
        ]
    return config


def analyze_transcript(
    text: str,
    name: str = "unnamed",
    diagnosis: str = "",
    extract_semantic: bool = True,
    exclude_clinician: bool = True,
    windowed: bool = False,
    window_size: int = 30,
    step_size: int = 1,
    config: Optional[SpeechGraphConfig] = None,
    mode: str = "conversation",
    content_type: str = "speech sample",
) -> CombinedMetrics:
    """
    Perform complete analysis on a transcript.
    
    This is the main entry point for analyzing clinical conversations
    or monologues, computing both structural and semantic metrics.
    
    Args:
        text: Transcript text (can include speaker labels)
        name: Identifier for this transcript
        diagnosis: Diagnosis label if known
        extract_semantic: Whether to run LLM extraction (slower)
        exclude_clinician: Exclude clinician speech from structural analysis
        windowed: If True, also compute windowed metrics and attach windowed_summary
        window_size: Words per window (when windowed)
        step_size: Word step between windows (when windowed)
        config: Structural graph config (uses exclude_clinician default if None)
        mode: "conversation" for multi-speaker data, "monologue" for single-speaker
        content_type: Type of content for monologue mode (e.g., "dream report")
        
    Returns:
        CombinedMetrics with all computed values
        
    Example:
        >>> from psygraphs.analysis import analyze_transcript
        >>> metrics = analyze_transcript(transcript, name="patient_001")
        >>> print(f"LCC: {metrics.structural.lcc_ratio}")
        >>> print(f"Clinical ratio: {metrics.semantic.clinical_ratio}")
    """
    cfg = config if config is not None else _config_for_exclude_clinician(exclude_clinician)
    result = CombinedMetrics(
        name=name,
        diagnosis=diagnosis,
    )
    
    # Build structural graph
    # For monologue mode, don't use patient extraction (no speaker filtering)
    if mode == "monologue":
        graph = build_speech_graph(text, config=cfg)
    elif exclude_clinician:
        graph = build_patient_speech_graph(text, config=cfg)
    else:
        graph = build_speech_graph(text, config=cfg)
    
    # Compute structural metrics
    result.structural = compute_structural_metrics(graph)
    result.word_count = result.structural.word_count
    
    # Windowed analysis (when enabled)
    if windowed and result.word_count >= window_size:
        windowed_graphs = build_speech_graph_windowed(
            text, window_size=window_size, step_size=step_size, config=cfg
        )
        if windowed_graphs:
            windowed_metrics_list = compute_windowed_metrics(windowed_graphs)
            result.windowed_summary = summarize_windowed_metrics(windowed_metrics_list)
    
    # Compute semantic metrics (if enabled)
    if extract_semantic:
        extraction = extract_entities(
            text,
            mode=mode,
            content_type=content_type,
        )
        if extraction.error:
            result.extraction_error = extraction.error
        else:
            result.semantic = compute_semantic_metrics(extraction)
            result.clinical_content_ratio = result.semantic.clinical_ratio
            # Store provider info for display
            result.llm_provider = extraction.provider
            result.llm_model = extraction.model
            # Store full extraction for Neo4j visualization
            result.extraction_data = extraction.to_dict()
    
    return result


def analyze_conversation(
    conversation: dict,
    extract_semantic: bool = True,
    windowed: bool = False,
    window_size: int = 30,
    step_size: int = 1,
    config: Optional[SpeechGraphConfig] = None,
    mode: str = "conversation",
    content_type: str = "speech sample",
) -> CombinedMetrics:
    """
    Analyze a conversation or monologue in the standard dictionary format.
    
    Args:
        conversation: Dict with 'name', 'content', 'diagnosis'
        extract_semantic: Whether to run LLM extraction
        windowed: If True, compute windowed structural summary
        window_size: Words per window (when windowed)
        step_size: Word step between windows (when windowed)
        config: Structural graph config (optional)
        mode: "conversation" for multi-speaker data, "monologue" for single-speaker
        content_type: Type of content for monologue mode (e.g., "dream report")
        
    Returns:
        CombinedMetrics with all computed values
    """
    return analyze_transcript(
        text=conversation.get('content', ''),
        name=conversation.get('name', 'unnamed'),
        diagnosis=conversation.get('diagnosis', ''),
        extract_semantic=extract_semantic,
        windowed=windowed,
        window_size=window_size,
        step_size=step_size,
        config=config,
        mode=mode,
        content_type=content_type,
    )


def analyze_batch(
    conversations: list[dict],
    extract_semantic: bool = True,
    progress_callback: Optional[callable] = None,
    windowed: bool = False,
    window_size: int = 30,
    step_size: int = 1,
    config: Optional[SpeechGraphConfig] = None,
) -> list[CombinedMetrics]:
    """
    Analyze multiple conversations.
    
    Args:
        conversations: List of conversation dicts
        extract_semantic: Whether to run LLM extraction
        progress_callback: Optional callback(name, index, total)
        windowed: If True, compute windowed structural summary per conversation
        window_size: Words per window (when windowed)
        step_size: Word step between windows (when windowed)
        config: Structural graph config (optional)
        
    Returns:
        List of CombinedMetrics
    """
    results = []
    total = len(conversations)
    
    for i, conv in enumerate(conversations):
        if progress_callback:
            progress_callback(conv.get('name', f'conv_{i}'), i, total)
        
        metrics = analyze_conversation(
            conv,
            extract_semantic=extract_semantic,
            windowed=windowed,
            window_size=window_size,
            step_size=step_size,
            config=config,
        )
        results.append(metrics)
    
    return results


@dataclass
class DisorderSummary:
    """Summary statistics for a disorder group."""
    disorder: str
    count: int = 0
    
    # Structural averages
    avg_lcc_ratio: float = 0.0
    avg_lsc_ratio: float = 0.0
    avg_l2_ratio: float = 0.0
    avg_l3_ratio: float = 0.0
    avg_density: float = 0.0
    avg_modularity: float = 0.0
    
    # Semantic averages (basic)
    avg_clinical_count: float = 0.0
    avg_semantic_count: float = 0.0
    avg_clinical_ratio: float = 0.0
    avg_relationships: float = 0.0
    avg_centrality_mean: float = 0.0
    
    # NEW: Semantic KG metrics averages
    avg_category_entropy: float = 0.0  # Semantic variability
    avg_pagerank_mean: float = 0.0
    avg_kg_modularity: float = 0.0  # KG cluster structure
    avg_clustering_coef: float = 0.0
    avg_small_worldness: Optional[float] = None
    
    def to_dict(self) -> dict:
        return {
            'disorder': self.disorder,
            'count': self.count,
            'structural': {
                'avg_lcc_ratio': round(self.avg_lcc_ratio, 4),
                'avg_lsc_ratio': round(self.avg_lsc_ratio, 4),
                'avg_l2_ratio': round(self.avg_l2_ratio, 4),
                'avg_l3_ratio': round(self.avg_l3_ratio, 4),
                'avg_density': round(self.avg_density, 4),
                'avg_modularity': round(self.avg_modularity, 4),
            },
            'semantic': {
                'avg_clinical_count': round(self.avg_clinical_count, 2),
                'avg_semantic_count': round(self.avg_semantic_count, 2),
                'avg_clinical_ratio': round(self.avg_clinical_ratio, 4),
                'avg_relationships': round(self.avg_relationships, 2),
                'avg_centrality_mean': round(self.avg_centrality_mean, 4),
                'avg_category_entropy': round(self.avg_category_entropy, 4),
                'avg_pagerank_mean': round(self.avg_pagerank_mean, 6),
                'avg_kg_modularity': round(self.avg_kg_modularity, 4),
                'avg_clustering_coef': round(self.avg_clustering_coef, 4),
                'avg_small_worldness': round(self.avg_small_worldness, 4) if self.avg_small_worldness else None,
            },
        }


def compare_disorders(metrics_list: list[CombinedMetrics]) -> dict[str, DisorderSummary]:
    """
    Compare metrics across disorders.
    
    Groups metrics by diagnosis and computes summary statistics
    for each disorder.
    
    Args:
        metrics_list: List of CombinedMetrics from analyzed conversations
        
    Returns:
        Dictionary mapping disorder names to DisorderSummary objects
    """
    # Group by disorder
    by_disorder = defaultdict(list)
    for m in metrics_list:
        disorder = m.diagnosis or "Unknown"
        by_disorder[disorder].append(m)
    
    # Compute summaries
    summaries = {}
    
    for disorder, metrics in by_disorder.items():
        summary = DisorderSummary(disorder=disorder)
        summary.count = len(metrics)
        
        # Structural averages
        if metrics:
            summary.avg_lcc_ratio = sum(m.structural.lcc_ratio for m in metrics) / len(metrics)
            summary.avg_lsc_ratio = sum(m.structural.lsc_ratio for m in metrics) / len(metrics)
            summary.avg_l2_ratio = sum(m.structural.l2_ratio for m in metrics) / len(metrics)
            summary.avg_l3_ratio = sum(m.structural.l3_ratio for m in metrics) / len(metrics)
            summary.avg_density = sum(m.structural.density for m in metrics) / len(metrics)
            summary.avg_modularity = sum(m.structural.modularity for m in metrics) / len(metrics)
            
            # Semantic averages (basic)
            summary.avg_clinical_count = sum(m.semantic.clinical_count for m in metrics) / len(metrics)
            summary.avg_semantic_count = sum(m.semantic.semantic_count for m in metrics) / len(metrics)
            summary.avg_clinical_ratio = sum(m.semantic.clinical_ratio for m in metrics) / len(metrics)
            summary.avg_relationships = sum(m.semantic.relationship_count for m in metrics) / len(metrics)
            summary.avg_centrality_mean = sum(m.semantic.centrality_mean for m in metrics) / len(metrics)
            
            # NEW: KG metrics averages
            summary.avg_category_entropy = sum(m.semantic.category_entropy for m in metrics) / len(metrics)
            summary.avg_pagerank_mean = sum(m.semantic.pagerank_mean for m in metrics) / len(metrics)
            summary.avg_kg_modularity = sum(m.semantic.kg_modularity for m in metrics) / len(metrics)
            summary.avg_clustering_coef = sum(m.semantic.clustering_coefficient for m in metrics) / len(metrics)
            
            # Small-worldness (only average non-None values)
            sw_vals = [m.semantic.small_worldness for m in metrics if m.semantic.small_worldness is not None]
            if sw_vals:
                summary.avg_small_worldness = sum(sw_vals) / len(sw_vals)
        
        summaries[disorder] = summary
    
    return summaries


def print_comparison_table(summaries: dict[str, DisorderSummary]):
    """
    Print a formatted comparison table.
    
    Shows key discriminating metrics across disorders.
    """
    print("=" * 90)
    print("  DISORDER COMPARISON: Structural vs Semantic Metrics")
    print("=" * 90)
    
    # Structural metrics
    print("\nSTRUCTURAL METRICS:")
    print("-" * 100)
    header = f"{'Disorder':<25} {'LCC':<8} {'LSC':<8} {'L2':<8} {'L3':<8} {'Mod':<8}"
    print(header)
    print("-" * 100)
    
    for disorder, s in summaries.items():
        row = f"{disorder:<25} {s.avg_lcc_ratio:<8.3f} {s.avg_lsc_ratio:<8.3f} {s.avg_l2_ratio:<8.3f} {s.avg_l3_ratio:<8.3f} {s.avg_modularity:<8.3f}"
        print(row)
    
    # Semantic metrics
    print("\nSEMANTIC METRICS:")
    print("-" * 100)
    header = f"{'Disorder':<25} {'Clinical':<10} {'Semantic':<10} {'Ratio':<10} {'Rels':<10} {'Cent':<10}"
    print(header)
    print("-" * 100)
    
    for disorder, s in summaries.items():
        row = f"{disorder:<25} {s.avg_clinical_count:<10.1f} {s.avg_semantic_count:<10.1f} {s.avg_clinical_ratio:<10.3f} {s.avg_relationships:<10.1f} {s.avg_centrality_mean:<10.4f}"
        print(row)
    
    print("\n" + "=" * 100)
    print("KEY INTERPRETATION:")
    print("-" * 100)
    print("""
  Structural Signatures:
    - Schizophrenia: LOW LCC (fragmentation), LOW modularity, LOW L2/L3 (few loops)
    - Mania: HIGH LSC/L2/L3 (recursive loops, high recurrence ratios)
    - Depression: MEDIUM metrics, restricted variability
    
  Semantic Signatures:
    - Schizophrenia: LOW clinical ratio (poverty of clinical content)
    - Mania: MEDIUM clinical ratio, HIGH relationships
    - Depression: HIGH clinical ratio (symptom-focused)
    - GAD/ADHD: HIGH clinical ratio (clear symptom reporting)
    """)


def export_analysis(
    metrics_list: list[CombinedMetrics],
    filepath: str,
    include_summaries: bool = True,
):
    """
    Export analysis results to JSON.
    
    Args:
        metrics_list: List of CombinedMetrics
        filepath: Output file path
        include_summaries: Include disorder summaries
    """
    from datetime import datetime
    
    export_data = {
        'exported_at': datetime.now().isoformat(),
        'conversation_count': len(metrics_list),
        'conversations': [m.to_dict() for m in metrics_list],
    }
    
    if include_summaries:
        summaries = compare_disorders(metrics_list)
        export_data['by_disorder'] = {k: v.to_dict() for k, v in summaries.items()}
    
    with open(filepath, 'w') as f:
        json.dump(export_data, f, indent=2)
    
    return filepath
