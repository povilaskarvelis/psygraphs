"""
Mania Conversation Generator

Generates synthetic clinical interviews demonstrating speech patterns
characteristic of manic episodes in bipolar disorder, based on literature:

Structural Graph Signature (expected):
- HIGH LCC: Well-connected despite rapid changes
- HIGH LSC: Strong recursive loops (returns to topics)
- HIGH L2/L3: Many recurrence loops (flight of ideas WITH return)
- HIGH density: Dense interconnections between concepts

Speech Patterns Implemented:
- Pressured speech: Rapid, voluminous, hard to interrupt
- Flight of ideas: Quick topic shifts WITH loose connections
- Tangentiality with RETURN: Digresses but circles back (key for loops)
- Grandiosity: Inflated self-importance, big plans
- Racing thoughts: Too many ideas at once
- Topic recycling: Returns to same exciting ideas (creates loops)
"""

import random
from psygraphs.synthetic.base import (
    ConversationGenerator,
    Conversation,
)


# Key topics that will be revisited (creates L2/L3 loops)
RECURRING_TOPICS = [
    "energy", "ideas", "business", "genius", "success", "money",
    "amazing", "incredible", "project", "brilliant", "power",
]


class ManiaGenerator(ConversationGenerator):
    """
    Generates conversations with manic speech patterns.
    
    Creates transcripts that exhibit:
    - High recurrence (returning to exciting topics = high L2/L3)
    - Flight of ideas with return (creates strong loops = high LSC)
    - Pressured speech (high word count)
    - Dense vocabulary connections
    
    Example:
        >>> gen = ManiaGenerator()
        >>> conv = gen.generate("mania_001")
        >>> print(conv.content[:500])
    """
    
    def __init__(self):
        super().__init__(
            disorder="Bipolar Disorder - Manic Episode",
            structural_signature="recursive",
            semantic_signature="high_connectivity",
        )
    
    def generate_response(
        self,
        question_type: str,
        question: str,
    ) -> str:
        """Generate mania-pattern response with pressured speech and topic recycling."""
        return self._get_base_response(question_type)
    
    def _get_base_response(self, question_type: str) -> str:
        """Get longer pressured speech responses with recurring topics."""
        
        responses = {
            "opening": [
                "I feel amazing! I feel incredible! I have so much energy! I have never felt this much energy in my life! I have so many ideas! My ideas are incredible! I feel like I have unlimited energy! I feel powerful! I feel like I can do anything! I have been working on this amazing project! This project is going to be huge! I have so much energy for this project! I feel incredible! I feel amazing! I have never felt more alive! I have so much energy!",
                "Fantastic! I feel fantastic! I feel incredible! I have so much energy! I have been up all night working on my ideas! My ideas are brilliant! I have brilliant ideas! I feel like a genius! I am a genius! I have genius level ideas! I feel amazing! I have so much energy! I feel powerful! I feel incredible! My ideas are incredible! I have energy like never before! I feel like I can change the world! My ideas will change the world!",
            ],
            "symptoms_general": [
                "Symptoms? I don't have symptoms! I have gifts! I have incredible gifts! I have so much energy! I have amazing ideas! My ideas are brilliant! I am working on this business idea! This business idea is incredible! It will make millions! I have the energy to make millions! I feel powerful! I feel amazing! I have genius ideas! I am a genius! I have started three projects this week! Three amazing projects! I have the energy for ten projects! I feel incredible! My energy is incredible! My ideas are incredible! I am going to be successful! I am going to be incredibly successful! I have never felt more alive! I have so much energy! I have so many ideas! This is not a problem! This is a gift! I have incredible gifts!",
                "What symptoms? I feel amazing! I feel better than ever! I have so much energy! I have incredible energy! I have been working nonstop! I have so many ideas! My ideas are brilliant! I am a genius! I feel like a genius! I have genius level ideas! I am working on this incredible project! This project is amazing! I have the energy to work on a hundred projects! I feel powerful! I feel incredible! I feel amazing! My ideas will make me rich! I will be incredibly successful! I have the energy for success! I have the ideas for success! I have never felt better! I have so much energy! I feel incredible!",
            ],
            "duration": [
                "This started maybe a week ago! Maybe two weeks! Time moves differently when you have this much energy! I have so much energy! I have been productive! So productive! I have done more in a week than most people do in a year! I have incredible energy! I have incredible ideas! I started my business idea! I wrote part of my book! My book is going to be incredible! I have so many ideas for my book! I have energy to write a hundred books! I feel amazing! I feel powerful! I feel like time is irrelevant when you have this much energy! I have so much energy! I have so many ideas! Every day I have more ideas! Every day I have more energy!",
                "Recently! Very recently! And it is the best thing that ever happened to me! I have so much energy! I have never had this much energy! I feel incredible! I feel amazing! I have been working on my ideas! My ideas are brilliant! I am a genius! I have genius energy! I have genius ideas! Time feels different now! I feel like I can do anything! I have energy to do anything! I have ideas for everything! I have started so many projects! My projects are incredible! I have incredible energy for my incredible projects! I feel powerful! I feel amazing!",
            ],
            "frequency": [
                "All the time! Constantly! I feel this energy constantly! I have energy all the time! My ideas come all the time! I have ideas nonstop! I feel amazing all the time! I feel incredible constantly! The energy never stops! The ideas never stop! I feel powerful all day! I feel incredible all day! I wake up with energy! I have energy all day! I have energy all night! I don't need sleep! I have too much energy to sleep! I have too many ideas to sleep! I feel amazing! I feel incredible! The energy is constant! The ideas are constant! I am constantly brilliant! I am constantly productive! I feel powerful constantly!",
                "Every second! Every minute! I feel this incredible energy every moment! I have ideas every moment! My brain is constantly generating ideas! Brilliant ideas! Genius ideas! I feel amazing constantly! I feel incredible all the time! The energy flows constantly! I feel powerful all the time! I have so much energy! I have so many ideas! They never stop! The energy never stops! The ideas never stop! I am constantly working on projects! Incredible projects! I feel amazing! I feel incredible! This is constant! This is nonstop! I have nonstop energy! I have nonstop ideas!",
            ],
            "impact": [
                "Impact! Huge impact! I am having a huge impact! I am changing the world! My ideas will change the world! My business ideas will make millions! I have incredible ideas! I have incredible energy! Yes my wife left but she couldn't handle my energy! She couldn't understand my genius! I have genius ideas! I spent money but I invested in my ideas! My ideas are worth millions! I have energy to make millions! I lost my job but they were holding me back! I have bigger ideas! Better ideas! I have incredible energy for my ideas! I feel powerful! I feel incredible! I am going to be hugely successful! My impact will be huge! I have so much energy! I have so many ideas!",
                "Amazing impact! I am doing amazing things! I have incredible ideas! I am working on incredible projects! My projects will be huge! I have the energy for huge projects! Yes some people don't understand! They don't understand my energy! They don't understand my ideas! My ideas are brilliant! I am a genius! I have genius energy! I have lost some things but I will gain so much more! I will be incredibly successful! I have the energy for incredible success! I have the ideas for incredible success! I feel powerful! I feel amazing! I feel incredible! My impact is going to be incredible!",
            ],
            "sleep": [
                "Sleep? Who needs sleep? I have too much energy to sleep! I have too many ideas to sleep! I sleep maybe two hours! I sleep maybe one hour! I feel incredible! I feel more energy with less sleep! I wake up with ideas! I go to bed with ideas! I have ideas all night! I work all night! I have energy all night! Sleep is wasted time! I could be working on my ideas! My brilliant ideas! I have so much energy! I don't need sleep! My body has transcended sleep! I have incredible energy without sleep! I feel amazing! I feel powerful! I have genius energy! I have genius ideas! Sleep would just slow me down! I have too much energy to slow down!",
                "I barely sleep! I don't need sleep! I have too much energy for sleep! I have too many ideas for sleep! I sleep an hour maybe! I wake up with more energy! I wake up with more ideas! I feel incredible! I feel amazing! I have never needed less sleep! I have never had more energy! I work through the night! I have ideas through the night! I feel powerful! I feel incredible! My energy is incredible! My ideas are incredible! Sleep is for people without energy! Sleep is for people without ideas! I have infinite energy! I have infinite ideas!",
            ],
            "mood": [
                "Amazing! Incredible! My mood is incredible! I feel amazing! I feel powerful! I feel like I can do anything! I feel euphoric! I feel incredible euphoria! I have so much energy! I am so happy! I am so excited! I have never felt this good! I feel like a genius! I am a genius! I have genius ideas! My mood is incredible! I feel incredible! I feel amazing! I feel powerful! Sometimes I get irritated when people can't keep up! They don't have my energy! They don't have my ideas! But mostly I feel incredible! I feel amazing! I feel powerful! I feel euphoric! My mood is fantastic!",
                "Phenomenal! My mood is phenomenal! I feel incredible! I feel amazing! I feel on top of the world! I have so much energy! I feel powerful! I feel like I can conquer anything! I am so happy! I am so excited about my ideas! My ideas are brilliant! I feel like a genius! I am a genius! I have genius energy! I feel euphoric! I feel incredible euphoria! My mood has never been better! I feel amazing! I feel powerful! I feel incredible! Sometimes people annoy me when they can't understand! They don't have my energy! They don't have my brilliance! But I feel incredible! I feel amazing!",
            ],
            "energy": [
                "Unlimited! My energy is unlimited! I have incredible energy! I have never had this much energy! I feel powerful! I feel amazing! I feel like I could run a marathon! I could run ten marathons! I have energy for everything! I have energy for my ideas! My brilliant ideas! I have energy to change the world! I feel incredible! My energy is incredible! I don't get tired! I have too much energy to get tired! I feel powerful! I feel amazing! I feel like I am plugged into the universe! I have universal energy! I have incredible energy! I have unlimited energy! I feel incredible! I feel amazing! I feel powerful!",
                "Infinite! My energy is infinite! I have never felt this much energy! I feel incredible! I feel amazing! I feel powerful! I have energy for everything! I have energy for all my ideas! My ideas are incredible! I have incredible energy for my incredible ideas! I could do anything! I have the energy to do anything! I feel like I am vibrating with energy! I have so much energy! I feel powerful! I feel amazing! My energy never stops! I have constant energy! I have incredible constant energy! I feel incredible! I feel amazing! I feel powerful!",
            ],
            "concentration": [
                "Incredible! My concentration is incredible! My mind is sharper than ever! I am thinking of a hundred things at once! I have a hundred ideas at once! I can focus on everything! I have the energy to focus on everything! My brain is incredible! My ideas are incredible! I am making connections! Brilliant connections! I am a genius! I have genius concentration! I can think of so many things! I have so many ideas! My focus is on everything! I have energy for everything! I feel incredible! I feel powerful! I feel like my brain has been upgraded! I have upgraded concentration! I have incredible concentration!",
                "Amazing! I can concentrate on everything! I have so many ideas! I can focus on all of them! My brain is incredible! My ideas are incredible! I am thinking faster than ever! I have so many thoughts! So many brilliant thoughts! I am a genius! I have genius thoughts! I have genius concentration! I can multitask like never before! I have energy for everything! I feel incredible! I feel powerful! My concentration is incredible! My ideas are incredible! I am making incredible connections! I feel amazing! I feel powerful! I have so much mental energy!",
            ],
            "anxiety": [
                "Anxious? No! I feel incredible! I feel powerful! I feel amazing! I have so much energy! What is there to be anxious about? I am going to be successful! I have incredible ideas! I have incredible energy! I feel confident! I feel powerful! Sometimes I get frustrated! People don't move fast enough! They don't have my energy! They don't understand my ideas! But I am not anxious! I am excited! I am so excited about my ideas! I have incredible ideas! I have incredible energy! I feel amazing! I feel powerful! I feel incredible! I am going to succeed! I have the energy to succeed! I have the ideas to succeed!",
                "No anxiety! I feel incredible! I feel powerful! I feel invincible! I have so much energy! I have so many ideas! My ideas are brilliant! I am a genius! What could I be anxious about? I am going to be hugely successful! I have incredible energy! I have incredible ideas! I feel amazing! I feel powerful! Sometimes people frustrate me! They are too slow! They don't have my energy! But that is not anxiety! That is drive! I have incredible drive! I have incredible energy! I feel amazing! I feel incredible! I feel powerful!",
            ],
            "substances": [
                "No! I don't need substances! I am high on life! I am high on energy! I have incredible natural energy! My brain is incredible! My ideas are incredible! I don't need anything artificial! This is all me! This is my natural genius! I have genius energy! I have genius ideas! I feel incredible! I feel amazing! I feel powerful! My energy is natural! My brilliance is natural! I don't need help feeling this way! I feel incredible naturally! I have incredible natural energy! I have incredible natural ideas! I feel amazing! I feel powerful!",
                "Nothing! I don't need anything! I have incredible natural energy! I feel amazing naturally! I feel incredible naturally! My brain is producing this! My genius brain! I have genius ideas! I have genius energy! I don't need substances! I am high on my own brilliance! I feel incredible! I feel powerful! I feel amazing! This is natural! This is my natural state! I have finally unlocked my potential! I have incredible potential! I have incredible energy! I feel amazing! I feel powerful! I feel incredible!",
            ],
            "closing": [
                "Thank you! This was great! I have so many ideas to share! I feel incredible! I feel amazing! You should hear about my ideas! My ideas are brilliant! I am working on incredible projects! I have so much energy! I have so many ideas! I feel powerful! Here is my contact information! Actually I gave it all out! I will send you details! I have incredible ideas! I feel amazing! I have to go! I have so much to do! I have so much energy! I have so many ideas! Great talking to you! I feel incredible!",
                "Great! I feel great! Thank you! I have so much energy! I have so many ideas! I should tell you about my projects! My projects are incredible! I am a genius! I have genius ideas! I feel amazing! I feel powerful! I have to run! So much to do! So many ideas! So much energy! I feel incredible! Contact me about my ideas! My brilliant ideas! I feel amazing! I feel powerful! So much energy! So many ideas! Thank you! I feel incredible!",
            ],
        }
        
        return random.choice(responses.get(question_type, ["I feel incredible! I have so much energy! I have so many ideas!"]))
    
    def generate(self, name: str, notes: str = "") -> Conversation:
        """Generate conversation."""
        return super().generate(name, notes)


def generate_mania_conversations(
    count: int = 5,
    name_prefix: str = "mania_synthetic",
) -> list[Conversation]:
    """Generate multiple mania conversations."""
    generator = ManiaGenerator()
    return generator.generate_batch(count, name_prefix)
