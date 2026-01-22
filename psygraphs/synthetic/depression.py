"""
Depression Conversation Generator

Generates synthetic clinical interviews demonstrating speech patterns
characteristic of major depressive disorder, based on literature:

Structural Graph Signature (expected):
- MEDIUM LCC: Somewhat connected but restricted
- LOW-MEDIUM LSC: Limited recursive patterns
- LOW L2/L3: Few recurrence loops
- MEDIUM density: Repetitive vocabulary use

Semantic Graph Signature:
- HIGH self-centrality: "I", "me", "my" highly central
- HIGH negative affect centrality: Negative words prominent
- LOW semantic variability: Restricted themes

Speech Patterns Implemented:
- Psychomotor retardation: Slow, delayed responses
- Reduced verbal output: Short, minimal answers
- Rumination: Returns to negative themes
- Self-focused negative content: I + negative affect
- Anhedonia references: Loss of pleasure
- Hopelessness/worthlessness themes
"""

import random
from psygraphs.synthetic.base import (
    ConversationGenerator,
    Conversation,
    add_hesitations,
    repeat_phrase,
)


# Self-focused negative phrases (high "I" + negative)
SELF_NEGATIVE = [
    "I can't",
    "I don't",
    "I feel worthless",
    "I'm not good enough",
    "I always fail",
    "I hate myself",
    "I'm a burden",
    "I can't do anything right",
    "I'm useless",
    "I don't matter",
]

# Hopelessness phrases
HOPELESS_PHRASES = [
    "What's the point",
    "Nothing will change",
    "It's always going to be like this",
    "Things never get better",
    "There's no hope",
    "Why bother",
    "It doesn't matter",
    "Nothing helps",
]

# Anhedonia expressions
ANHEDONIA_PHRASES = [
    "I used to enjoy that but not anymore",
    "Nothing feels good anymore",
    "I don't feel anything",
    "Things I used to love don't matter now",
    "I can't remember the last time I was happy",
    "Everything feels empty",
]

# Rumination topics
RUMINATION_TOPICS = [
    "my failures",
    "all the mistakes I've made",
    "how I've let everyone down",
    "the things I should have done differently",
    "why I'm such a failure",
    "what's wrong with me",
]


class DepressionGenerator(ConversationGenerator):
    """
    Generates conversations with depressive speech patterns.
    
    Creates transcripts that exhibit:
    - Self-focused negative content (high self-centrality)
    - Restricted vocabulary (lower semantic variability)
    - Rumination patterns (returning to negative themes)
    - Psychomotor retardation (short responses, hesitations)
    
    Example:
        >>> gen = DepressionGenerator()
        >>> conv = gen.generate("depression_001")
        >>> print(conv.content[:500])
    """
    
    def __init__(
        self,
        brevity_factor: float = 0.5,  # How much to shorten responses
        self_focus_rate: float = 0.6,
        hopelessness_rate: float = 0.4,
        rumination_rate: float = 0.3,
    ):
        """
        Initialize the generator.
        
        Args:
            brevity_factor: Response length multiplier (< 1 = shorter)
            self_focus_rate: Probability of self-focused negative content
            hopelessness_rate: Probability of hopeless content
            rumination_rate: Probability of ruminating on past themes
        """
        super().__init__(
            disorder="Major Depressive Disorder",
            structural_signature="rigid",
            semantic_signature="self_focused",
        )
        self.brevity_factor = brevity_factor
        self.self_focus_rate = self_focus_rate
        self.hopelessness_rate = hopelessness_rate
        self.rumination_rate = rumination_rate
        self.mentioned_negative = []  # Track for rumination
    
    def generate_response(
        self,
        question_type: str,
        question: str,
    ) -> str:
        """Generate depression-pattern response."""
        
        # Get base response content
        base = self._get_base_response(question_type)
        
        # Apply depressive patterns
        response = self._apply_patterns(base, question_type)
        
        # Add heavy hesitations (psychomotor retardation)
        response = add_hesitations(response, probability=0.25)
        
        # Add pauses
        response = self._add_pauses(response)
        
        return response
    
    def _get_base_response(self, question_type: str) -> str:
        """Get base response content for question type."""
        
        responses = {
            "opening": [
                "I don't know... not great.",
                "...okay, I guess. Not really.",
                "Tired. Always tired.",
            ],
            "symptoms_general": [
                "I just... I can't do anything anymore. Everything is so hard. I feel worthless all the time. I don't know what's wrong with me.",
                "I feel empty. Hopeless. Like there's no point to anything. I can't remember the last time I felt okay.",
                "It's hard to explain. I just feel... nothing. Or sadness. That's all there is.",
            ],
            "duration": [
                "Months. Maybe longer. I don't really keep track anymore. Every day feels the same.",
                "A long time. It's hard to remember when I didn't feel this way.",
                "I don't know... forever? It feels like forever.",
            ],
            "frequency": [
                "Every day. Every hour. It doesn't stop.",
                "All the time. There's no break from it.",
                "Constantly. I wake up feeling this way and go to sleep feeling this way.",
            ],
            "impact": [
                "I can't work. I can barely get out of bed. I've lost friends. I've lost everything. I'm a burden to everyone.",
                "Everything is falling apart. I'm failing at everything. I can't be the person people need me to be.",
                "I've ruined my relationships. I'm letting everyone down. I can't function.",
            ],
            "sleep": [
                "I sleep all the time but I'm still exhausted. Or I can't sleep at all. Either way, I never feel rested.",
                "Too much. I just want to sleep and not wake up. Not in a... I just mean escape.",
                "Terrible. I lie awake thinking about all my failures. Or I sleep 14 hours and still feel dead.",
            ],
            "mood": [
                "Sad. Empty. Hopeless. I don't feel anything good anymore.",
                "Low. So low. I can't remember what happy feels like.",
                "Terrible. I hate myself. I hate everything.",
            ],
            "energy": [
                "None. I have no energy. Getting up takes everything I have.",
                "Exhausted. Always exhausted. No matter how much I rest.",
                "Depleted. Empty. Like I'm running on nothing.",
            ],
            "concentration": [
                "I can't focus. I can't think. My brain is foggy all the time.",
                "Terrible. I can't read, can't watch things, can't follow conversations.",
                "I can't concentrate on anything. Except feeling bad. I'm good at that.",
            ],
            "anxiety": [
                "Sometimes. Mostly I just feel dead inside. But sometimes anxious too. About how I'm failing at everything.",
                "I worry about being a burden. About making things worse. About being worthless.",
                "Anxious about the future because it's just more of this.",
            ],
            "substances": [
                "Sometimes I drink. To feel something. Or feel nothing. I don't know.",
                "No. I can't even motivate myself to do that.",
                "Nothing helps. Not even that.",
            ],
            "closing": [
                "...okay. Thanks, I guess.",
                "I don't know if anything will help but... okay.",
                "Sure. Whatever.",
            ],
        }
        
        return random.choice(responses.get(question_type, ["I don't know."]))
    
    def _apply_patterns(self, text: str, question_type: str) -> str:
        """Apply depressive speech patterns to text."""
        
        # Add self-focused negative content
        if random.random() < self.self_focus_rate:
            self_neg = random.choice(SELF_NEGATIVE)
            text = f"{text} {self_neg}."
        
        # Add hopelessness
        if random.random() < self.hopelessness_rate:
            hopeless = random.choice(HOPELESS_PHRASES)
            text = f"{text} {hopeless}."
        
        # Add rumination (return to negative themes)
        if random.random() < self.rumination_rate and self.mentioned_negative:
            topic = random.choice(self.mentioned_negative)
            text = f"{text} I keep thinking about {topic}."
        
        # Track negative themes
        self._extract_negative_themes(text)
        
        # Occasionally add anhedonia
        if random.random() < 0.2 and question_type in ["impact", "mood", "energy"]:
            anhedonia = random.choice(ANHEDONIA_PHRASES)
            text = f"{text} {anhedonia}."
        
        return text
    
    def _extract_negative_themes(self, text: str):
        """Extract and store negative themes for rumination."""
        for topic in RUMINATION_TOPICS:
            if topic in text.lower() and topic not in self.mentioned_negative:
                self.mentioned_negative.append(topic)
                break
        
        # Also extract any "failure" or "worthless" mentions
        negative_words = ["failure", "worthless", "useless", "burden", "mistake"]
        for word in negative_words:
            if word in text.lower() and word not in self.mentioned_negative:
                self.mentioned_negative.append(word)
    
    def _add_pauses(self, text: str) -> str:
        """Add pause markers representing psychomotor retardation."""
        words = text.split()
        result = []
        
        for i, word in enumerate(words):
            if random.random() < 0.1 and i > 0:
                result.append("...")
            result.append(word)
        
        # Sometimes start with a long pause
        if random.random() < 0.3:
            return "... " + " ".join(result)
        
        return " ".join(result)
    
    def generate(
        self,
        name: str,
        notes: str = "",
    ) -> Conversation:
        """Generate conversation, resetting tracking."""
        self.mentioned_negative = []  # Reset for each conversation
        return super().generate(name, notes)


# Convenience function
def generate_depression_conversations(
    count: int = 5,
    name_prefix: str = "depression_synthetic",
) -> list[Conversation]:
    """
    Generate multiple depression conversations.
    
    All synthetic exemplars meet diagnostic criteria by definition.
    
    Args:
        count: Number of conversations to generate
        name_prefix: Prefix for naming
        
    Returns:
        List of Conversation objects
    """
    generator = DepressionGenerator()
    return generator.generate_batch(count, name_prefix)
