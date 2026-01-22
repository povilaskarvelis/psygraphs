"""
Structural Speech Graph Builder

Converts clinical interview transcripts into word-transition directed graphs
based on the SpeechGraphs methodology (Mota et al., 2012).

The core insight: the temporal sequence of speech reflects the underlying
organization of working memory and executive function. By modeling speech
as a directed graph where words are nodes and sequential transitions are
edges, we can mathematically quantify cognitive phenotypes.

Key clinical signatures:
- Schizophrenia: Fragmented graphs with low LCC (disconnected thought)
- Mania: Dense graphs with high LSC and L2/L3 loops (flight of ideas)
- Depression: Rigid graphs with low semantic variability
"""

import re
import string
from typing import Optional
from dataclasses import dataclass

import networkx as nx

# Optional: try to import spacy for lemmatization
try:
    import spacy
    _nlp = None
    
    def get_nlp():
        global _nlp
        if _nlp is None:
            try:
                _nlp = spacy.load("en_core_web_sm")
            except OSError:
                print("Warning: spacy model 'en_core_web_sm' not found.")
                print("Run: python -m spacy download en_core_web_sm")
                _nlp = False
        return _nlp
    
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False
    def get_nlp():
        return None


# Interjections often retained in psychiatric analysis (signal cognitive loading).
# When retain_interjections=False, these are filtered out.
INTERJECTIONS = frozenset({"uh", "um", "hmm", "well", "er", "ah"})

# Minimal stopword set for remove_stopwords (common function words).
STOPWORDS = frozenset({
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would",
    "could", "should", "may", "might", "must", "can", "i", "you", "he",
    "she", "it", "we", "they", "this", "that", "these", "those",
})


@dataclass
class SpeechGraphConfig:
    """Configuration for speech graph construction."""
    lemmatize: bool = False
    lowercase: bool = True
    remove_punctuation: bool = True
    remove_stopwords: bool = False
    min_word_length: int = 1
    retain_interjections: bool = True  # Keep uh/um etc. (psychiatric signal); False = filter
    speaker_filter: Optional[str] = None  # Only include specific speaker
    exclude_speakers: Optional[list] = None  # Exclude certain speakers (e.g., clinician)


def preprocess_text(
    text: str,
    lowercase: bool = True,
    remove_punctuation: bool = True,
    min_word_length: int = 1,
    filter_interjections: bool = False,
    filter_stopwords: bool = False,
) -> list[str]:
    """
    Preprocess text into a list of words.
    
    Args:
        text: Raw text to process
        lowercase: Convert to lowercase
        remove_punctuation: Remove punctuation marks
        min_word_length: Minimum word length to include
        filter_interjections: If True, remove uh/um/hmm etc. (use when retain_interjections=False)
        filter_stopwords: If True, remove common stopwords (use when remove_stopwords=True)
        
    Returns:
        List of processed words in order
    """
    if lowercase:
        text = text.lower()
    
    if remove_punctuation:
        # Replace punctuation with spaces to preserve word boundaries
        text = text.translate(str.maketrans(string.punctuation, ' ' * len(string.punctuation)))
    
    # Split into words and filter
    words = text.split()
    words = [w for w in words if len(w) >= min_word_length]
    
    if filter_interjections:
        words = [w for w in words if w not in INTERJECTIONS]
    
    if filter_stopwords:
        words = [w for w in words if w not in STOPWORDS]
    
    return words


def lemmatize_words(words: list[str]) -> list[str]:
    """
    Lemmatize words using spacy.
    
    Args:
        words: List of words to lemmatize
        
    Returns:
        List of lemmatized words
    """
    nlp = get_nlp()
    if not nlp:
        return words
    
    # Process as single string for efficiency
    text = " ".join(words)
    doc = nlp(text)
    return [token.lemma_ for token in doc if not token.is_space]


def extract_speaker_text(
    transcript: str,
    speaker: Optional[str] = None,
    exclude_speakers: Optional[list[str]] = None,
) -> str:
    """
    Extract text from specific speaker(s) in a transcript.
    
    Handles formats like:
    - "Speaker: text"
    - "Speaker Name: text"
    
    Args:
        transcript: Full transcript with speaker labels
        speaker: If provided, only include this speaker's text
        exclude_speakers: List of speakers to exclude
        
    Returns:
        Combined text from selected speaker(s)
    """
    # Pattern to match speaker labels (name followed by colon)
    # Handles: "Dr. Todd Grande:", "Sarah:", "Elise:", etc.
    speaker_pattern = re.compile(r'^([A-Za-z][A-Za-z\.\s]*?):\s*(.*)$', re.MULTILINE)
    
    lines = []
    current_speaker = None
    current_text = []
    
    for line in transcript.split('\n'):
        line = line.strip()
        if not line:
            continue
            
        match = speaker_pattern.match(line)
        if match:
            # Save previous speaker's text
            if current_speaker and current_text:
                lines.append((current_speaker, ' '.join(current_text)))
            
            current_speaker = match.group(1).strip()
            current_text = [match.group(2)] if match.group(2) else []
        else:
            # Continuation of current speaker's text
            if current_speaker:
                current_text.append(line)
    
    # Don't forget the last speaker
    if current_speaker and current_text:
        lines.append((current_speaker, ' '.join(current_text)))
    
    # Filter by speaker
    if speaker:
        speaker_lower = speaker.lower()
        lines = [(s, t) for s, t in lines if speaker_lower in s.lower()]
    
    if exclude_speakers:
        exclude_lower = [s.lower() for s in exclude_speakers]
        lines = [(s, t) for s, t in lines 
                 if not any(ex in s.lower() for ex in exclude_lower)]
    
    return ' '.join(text for _, text in lines)


def build_speech_graph(
    text: str,
    config: Optional[SpeechGraphConfig] = None,
) -> nx.DiGraph:
    """
    Build a word-transition directed graph from text.
    
    Each unique word becomes a node. A directed edge is created from
    word_i to word_{i+1} for each sequential pair in the text.
    
    Args:
        text: Text to convert (can be transcript with speaker labels)
        config: Configuration options (uses defaults if None)
        
    Returns:
        NetworkX DiGraph with words as nodes and transitions as edges
        
    Example:
        >>> text = "I feel anxious and I feel worried"
        >>> G = build_speech_graph(text)
        >>> list(G.edges())
        [('i', 'feel'), ('feel', 'anxious'), ('anxious', 'and'), 
         ('and', 'i'), ('feel', 'worried')]
    """
    if config is None:
        config = SpeechGraphConfig()
    
    # Extract speaker-specific text if configured
    if config.speaker_filter or config.exclude_speakers:
        text = extract_speaker_text(
            text, 
            speaker=config.speaker_filter,
            exclude_speakers=config.exclude_speakers,
        )
    
    # Preprocess into word list
    words = preprocess_text(
        text,
        lowercase=config.lowercase,
        remove_punctuation=config.remove_punctuation,
        min_word_length=config.min_word_length,
        filter_interjections=not config.retain_interjections,
        filter_stopwords=config.remove_stopwords,
    )
    
    # Optionally lemmatize
    if config.lemmatize and SPACY_AVAILABLE:
        words = lemmatize_words(words)
    
    # Build directed graph
    G = nx.DiGraph()
    
    # Add nodes for all unique words
    for word in set(words):
        G.add_node(word)
    
    # Add edges for sequential transitions
    # Track edge weights (transition counts)
    for i in range(len(words) - 1):
        source = words[i]
        target = words[i + 1]
        
        if G.has_edge(source, target):
            G[source][target]['weight'] += 1
        else:
            G.add_edge(source, target, weight=1)
    
    # Store word sequence as graph attribute for reference
    G.graph['word_sequence'] = words
    G.graph['word_count'] = len(words)
    G.graph['unique_words'] = len(set(words))
    
    return G


def build_speech_graph_windowed(
    text: str,
    window_size: int = 30,
    step_size: int = 1,
    config: Optional[SpeechGraphConfig] = None,
) -> list[nx.DiGraph]:
    """
    Build speech graphs using a sliding window approach.
    
    This generates a time-series of graph metrics, allowing observation
    of how coherence fluctuates over the course of speech.
    
    Args:
        text: Text to analyze
        window_size: Number of words per window
        step_size: Number of words to advance between windows
        config: Configuration options
        
    Returns:
        List of DiGraphs, one per window
    """
    if config is None:
        config = SpeechGraphConfig()
    
    # Extract and preprocess text
    if config.speaker_filter or config.exclude_speakers:
        text = extract_speaker_text(
            text,
            speaker=config.speaker_filter, 
            exclude_speakers=config.exclude_speakers,
        )
    
    words = preprocess_text(
        text,
        lowercase=config.lowercase,
        remove_punctuation=config.remove_punctuation,
        min_word_length=config.min_word_length,
        filter_interjections=not config.retain_interjections,
        filter_stopwords=config.remove_stopwords,
    )
    
    if config.lemmatize and SPACY_AVAILABLE:
        words = lemmatize_words(words)
    
    # Generate windowed graphs
    graphs = []
    for start in range(0, len(words) - window_size + 1, step_size):
        window_words = words[start:start + window_size]
        
        G = nx.DiGraph()
        for word in set(window_words):
            G.add_node(word)
        
        for i in range(len(window_words) - 1):
            source = window_words[i]
            target = window_words[i + 1]
            
            if G.has_edge(source, target):
                G[source][target]['weight'] += 1
            else:
                G.add_edge(source, target, weight=1)
        
        G.graph['window_start'] = start
        G.graph['window_end'] = start + window_size
        G.graph['word_sequence'] = window_words
        G.graph['word_count'] = len(window_words)
        
        graphs.append(G)
    
    return graphs


# Convenience function for patient-only analysis
def build_patient_speech_graph(
    transcript: str,
    clinician_names: Optional[list[str]] = None,
    config: Optional[SpeechGraphConfig] = None,
) -> nx.DiGraph:
    """
    Build speech graph from patient speech only, excluding clinician.
    
    Args:
        transcript: Full clinical interview transcript
        clinician_names: Names to exclude (defaults to common patterns)
        config: Additional configuration
        
    Returns:
        Speech graph built from patient speech only
    """
    if config is None:
        config = SpeechGraphConfig()
    
    if clinician_names is None:
        clinician_names = [
            "Dr.", "Doctor", "Interviewer", "Clinician", 
            "Therapist", "Todd Grande", "Dr. Todd Grande"
        ]
    
    config.exclude_speakers = clinician_names
    
    return build_speech_graph(transcript, config)
