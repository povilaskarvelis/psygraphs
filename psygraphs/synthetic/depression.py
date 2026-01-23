"""
Depression Conversation Generator

Generates synthetic clinical interviews demonstrating speech patterns
characteristic of major depressive disorder, based on literature:

Structural Graph Signature (expected):
- HIGH LCC: Connected but restricted vocabulary
- HIGH LSC: Returns to same negative themes repeatedly (rumination)
- MEDIUM-HIGH L2/L3: Circular thinking, returns to negative themes
- HIGH recurrence: Same words/themes repeated

Semantic Graph Signature:
- HIGH self-centrality: "I", "me", "my" highly central
- HIGH negative affect centrality: Negative words prominent
- LOW semantic variability: Restricted themes

Speech Patterns Implemented:
- Rumination: Returns repeatedly to negative themes (creates loops)
- Self-focused negative content: Heavy use of I + negative affect
- Restricted vocabulary: Same words used repeatedly
- Psychomotor retardation: Pauses, hesitations
- Hopelessness/worthlessness themes
"""

import random
from psygraphs.synthetic.base import (
    ConversationGenerator,
    Conversation,
    add_hesitations,
)


# Core negative vocabulary that will be repeated (creates graph loops)
CORE_NEGATIVE_WORDS = [
    "worthless", "empty", "hopeless", "tired", "sad", "nothing",
    "failing", "burden", "exhausted", "pointless", "wrong", "broken",
]

# Self-focused phrases with high "I" content
SELF_STATEMENTS = [
    "I feel", "I am", "I can't", "I don't", "I keep", "I always",
    "I never", "I hate", "I think", "I know", "I wish", "I used to",
]


class DepressionGenerator(ConversationGenerator):
    """
    Generates conversations with depressive speech patterns.
    
    Creates transcripts that exhibit:
    - High recurrence (returning to same negative themes = high L2/L3)
    - Restricted vocabulary (limited word variety)
    - Self-focused content (high "I" centrality)
    - Rumination patterns (circular thinking)
    
    Example:
        >>> gen = DepressionGenerator()
        >>> conv = gen.generate("depression_001")
        >>> print(conv.content[:500])
    """
    
    def __init__(self):
        super().__init__(
            disorder="Major Depressive Disorder",
            structural_signature="rigid",
            semantic_signature="self_focused",
        )
        self.negative_themes = []  # Track for rumination
    
    def generate_response(
        self,
        question_type: str,
        question: str,
    ) -> str:
        """Generate depression-pattern response with rumination and self-focus."""
        
        base = self._get_base_response(question_type)
        response = add_hesitations(base, probability=0.15)
        
        return response
    
    def _get_base_response(self, question_type: str) -> str:
        """Get longer, ruminative response content."""
        
        responses = {
            "opening": [
                "I don't know... not good. I feel tired all the time. I feel worthless. I don't know why I feel this way but I feel empty inside. Everything feels empty. I feel like nothing matters anymore.",
                "I feel... I feel tired. So tired. I feel like I can't do anything right. I feel worthless most days. I keep thinking about how worthless I am. I feel empty. I don't feel anything good anymore.",
            ],
            "symptoms_general": [
                "I feel sad all the time. I feel so sad. I wake up feeling sad and I go to sleep feeling sad. I feel worthless. I keep thinking I am worthless. I can't stop thinking about how worthless I am. I feel like a burden to everyone. I feel empty inside. Everything feels pointless. I feel hopeless. I feel like nothing will ever change. I am so tired of feeling this way but I feel trapped. I feel like I am failing at everything. I feel like I keep failing. I always fail. I am a failure. I feel so hopeless and worthless and empty.",
                "I don't know where to start. I feel terrible. I feel sad all the time. I feel empty. I feel nothing. Well, I feel sadness. I feel worthless. I keep thinking I am worthless. I think about how worthless I am constantly. I feel like a burden. I feel like I burden everyone around me. I am exhausted. I feel so exhausted all the time. I feel tired even when I sleep. I feel hopeless. I feel like nothing helps. Nothing will help. I feel trapped. I feel stuck in this empty worthless feeling.",
            ],
            "duration": [
                "I don't know... a long time. Months I think. I feel like I have felt this way forever. I can't remember not feeling this way. I feel like I have always felt worthless. I have always felt empty. Every day feels the same. I wake up feeling sad. I feel sad all day. I go to sleep feeling sad. The days blur together. I feel stuck. I feel trapped in this feeling. I feel like it will never end. I feel hopeless about it ever changing. I feel worthless for not being able to fix myself.",
                "Months. Maybe longer. I feel like I have been feeling this way forever. I feel stuck. I feel trapped. Every day I feel sad. Every day I feel worthless. Every day I feel empty. I can't remember feeling different. I can't remember feeling happy. I feel like this is just who I am now. I feel broken. I feel worthless. I feel like I will always feel this way. I feel hopeless.",
            ],
            "frequency": [
                "All the time. Every day. I feel sad every single day. I feel worthless every day. I wake up and I feel empty. I go through the day feeling empty. I feel nothing. I feel sad. I feel worthless. It never stops. The thoughts never stop. I keep thinking I am worthless. I keep feeling like a burden. I keep feeling hopeless. It is constant. I feel it constantly. I feel sad constantly. I feel empty constantly. I feel worthless constantly.",
                "Constantly. I feel this way constantly. I feel sad all the time. I feel empty all the time. I feel worthless all the time. There is no break from it. I feel it when I wake up. I feel it all day. I feel it when I try to sleep. I feel sad. I feel so sad. I feel worthless. I feel so worthless. It never goes away. I feel trapped in it. I feel hopeless. I feel like it will always be this way.",
            ],
            "impact": [
                "Everything. I feel like I have lost everything. I can't work. I feel too worthless to work. I feel like a failure at work. I feel like I am failing at everything. I feel like I am failing my family. I feel like a burden to my family. I feel like everyone would be better off without me. I feel worthless. I feel like I contribute nothing. I feel empty. I can't enjoy anything. I feel nothing. I feel sad. I used to enjoy things but I feel nothing now. I feel broken. I feel hopeless. I feel like I keep failing and failing and I am worthless.",
                "I feel like I have ruined everything. I can't function. I feel too tired to function. I feel too worthless to try. I feel like I keep disappointing everyone. I feel like a burden to everyone around me. I feel like I am failing as a person. I feel worthless. I feel empty. I can't do simple things. I feel exhausted just existing. I feel hopeless. I feel like nothing I do matters. I feel sad all the time. I feel worthless all the time. I am so tired of feeling this way but I feel trapped.",
            ],
            "sleep": [
                "I sleep too much but I still feel tired. I feel exhausted all the time. I sleep and I wake up tired. I feel tired. I feel so tired. Sometimes I can't sleep because I keep thinking. I keep thinking about how worthless I am. I keep thinking about all my failures. I lie awake feeling sad. I lie awake feeling empty. I lie awake feeling worthless. And then I oversleep and I still feel tired. I still feel exhausted. I still feel empty and sad and worthless. Sleep doesn't help. Nothing helps. I feel hopeless.",
                "Terrible. I feel tired all the time. I sleep too much and I feel tired. I can't sleep sometimes because I feel anxious and worthless. I think about how worthless I am. I think about how I am failing. I feel sad. I feel empty. I lie there feeling empty. Even when I sleep I feel exhausted when I wake up. I feel drained. I feel tired of being tired. I feel hopeless. I feel like even sleep doesn't help me. Nothing helps me. I feel worthless.",
            ],
            "mood": [
                "Sad. I feel sad. I feel so sad. I feel sad all the time. I feel empty. I feel nothing good. I feel worthless. I feel so worthless. I hate feeling this way. I feel like I am broken. I feel hopeless. I feel like I will always feel this way. I feel trapped in sadness. I feel trapped in emptiness. I feel trapped feeling worthless. I used to feel happy sometimes. I don't feel happy anymore. I feel nothing. I feel sad. I feel empty. I feel worthless. That's all I feel.",
                "Low. I feel so low. I feel sad. I feel empty. I feel worthless. I feel all of these things all the time. I feel like I am sinking. I feel like I keep sinking deeper into this sadness. I feel hopeless. I feel like nothing will ever be better. I feel trapped. I hate myself. I feel like I hate myself. I feel worthless. I feel like I am worthless. I feel sad about feeling sad. I feel hopeless about feeling hopeless. I feel stuck in this darkness. I feel empty inside.",
            ],
            "energy": [
                "None. I feel like I have no energy. I feel exhausted. I feel tired all the time. I feel drained. Getting up takes everything I have. I feel like even existing is exhausting. I feel too tired to do anything. I feel worthless because I can't do anything. I feel like a failure because I am so tired. I feel empty. I feel like I have nothing inside. I feel depleted. I feel sad about being so tired. I feel hopeless about ever having energy again. I feel worthless.",
                "I feel exhausted. I feel so exhausted. I feel tired all the time. I feel like I have no energy at all. I feel empty. I feel drained. I feel like everything takes so much effort. I feel too tired to try. I feel worthless because I can't do basic things. I feel like a burden because I am so tired. I feel sad. I feel hopeless. I feel like I will always be this tired. I feel stuck being exhausted. I feel worthless and tired and empty.",
            ],
            "concentration": [
                "I can't concentrate. I feel like my brain doesn't work. I feel foggy. I feel like I can't think. I try to focus but I keep thinking about how worthless I am. I keep thinking about how I am failing. I feel distracted by sadness. I feel distracted by emptiness. I feel like I can't hold onto thoughts. I feel worthless because I can't think properly. I feel like a failure. I feel hopeless about my brain ever working again. I feel broken. I feel empty. I feel sad.",
                "Terrible. I feel like I can't focus on anything. I feel foggy. I feel like my brain is broken. I feel worthless because I can't concentrate. I used to be able to think clearly. I feel like I have lost that. I feel like I have lost everything. I feel sad. I feel empty. I try to focus but I keep thinking about negative things. I keep thinking I am worthless. I keep thinking I am failing. I feel hopeless. I feel trapped in this fog.",
            ],
            "anxiety": [
                "Sometimes I feel anxious. I feel anxious about being so worthless. I feel anxious about failing. I feel anxious about being a burden. I feel worried all the time. I feel worried I will never get better. I feel worried I will always feel this way. I feel sad and anxious. I feel empty and worried. I feel worthless and scared. I feel like I can't handle things. I feel overwhelmed. I feel hopeless about the future. I feel anxious about being so hopeless. I feel trapped.",
                "I feel anxious sometimes. But mostly I feel sad. I feel empty. I feel worthless. The anxiety comes from feeling so worthless. I feel anxious that I am a burden. I feel anxious that people hate me. I feel anxious that I will never feel better. I feel hopeless. I feel scared about feeling hopeless. I feel sad. I feel so sad and empty and worthless. I feel anxious about all of it. I feel overwhelmed by all these feelings. I feel trapped in them.",
            ],
            "substances": [
                "Sometimes I drink. I drink to feel nothing. I drink to feel something different. I feel sad when I drink too. I feel empty when I drink. I feel worthless. Drinking doesn't help. Nothing helps. I feel hopeless. I feel like I am making things worse. I feel like I am failing by drinking. I feel more worthless. I feel more sad. I feel more empty. I know I shouldn't but I feel hopeless anyway.",
                "No. I feel too tired to do anything. I feel too worthless to even do that. I feel like nothing would help anyway. I feel hopeless. I feel sad. I feel empty. I just lie there feeling worthless. I don't have the energy for anything. I feel depleted. I feel drained. I feel worthless. I feel like nothing matters. I feel like I don't matter.",
            ],
            "closing": [
                "Okay. I feel tired. I feel sad about all of this. I feel worthless for needing help. I feel like a burden for being here. I feel hopeless that anything will change. I feel empty. I feel sad. Thank you I guess. I feel worthless.",
                "Sure. I don't know if anything will help. I feel hopeless. I feel worthless. I feel like I am beyond help. I feel sad. I feel empty. I feel tired of feeling this way. I feel trapped. But okay. Thank you. I feel worthless for taking your time.",
            ],
        }
        
        return random.choice(responses.get(question_type, ["I feel sad. I feel worthless. I feel empty."]))
    
    def generate(self, name: str, notes: str = "") -> Conversation:
        """Generate conversation."""
        return super().generate(name, notes)


def generate_depression_conversations(
    count: int = 5,
    name_prefix: str = "depression_synthetic",
) -> list[Conversation]:
    """Generate multiple depression conversations."""
    generator = DepressionGenerator()
    return generator.generate_batch(count, name_prefix)
