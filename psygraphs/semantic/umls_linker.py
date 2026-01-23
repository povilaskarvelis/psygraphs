"""
UMLS Entity Linker for Clinical Symptom Normalization

Uses scispaCy to identify biomedical entities and link them to UMLS
Concept Unique Identifiers (CUIs). This normalizes varied expressions
like "feeling down", "sadness", and "depressed mood" to the same concept.

Requires:
    pip install scispacy
    pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.4/en_core_sci_md-0.5.4.tar.gz
"""

from dataclasses import dataclass
from typing import Optional

# Lazy loading for optional dependency
_nlp = None
_SCISPACY_AVAILABLE = None


def _check_scispacy():
    """Check if scispaCy is available."""
    global _SCISPACY_AVAILABLE
    if _SCISPACY_AVAILABLE is None:
        try:
            import scispacy
            import spacy
            _SCISPACY_AVAILABLE = True
        except ImportError:
            _SCISPACY_AVAILABLE = False
    return _SCISPACY_AVAILABLE


def _get_nlp():
    """Lazy load the scispaCy model with UMLS linker."""
    global _nlp
    if _nlp is None:
        if not _check_scispacy():
            return None
        
        import spacy
        try:
            _nlp = spacy.load("en_core_sci_md")
            # Add UMLS entity linker
            from scispacy.linking import EntityLinker
            _nlp.add_pipe(
                "scispacy_linker",
                config={
                    "resolve_abbreviations": True,
                    "linker_name": "umls",
                    "threshold": 0.7,  # Confidence threshold
                }
            )
        except OSError as e:
            print(f"Warning: Could not load scispaCy model: {e}")
            print("Install with: pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.4/en_core_sci_md-0.5.4.tar.gz")
            _nlp = False
    
    return _nlp if _nlp else None


@dataclass
class UMLSEntity:
    """A biomedical entity linked to UMLS."""
    text: str  # Original text span
    cui: str  # UMLS Concept Unique Identifier
    canonical_name: str  # Preferred UMLS name
    score: float  # Confidence score
    semantic_types: list[str]  # UMLS semantic type codes
    
    def to_dict(self) -> dict:
        return {
            "text": self.text,
            "cui": self.cui,
            "canonical_name": self.canonical_name,
            "score": round(self.score, 3),
            "semantic_types": self.semantic_types,
        }


# Semantic types relevant to psychiatry
PSYCHIATRIC_SEMANTIC_TYPES = {
    "T184": "Sign or Symptom",
    "T048": "Mental or Behavioral Dysfunction",
    "T033": "Finding",
    "T047": "Disease or Syndrome",
    "T121": "Pharmacologic Substance",
    "T061": "Therapeutic or Preventive Procedure",
    "T041": "Mental Process",
    "T039": "Physiologic Function",
}


def extract_umls_entities(
    text: str,
    filter_psychiatric: bool = True,
    min_score: float = 0.7,
) -> list[UMLSEntity]:
    """
    Extract biomedical entities from text and link to UMLS.
    
    Args:
        text: Clinical text to analyze
        filter_psychiatric: Only return entities with psychiatric-relevant semantic types
        min_score: Minimum confidence score (0-1)
        
    Returns:
        List of UMLSEntity objects with CUI links
    """
    nlp = _get_nlp()
    if nlp is None:
        return []
    
    doc = nlp(text)
    entities = []
    
    for ent in doc.ents:
        # Get UMLS links
        if not hasattr(ent._, 'kb_ents') or not ent._.kb_ents:
            continue
        
        # Get top match
        cui, score = ent._.kb_ents[0]
        if score < min_score:
            continue
        
        # Get entity info from linker
        linker = nlp.get_pipe("scispacy_linker")
        kb_ent = linker.kb.cui_to_entity.get(cui)
        
        if kb_ent is None:
            continue
        
        # Filter by semantic type if requested
        semantic_types = list(kb_ent.types) if kb_ent.types else []
        if filter_psychiatric:
            if not any(st in PSYCHIATRIC_SEMANTIC_TYPES for st in semantic_types):
                continue
        
        entities.append(UMLSEntity(
            text=ent.text,
            cui=cui,
            canonical_name=kb_ent.canonical_name,
            score=score,
            semantic_types=semantic_types,
        ))
    
    return entities


def normalize_symptom(symptom_text: str) -> Optional[str]:
    """
    Normalize a symptom description to its canonical UMLS name.
    
    Args:
        symptom_text: Raw symptom text (e.g., "feeling down")
        
    Returns:
        Canonical UMLS name (e.g., "Depressed mood") or None if not found
    """
    entities = extract_umls_entities(symptom_text, filter_psychiatric=True)
    if entities:
        return entities[0].canonical_name
    return None


def get_umls_hints(text: str) -> str:
    """
    Generate UMLS entity hints to include in LLM prompt.
    
    This pre-extracts biomedical entities to guide the LLM extraction,
    reducing missed entities and improving normalization.
    
    Args:
        text: Clinical transcript text
        
    Returns:
        Formatted string of detected entities for prompt inclusion
    """
    if not _check_scispacy():
        return ""
    
    entities = extract_umls_entities(text, filter_psychiatric=True, min_score=0.75)
    
    if not entities:
        return ""
    
    # Deduplicate by CUI
    seen_cuis = set()
    unique_entities = []
    for ent in entities:
        if ent.cui not in seen_cuis:
            seen_cuis.add(ent.cui)
            unique_entities.append(ent)
    
    # Format hints
    hints = ["DETECTED BIOMEDICAL ENTITIES (use these as hints):"]
    for ent in unique_entities[:20]:  # Limit to top 20
        semantic_type = PSYCHIATRIC_SEMANTIC_TYPES.get(
            ent.semantic_types[0] if ent.semantic_types else "",
            "Medical Concept"
        )
        hints.append(f"  - \"{ent.text}\" → {ent.canonical_name} ({semantic_type})")
    
    return "\n".join(hints)


def is_available() -> bool:
    """Check if UMLS linking is available."""
    return _check_scispacy() and _get_nlp() is not None
