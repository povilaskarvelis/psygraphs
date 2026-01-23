"""
Schizophrenia Conversation Generator

Generates synthetic clinical interviews demonstrating speech patterns
characteristic of schizophrenia, based on literature:

Structural Graph Signature (expected):
- LOW-MEDIUM LCC: Some fragmentation, disconnected components
- LOW LSC: Few recursive thought loops (thoughts don't return)
- LOW L2/L3: Minimal recurrence (no circular thinking)
- HIGH modularity: Distinct disconnected clusters

Speech Patterns Implemented:
- Tangentiality: Drifts from topic without returning
- Loose associations: Jumps between unrelated concepts
- Derailment: Sudden shifts to unrelated topics
- Poverty of speech: Vague, lacking concrete details
- Word salad elements: Unusual word combinations
- NO topic return: Unlike mania, thoughts don't circle back
"""

import random
from psygraphs.synthetic.base import (
    ConversationGenerator,
    Conversation,
)


# Distinct vocabulary clusters that don't connect well
# Cluster A: Surveillance/paranoid
CLUSTER_A_PHRASES = [
    "the signals from the tower are transmitting information about me",
    "they have been watching through the cameras in the walls",
    "the patterns in the static carry messages I can decode",
    "surveillance networks monitor my thoughts through the wires",
    "frequencies in the air contain instructions for them",
]

# Cluster B: Nature/organic (completely different vocabulary)
CLUSTER_B_PHRASES = [
    "leaves fall from branches and scatter across the ground beneath",
    "water flows through rivers carrying sediment downstream constantly",
    "roots grow deep underground spreading through soil and minerals",
    "birds migrate south following ancient paths through the sky",
    "clouds drift across the horizon changing shape dissolving reforming",
]

# Cluster C: Body/sensation (another distinct set)
CLUSTER_C_PHRASES = [
    "skin tingles with electrical sensations crawling underneath the surface",
    "bones ache with pressure from inside pushing against muscle",
    "blood moves through vessels pulsing throbbing in strange rhythms",
    "breath catches in lungs shallow tight restricted compressed",
    "eyes see shapes that blur dissolve reform into other shapes",
]

# Cluster D: Abstract/philosophical
CLUSTER_D_PHRASES = [
    "existence fragments into pieces that no longer connect properly",
    "reality bends warps twists into configurations beyond normal perception",
    "consciousness splits divides separates into multiple streams simultaneously",
    "identity dissolves merges with something larger undefined formless",
    "meaning escapes understanding slips away before it can be grasped",
]

# Cluster E: Time/memory
CLUSTER_E_PHRASES = [
    "yesterday merges with tomorrow in ways that erase today completely",
    "memories fragment scatter lose their sequence their order their meaning",
    "moments collapse into each other past present future overlapping",
    "time moves strangely stopping starting skipping jumping unpredictably",
    "the past echoes forward while the future reaches backward intersecting",
]

ALL_CLUSTERS = [CLUSTER_A_PHRASES, CLUSTER_B_PHRASES, CLUSTER_C_PHRASES, 
                CLUSTER_D_PHRASES, CLUSTER_E_PHRASES]


class SchizophreniaGenerator(ConversationGenerator):
    """
    Generates conversations with schizophrenia speech patterns.
    
    Creates transcripts that exhibit:
    - Loose associations (sudden topic shifts to unrelated content)
    - Low recurrence (thoughts don't return = low L2/L3)
    - Tangentiality (drifts without returning)
    - Distinct vocabulary clusters (creates modularity)
    
    KEY: Unlike mania which returns to topics (creating loops),
    schizophrenia moves to new unrelated topics without return.
    
    Example:
        >>> gen = SchizophreniaGenerator()
        >>> conv = gen.generate("sz_001")
        >>> print(conv.content[:500])
    """
    
    def __init__(self):
        super().__init__(
            disorder="Schizophrenia",
            structural_signature="fragmented",
            semantic_signature="low_clinical",
        )
        self.used_clusters = []
    
    def _get_fresh_cluster_phrase(self) -> str:
        """Get a phrase from a cluster not recently used."""
        # Try to use different clusters to maximize disconnection
        available = [c for c in ALL_CLUSTERS if c not in self.used_clusters[-2:]]
        if not available:
            available = ALL_CLUSTERS
        
        cluster = random.choice(available)
        self.used_clusters.append(cluster)
        return random.choice(cluster)
    
    def generate_response(
        self,
        question_type: str,
        question: str,
    ) -> str:
        """Generate schizophrenia-pattern response with loose associations."""
        return self._get_base_response(question_type)
    
    def _get_base_response(self, question_type: str) -> str:
        """Get longer responses with tangential drifts and loose associations."""
        
        # Build responses by combining base content with tangential drifts
        # Key: each tangent goes to NEW unrelated content, no return to original topic
        
        responses = {
            "opening": [
                "I am here now in this place. The signals from the tower are transmitting information about me. Leaves fall from branches and scatter across the ground beneath. Skin tingles with electrical sensations crawling underneath the surface. Existence fragments into pieces that no longer connect properly. Yesterday merges with tomorrow in ways that erase today completely.",
                "Being present in this location currently. They have been watching through the cameras in the walls. Water flows through rivers carrying sediment downstream constantly. Bones ache with pressure from inside pushing against muscle. Reality bends warps twists into configurations beyond normal perception. Memories fragment scatter lose their sequence their order their meaning.",
            ],
            "symptoms_general": [
                "Things have been happening. The patterns in the static carry messages I can decode. Roots grow deep underground spreading through soil and minerals. Blood moves through vessels pulsing throbbing in strange rhythms. Consciousness splits divides separates into multiple streams simultaneously. Time moves strangely stopping starting skipping jumping unpredictably. There are experiences that cannot be described in normal language. Surveillance networks monitor my thoughts through the wires. Birds migrate south following ancient paths through the sky. Breath catches in lungs shallow tight restricted compressed. Identity dissolves merges with something larger undefined formless. The past echoes forward while the future reaches backward intersecting.",
                "Experiences occur that are difficult to explain. Frequencies in the air contain instructions for them. Clouds drift across the horizon changing shape dissolving reforming. Eyes see shapes that blur dissolve reform into other shapes. Meaning escapes understanding slips away before it can be grasped. Moments collapse into each other past present future overlapping. The signals from the tower are transmitting information about me. Leaves fall from branches and scatter across the ground beneath. Skin tingles with electrical sensations crawling underneath the surface. Existence fragments into pieces that no longer connect properly. Yesterday merges with tomorrow in ways that erase today completely.",
            ],
            "duration": [
                "Time is difficult to track. They have been watching through the cameras in the walls. Water flows through rivers carrying sediment downstream constantly. Bones ache with pressure from inside pushing against muscle. Reality bends warps twists into configurations beyond normal perception. Memories fragment scatter lose their sequence their order their meaning. The beginning cannot be located. The patterns in the static carry messages I can decode. Roots grow deep underground spreading through soil and minerals. Blood moves through vessels pulsing throbbing in strange rhythms. Consciousness splits divides separates into multiple streams simultaneously.",
                "The concept of duration loses meaning. Surveillance networks monitor my thoughts through the wires. Birds migrate south following ancient paths through the sky. Breath catches in lungs shallow tight restricted compressed. Identity dissolves merges with something larger undefined formless. The past echoes forward while the future reaches backward intersecting. Frequencies in the air contain instructions for them. Clouds drift across the horizon changing shape dissolving reforming. Eyes see shapes that blur dissolve reform into other shapes. Meaning escapes understanding slips away before it can be grasped.",
            ],
            "frequency": [
                "Constantly or never depending on perspective. The signals from the tower are transmitting information about me. Leaves fall from branches and scatter across the ground beneath. Skin tingles with electrical sensations crawling underneath the surface. Existence fragments into pieces that no longer connect properly. Yesterday merges with tomorrow in ways that erase today completely. The experiences occur in patterns that shift. They have been watching through the cameras in the walls. Water flows through rivers carrying sediment downstream constantly. Bones ache with pressure from inside pushing against muscle. Reality bends warps twists into configurations beyond normal perception.",
                "The question assumes time works normally. Memories fragment scatter lose their sequence their order their meaning. The patterns in the static carry messages I can decode. Roots grow deep underground spreading through soil and minerals. Blood moves through vessels pulsing throbbing in strange rhythms. Consciousness splits divides separates into multiple streams simultaneously. Time moves strangely stopping starting skipping jumping unpredictably. Surveillance networks monitor my thoughts through the wires. Birds migrate south following ancient paths through the sky. Breath catches in lungs shallow tight restricted compressed.",
            ],
            "impact": [
                "Functioning in the normal sense has changed. Identity dissolves merges with something larger undefined formless. The past echoes forward while the future reaches backward intersecting. Frequencies in the air contain instructions for them. Clouds drift across the horizon changing shape dissolving reforming. Eyes see shapes that blur dissolve reform into other shapes. The regular world no longer applies. Meaning escapes understanding slips away before it can be grasped. Moments collapse into each other past present future overlapping. The signals from the tower are transmitting information about me. Leaves fall from branches and scatter across the ground beneath.",
                "Normal activities became impossible. Skin tingles with electrical sensations crawling underneath the surface. Existence fragments into pieces that no longer connect properly. Yesterday merges with tomorrow in ways that erase today completely. They have been watching through the cameras in the walls. Water flows through rivers carrying sediment downstream constantly. Bones ache with pressure from inside pushing against muscle. Reality bends warps twists into configurations beyond normal perception. Memories fragment scatter lose their sequence their order their meaning. The patterns in the static carry messages I can decode.",
            ],
            "sleep": [
                "Sleep and waking blur together. Roots grow deep underground spreading through soil and minerals. Blood moves through vessels pulsing throbbing in strange rhythms. Consciousness splits divides separates into multiple streams simultaneously. Time moves strangely stopping starting skipping jumping unpredictably. Surveillance networks monitor my thoughts through the wires. The nights contain experiences. Birds migrate south following ancient paths through the sky. Breath catches in lungs shallow tight restricted compressed. Identity dissolves merges with something larger undefined formless. The past echoes forward while the future reaches backward intersecting.",
                "Rest does not come in normal ways. Frequencies in the air contain instructions for them. Clouds drift across the horizon changing shape dissolving reforming. Eyes see shapes that blur dissolve reform into other shapes. Meaning escapes understanding slips away before it can be grasped. Moments collapse into each other past present future overlapping. Closing eyes does not stop the seeing. The signals from the tower are transmitting information about me. Leaves fall from branches and scatter across the ground beneath. Skin tingles with electrical sensations crawling underneath the surface.",
            ],
            "mood": [
                "Emotions exist somewhere distant. Existence fragments into pieces that no longer connect properly. Yesterday merges with tomorrow in ways that erase today completely. They have been watching through the cameras in the walls. Water flows through rivers carrying sediment downstream constantly. Bones ache with pressure from inside pushing against muscle. Feelings are difficult to access. Reality bends warps twists into configurations beyond normal perception. Memories fragment scatter lose their sequence their order their meaning. The patterns in the static carry messages I can decode. Roots grow deep underground spreading through soil and minerals.",
                "Mood is a concept that applies differently now. Blood moves through vessels pulsing throbbing in strange rhythms. Consciousness splits divides separates into multiple streams simultaneously. Time moves strangely stopping starting skipping jumping unpredictably. Surveillance networks monitor my thoughts through the wires. Birds migrate south following ancient paths through the sky. The normal range of feeling has changed. Breath catches in lungs shallow tight restricted compressed. Identity dissolves merges with something larger undefined formless. The past echoes forward while the future reaches backward intersecting.",
            ],
            "energy": [
                "Energy depletes in unusual ways. Frequencies in the air contain instructions for them. Clouds drift across the horizon changing shape dissolving reforming. Eyes see shapes that blur dissolve reform into other shapes. Meaning escapes understanding slips away before it can be grasped. Moments collapse into each other past present future overlapping. Existing requires effort. The signals from the tower are transmitting information about me. Leaves fall from branches and scatter across the ground beneath. Skin tingles with electrical sensations crawling underneath the surface. Existence fragments into pieces that no longer connect properly.",
                "The body does not function normally. Yesterday merges with tomorrow in ways that erase today completely. They have been watching through the cameras in the walls. Water flows through rivers carrying sediment downstream constantly. Bones ache with pressure from inside pushing against muscle. Reality bends warps twists into configurations beyond normal perception. Resources drain in invisible ways. Memories fragment scatter lose their sequence their order their meaning. The patterns in the static carry messages I can decode. Roots grow deep underground spreading through soil and minerals.",
            ],
            "concentration": [
                "Focus scatters in multiple directions. Blood moves through vessels pulsing throbbing in strange rhythms. Consciousness splits divides separates into multiple streams simultaneously. Time moves strangely stopping starting skipping jumping unpredictably. Surveillance networks monitor my thoughts through the wires. Birds migrate south following ancient paths through the sky. Too many channels play at once. Breath catches in lungs shallow tight restricted compressed. Identity dissolves merges with something larger undefined formless. The past echoes forward while the future reaches backward intersecting. Frequencies in the air contain instructions for them.",
                "Attention moves to things others cannot perceive. Clouds drift across the horizon changing shape dissolving reforming. Eyes see shapes that blur dissolve reform into other shapes. Meaning escapes understanding slips away before it can be grasped. Moments collapse into each other past present future overlapping. The signals from the tower are transmitting information about me. The interference is too strong. Leaves fall from branches and scatter across the ground beneath. Skin tingles with electrical sensations crawling underneath the surface. Existence fragments into pieces that no longer connect properly.",
            ],
            "anxiety": [
                "Fear exists but not about normal things. Yesterday merges with tomorrow in ways that erase today completely. They have been watching through the cameras in the walls. Water flows through rivers carrying sediment downstream constantly. Bones ache with pressure from inside pushing against muscle. Reality bends warps twists into configurations beyond normal perception. The concerns are about fundamental things. Memories fragment scatter lose their sequence their order their meaning. The patterns in the static carry messages I can decode. Roots grow deep underground spreading through soil and minerals. Blood moves through vessels pulsing throbbing in strange rhythms.",
                "Anxiety does not capture the experience. Consciousness splits divides separates into multiple streams simultaneously. Time moves strangely stopping starting skipping jumping unpredictably. Surveillance networks monitor my thoughts through the wires. Birds migrate south following ancient paths through the sky. Breath catches in lungs shallow tight restricted compressed. The fear is deeper more fundamental. Identity dissolves merges with something larger undefined formless. The past echoes forward while the future reaches backward intersecting. Frequencies in the air contain instructions for them. Clouds drift across the horizon changing shape dissolving reforming.",
            ],
            "substances": [
                "Nothing artificial enters the system. Eyes see shapes that blur dissolve reform into other shapes. Meaning escapes understanding slips away before it can be grasped. Moments collapse into each other past present future overlapping. The signals from the tower are transmitting information about me. Leaves fall from branches and scatter across the ground beneath. Clarity must be maintained. Skin tingles with electrical sensations crawling underneath the surface. Existence fragments into pieces that no longer connect properly. Yesterday merges with tomorrow in ways that erase today completely.",
                "Perception must remain unaltered. They have been watching through the cameras in the walls. Water flows through rivers carrying sediment downstream constantly. Bones ache with pressure from inside pushing against muscle. Reality bends warps twists into configurations beyond normal perception. Memories fragment scatter lose their sequence their order their meaning. Interference would cloud what must be seen. The patterns in the static carry messages I can decode. Roots grow deep underground spreading through soil and minerals. Blood moves through vessels pulsing throbbing in strange rhythms.",
            ],
            "closing": [
                "Words have been attempted. Consciousness splits divides separates into multiple streams simultaneously. Time moves strangely stopping starting skipping jumping unpredictably. Surveillance networks monitor my thoughts through the wires. Birds migrate south following ancient paths through the sky. Breath catches in lungs shallow tight restricted compressed. Understanding may not transfer. Identity dissolves merges with something larger undefined formless. The past echoes forward while the future reaches backward intersecting. Frequencies in the air contain instructions for them.",
                "Communication was tried. Clouds drift across the horizon changing shape dissolving reforming. Eyes see shapes that blur dissolve reform into other shapes. Meaning escapes understanding slips away before it can be grasped. Moments collapse into each other past present future overlapping. The signals from the tower are transmitting information about me. The bridge between minds may be broken. Leaves fall from branches and scatter across the ground beneath. Skin tingles with electrical sensations crawling underneath the surface.",
            ],
        }
        
        return random.choice(responses.get(question_type, ["Things are difficult to explain. The signals transmit constantly. Water flows downstream. Bones ache. Reality bends. Time fragments."]))
    
    def generate(self, name: str, notes: str = "") -> Conversation:
        """Generate conversation, resetting cluster tracking."""
        self.used_clusters = []
        return super().generate(name, notes)


def generate_schizophrenia_conversations(
    count: int = 5,
    name_prefix: str = "schizophrenia_synthetic",
) -> list[Conversation]:
    """Generate multiple schizophrenia conversations."""
    generator = SchizophreniaGenerator()
    return generator.generate_batch(count, name_prefix)
