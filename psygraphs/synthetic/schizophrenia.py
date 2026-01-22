"""
Schizophrenia Conversation Generator

Generates synthetic clinical interviews demonstrating speech patterns
characteristic of schizophrenia, based on literature findings:

Structural Graph Signature (expected):
- LOW LCC: Fragmented, disconnected speech components
- LOW LSC: Few recursive thought loops
- LOW L2/L3: Minimal recurrence (thoughts don't return)
- LOW density: Sparse connections between concepts

Speech Patterns Implemented:
- Tangentiality: Drifts from topic without returning
- Loose associations: Jumps between unrelated concepts
- Poverty of content: Vague, lacking concrete details
- Derailment: Gradual/sudden shifts in thought direction
- Neologisms: Occasional invented or oddly-used words
"""

import random
from psygraphs.synthetic.base import (
    ConversationGenerator,
    Conversation,
    add_hesitations,
    fragment_sentence,
    make_tangential,
)


# Content fragments for loose associations
TANGENTIAL_FRAGMENTS = [
    "the signals from the tower",
    "my neighbor knows something",
    "time moves differently now",
    "the colors were speaking",
    "they watch through the windows",
    "the pattern in the carpet means something",
    "numbers have been following me",
    "the radio understands",
    "electricity flows in certain ways",
    "the walls remember things",
]

# Vague/empty phrases (poverty of content)
VAGUE_PHRASES = [
    "things are just... things",
    "it's hard to explain exactly",
    "the situation is what it is",
    "there's stuff going on",
    "I don't know how to say it",
    "it's complicated in a way",
    "everything and nothing",
    "sort of like that but different",
]

# Incomplete thoughts (derailment)
DERAILMENT_STARTERS = [
    "I was thinking about",
    "It's like when",
    "Sometimes I feel",
    "The thing about",
    "You know how",
    "What I mean is",
]


class SchizophreniaGenerator(ConversationGenerator):
    """
    Generates conversations with schizophrenia speech patterns.
    
    Creates transcripts that exhibit:
    - Thought fragmentation (low LCC in structural graph)
    - Loose associations (sudden topic changes)
    - Tangentiality (drifts without returning)
    - Poverty of content (vague, non-specific)
    
    Example:
        >>> gen = SchizophreniaGenerator()
        >>> conv = gen.generate("sz_001")
        >>> print(conv.content[:500])
    """
    
    def __init__(
        self,
        tangentiality_rate: float = 0.4,
        fragmentation_rate: float = 0.3,
        vagueness_rate: float = 0.3,
    ):
        """
        Initialize the generator.
        
        Args:
            tangentiality_rate: Probability of tangential insertion
            fragmentation_rate: Probability of sentence fragmentation
            vagueness_rate: Probability of vague/empty content
        """
        super().__init__(
            disorder="Schizophrenia",
            structural_signature="fragmented",
            semantic_signature="low_clinical",
        )
        self.tangentiality_rate = tangentiality_rate
        self.fragmentation_rate = fragmentation_rate
        self.vagueness_rate = vagueness_rate
    
    def generate_response(
        self,
        question_type: str,
        question: str,
    ) -> str:
        """Generate schizophrenia-pattern response."""
        
        # Get base response content
        base = self._get_base_response(question_type)
        
        # Apply schizophrenia patterns
        response = self._apply_patterns(base, question_type)
        
        # Add hesitations
        response = add_hesitations(response, probability=0.15)
        
        return response
    
    def _get_base_response(self, question_type: str) -> str:
        """Get base response content for question type."""
        
        responses = {
            "opening": [
                "I'm... here. Being here.",
                "Things are happening.",
                "I exist in this moment.",
            ],
            "symptoms_general": [
                "There's been a lot going on. Things I can't fully explain. The world feels different now. Something changed but I can't point to exactly what.",
                "It started with the feelings. Not normal feelings. Different ones. The kind where you know something but you don't know what you know.",
                "My thoughts have been... scattered. Like pieces that don't fit together anymore.",
            ],
            "duration": [
                "Time is difficult. Maybe months? But time doesn't work the same for me anymore.",
                "I'm not sure. The days blur together. Could be forever, could be yesterday.",
                "Since... I don't remember exactly. The beginning is hard to locate.",
            ],
            "frequency": [
                "It's always there. In the background. Sometimes louder, sometimes quieter. But always there.",
                "Every day is different but the same. The experiences come when they come.",
                "Constantly, in a way. Or never. Depends how you look at it.",
            ],
            "impact": [
                "I can't do the things I used to do. People don't understand. Work became impossible. The connections broke.",
                "Everything is affected. Nothing is the same. The regular life doesn't exist anymore.",
                "I've lost things. People. Jobs. The ability to function in the normal way.",
            ],
            "sleep": [
                "Sleep is complicated. I close my eyes but I'm not sure if I actually sleep. Dreams and waking blur together.",
                "The nights are long. I hear things. See things. Sleep doesn't come easily when you're being watched.",
                "Fragmented. Interrupted. Not restful.",
            ],
            "mood": [
                "Flat. Empty. Sometimes terror but mostly just... nothing. A void.",
                "I don't feel things the way I used to. Emotions exist somewhere but I can't reach them.",
                "Disconnected. Like watching myself from outside.",
            ],
            "energy": [
                "Low. Everything takes so much effort. Moving through mud.",
                "Depleted. The energy goes into just existing.",
                "Variable. Mostly drained.",
            ],
            "concentration": [
                "My thoughts scatter. I try to hold onto one thing but it fragments into pieces. Too many tracks playing at once.",
                "Focus is impossible. The interference is too strong.",
                "I can't concentrate when there's so much happening that others can't see.",
            ],
            "anxiety": [
                "Fear. Yes. But not about normal things. Fear about what's really happening. What they're planning.",
                "Anxiety doesn't capture it. It's deeper. More fundamental. About the nature of reality.",
                "Terrified, yes. But of things you wouldn't understand.",
            ],
            "substances": [
                "No. I need my mind clear. To see what's really happening.",
                "I stay away from that. It interferes with my perception.",
                "No substances. Nothing that would cloud things further.",
            ],
            "closing": [
                "I've tried to explain. It's hard to put into words that make sense to others.",
                "Thank you for listening. Even if you can't fully understand.",
                "I've said what I can say.",
            ],
        }
        
        return random.choice(responses.get(question_type, ["I don't know how to answer that."]))
    
    def _apply_patterns(self, text: str, question_type: str) -> str:
        """Apply schizophrenia speech patterns to text."""
        
        # Sometimes use vague response instead
        if random.random() < self.vagueness_rate and question_type not in ["opening", "closing"]:
            return random.choice(VAGUE_PHRASES)
        
        # Apply fragmentation
        if random.random() < self.fragmentation_rate:
            text = fragment_sentence(text)
        
        # Apply tangentiality
        if random.random() < self.tangentiality_rate and question_type not in ["opening", "closing"]:
            tangent = random.choice(TANGENTIAL_FRAGMENTS)
            text = make_tangential(text, tangent)
        
        # Add derailment (incomplete thought)
        if random.random() < 0.2:
            starter = random.choice(DERAILMENT_STARTERS)
            text = f"{text} {starter}... {random.choice(TANGENTIAL_FRAGMENTS)}."
        
        return text


# Convenience function
def generate_schizophrenia_conversations(
    count: int = 5,
    name_prefix: str = "schizophrenia_synthetic",
) -> list[Conversation]:
    """
    Generate multiple schizophrenia conversations.
    
    All synthetic exemplars meet diagnostic criteria by definition.
    
    Args:
        count: Number of conversations to generate
        name_prefix: Prefix for naming
        
    Returns:
        List of Conversation objects
    """
    generator = SchizophreniaGenerator()
    return generator.generate_batch(count, name_prefix)
