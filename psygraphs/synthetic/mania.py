"""
Mania Conversation Generator

Generates synthetic clinical interviews demonstrating speech patterns
characteristic of manic episodes in bipolar disorder, based on literature:

Structural Graph Signature (expected):
- HIGH LCC: Well-connected despite rapid changes
- HIGH LSC: Strong recursive loops (returns to topics)
- HIGH L2/L3: Many recurrence loops (flight of ideas with return)
- HIGH density: Dense interconnections between concepts

Speech Patterns Implemented:
- Pressured speech: Rapid, voluminous, hard to interrupt
- Flight of ideas: Quick topic shifts with loose connections
- Tangentiality with return: Digresses but circles back
- Grandiosity: Inflated self-importance, big plans
- Decreased need for sleep: Mentions high energy without rest
- Racing thoughts: Too many ideas at once
"""

import random
from psygraphs.synthetic.base import (
    ConversationGenerator,
    Conversation,
    add_hesitations,
    repeat_phrase,
)


# Grandiose themes and ideas
GRANDIOSE_IDEAS = [
    "my incredible business idea that will change everything",
    "the book I'm writing that will revolutionize psychology",
    "my plan to solve climate change single-handedly",
    "the connections I've made with important people",
    "my artistic genius that nobody appreciates yet",
    "the invention I'm working on worth millions",
    "my ability to understand things others can't",
    "the movement I'm going to start",
]

# Topics for flight of ideas (loose connections)
FLIGHT_TOPICS = [
    ("energy", "electricity", "Tesla", "genius", "misunderstood"),
    ("sleep", "dreams", "creativity", "art", "masterpiece"),
    ("ideas", "innovation", "billions", "success", "destiny"),
    ("talking", "communication", "connection", "networking", "power"),
    ("fast", "speed", "racing", "winning", "champion"),
    ("bright", "light", "sun", "solar", "energy", "power"),
]

# Connector phrases that loop back
LOOP_CONNECTORS = [
    "which reminds me",
    "speaking of which",
    "and that connects to",
    "going back to what I said about",
    "as I was saying about",
    "and like I mentioned earlier",
    "but anyway back to",
]


class ManiaGenerator(ConversationGenerator):
    """
    Generates conversations with manic speech patterns.
    
    Creates transcripts that exhibit:
    - High recurrence (high L2/L3 in structural graph)
    - Flight of ideas with return (high LSC)
    - Pressured speech (high word count)
    - Grandiosity and racing thoughts
    
    Example:
        >>> gen = ManiaGenerator()
        >>> conv = gen.generate("mania_001")
        >>> print(conv.content[:500])
    """
    
    def __init__(
        self,
        verbosity_multiplier: float = 2.5,
        flight_rate: float = 0.5,
        loop_rate: float = 0.4,
        grandiosity_rate: float = 0.3,
    ):
        """
        Initialize the generator.
        
        Args:
            verbosity_multiplier: How much longer responses are
            flight_rate: Probability of flight of ideas
            loop_rate: Probability of looping back to earlier topic
            grandiosity_rate: Probability of grandiose content
        """
        super().__init__(
            disorder="Bipolar Disorder - Manic Episode",
            structural_signature="recursive",
            semantic_signature="high_connectivity",
        )
        self.verbosity_multiplier = verbosity_multiplier
        self.flight_rate = flight_rate
        self.loop_rate = loop_rate
        self.grandiosity_rate = grandiosity_rate
        self.mentioned_topics = []  # Track for looping back
    
    def generate_response(
        self,
        question_type: str,
        question: str,
    ) -> str:
        """Generate mania-pattern response."""
        
        # Get base response content
        base = self._get_base_response(question_type)
        
        # Apply manic patterns
        response = self._apply_patterns(base, question_type)
        
        # Add pressured speech markers
        response = self._add_pressure_markers(response)
        
        return response
    
    def _get_base_response(self, question_type: str) -> str:
        """Get base response content for question type."""
        
        responses = {
            "opening": [
                "I'm fantastic! Better than fantastic actually - I'm incredible! I've never felt this good in my entire life!",
                "Great! Amazing! So much energy! I've been up all night working on this incredible project and I feel wonderful!",
                "Wonderful, absolutely wonderful! Do you have any idea how many ideas I've had just this morning? It's incredible!",
            ],
            "symptoms_general": [
                "Symptoms? I don't have symptoms - I have GIFTS! I've never been more productive, more creative, more alive! I've started three businesses this week, written half a novel, and I'm planning a revolution!",
                "The only 'symptom' is that I finally see clearly! My mind is racing with brilliant ideas - I can barely write them down fast enough! Everyone else is moving in slow motion!",
                "I mean, if being a genius is a symptom then sure! I've been making connections others can't see, understanding things on a deeper level, it's like I've been upgraded!",
            ],
            "duration": [
                "This started maybe a week ago but it feels like I've been reborn! Time moves differently when you're this productive - I've accomplished more in a week than most people do in a year!",
                "Days? Weeks? Who's counting! Every moment is so full of potential and opportunity that time has become irrelevant! The important thing is what I'm DOING!",
                "Recently! And it's the best thing that ever happened! Though honestly I wonder if I've always been capable of this and just didn't know!",
            ],
            "frequency": [
                "All the time! 24/7! I don't need breaks! The ideas keep coming and coming - it's like a fire hose of brilliance and I just need to capture it all!",
                "Constantly! Non-stop! Why would I want it to stop? This is the best I've ever felt! I'm finally reaching my true potential!",
                "Every second of every day! And you know what? I love it! Most people dream of feeling this alive!",
            ],
            "impact": [
                "Impact? I'm IMPACTING the world! I've made so many calls, started so many projects, reached out to investors - okay yes my wife left but she couldn't keep up with my vision!",
                "Everything is amazing! Well, I did get fired but they were holding me back anyway - I'm going to start my own company that will dwarf theirs! And yes I spent some money but you have to invest in yourself!",
                "Positive impact! I mean, some people can't handle my energy - I've lost some friends, sure - but those weren't real friends if they can't support my dreams!",
            ],
            "sleep": [
                "Sleep? Who needs sleep! I've been running on maybe two hours a night and I feel INCREDIBLE! Sleep is just wasted time when you have this much to accomplish!",
                "I barely sleep and I've never felt better! My body has transcended the need for sleep - it's like I've unlocked a superpower! More hours to be productive!",
                "Hardly at all! Maybe an hour here and there but I wake up MORE energized! It's miraculous! I think I've evolved past needing normal amounts of sleep!",
            ],
            "mood": [
                "My mood is PHENOMENAL! I feel like I could conquer the world! Everything is possible! I'm happy, excited, electric - like I'm plugged into the universe!",
                "Incredible! Euphoric! On top of the world! I laugh more, I create more, I LIVE more! This is what it means to truly be alive!",
                "The best it's ever been! Though sometimes I do get irritated when people can't keep up or try to slow me down - they just don't UNDERSTAND!",
            ],
            "energy": [
                "Unlimited! Boundless! I could run a marathon right now! I've been going non-stop and I just keep going - it's like I found the secret to infinite energy!",
                "Off the charts! I've cleaned my whole house, reorganized everything, started learning Mandarin, begun a podcast - and I'm just getting started!",
                "MORE than I've ever had! My body is practically vibrating with potential! I feel like I could power a city!",
            ],
            "concentration": [
                "My mind is sharper than ever! I'm thinking of a hundred things at once - no wait, a thousand! The connections I'm making are incredible - everything relates to everything!",
                "I can focus on EVERYTHING! That's the beauty - I'm processing so much information simultaneously! Normal people can only think of one thing but I can think of dozens!",
                "Incredibly focused! Well, maybe not on one thing - but that's because I'm so capable that I can work on multiple things! It's multitasking at genius level!",
            ],
            "anxiety": [
                "Anxious? Me? Never! What's there to be anxious about when everything is going so well! The world is full of opportunity!",
                "Not at all! I mean, sometimes I get frustrated that things aren't moving fast enough or people don't get it - but that's not anxiety, that's DRIVE!",
                "I feel invincible! Anxiety is for people who doubt themselves! I KNOW I'm going to succeed at everything!",
            ],
            "substances": [
                "I don't need substances! I'm high on LIFE! My natural brain chemistry is producing better results than any drug could! Though I do drink a lot of coffee to keep up with myself!",
                "Nothing! I'm completely sober! This is all me, baby! My brain has unlocked something incredible without any chemical assistance!",
                "Nope! And I don't need them! Why would I want to alter THIS? This is perfection!",
            ],
            "closing": [
                "Thank you! This was great! You should come to my TED talk - I'm definitely going to do a TED talk! Here's my card - wait I gave out all my cards - I'll send you information about my ventures!",
                "Sure thing! Sorry if I talked a lot - there's just so much to share! Don't forget about me when I'm famous! Ha! Anyway great chat!",
                "You're welcome! Happy to share my journey! Got to run - so many things to do! Projects to start! People to meet! The world awaits!",
            ],
        }
        
        return random.choice(responses.get(question_type, ["Oh there's so much to say about that!"]))
    
    def _apply_patterns(self, text: str, question_type: str) -> str:
        """Apply manic speech patterns to text."""
        
        # Add flight of ideas
        if random.random() < self.flight_rate and question_type not in ["opening", "closing"]:
            text = self._add_flight_of_ideas(text)
        
        # Add loop back to earlier topic
        if random.random() < self.loop_rate and len(self.mentioned_topics) > 0:
            text = self._add_loop_back(text)
        
        # Add grandiosity
        if random.random() < self.grandiosity_rate:
            text = self._add_grandiosity(text)
        
        # Track topics for looping
        self._extract_topics(text)
        
        return text
    
    def _add_flight_of_ideas(self, text: str) -> str:
        """Add flight of ideas - rapid topic transitions."""
        chain = random.choice(FLIGHT_TOPICS)
        flight = " - ".join(chain[:random.randint(3, 5)])
        
        connectors = ["that reminds me of", "which makes me think of", "and speaking of"]
        connector = random.choice(connectors)
        
        return f"{text} {connector} {flight}!"
    
    def _add_loop_back(self, text: str) -> str:
        """Loop back to a previously mentioned topic."""
        if not self.mentioned_topics:
            return text
        
        topic = random.choice(self.mentioned_topics[-5:])  # Recent topics
        connector = random.choice(LOOP_CONNECTORS)
        
        return f"{text} {connector} {topic} -"
    
    def _add_grandiosity(self, text: str) -> str:
        """Add grandiose content."""
        idea = random.choice(GRANDIOSE_IDEAS)
        return f"{text} By the way, have I told you about {idea}? It's going to be HUGE!"
    
    def _extract_topics(self, text: str):
        """Extract and store topics for looping back."""
        # Simple extraction of key words
        key_words = ["business", "idea", "project", "plan", "book", "invention", 
                     "energy", "sleep", "success", "genius", "money"]
        words = text.lower().split()
        for word in words:
            if word in key_words and word not in self.mentioned_topics:
                self.mentioned_topics.append(word)
    
    def _add_pressure_markers(self, text: str) -> str:
        """Add markers of pressured speech."""
        # Add exclamation points
        text = text.replace(".", "!")
        text = text.replace("!!", "!")  # Clean up doubles
        
        # Add rushing connectors
        if random.random() < 0.3:
            rushers = ["and", "but", "so", "anyway", "plus"]
            text = f"{text} {random.choice(rushers)} -"
        
        return text
    
    def generate(
        self,
        name: str,
        notes: str = "",
    ) -> Conversation:
        """Generate conversation, resetting topic tracking."""
        self.mentioned_topics = []  # Reset for each conversation
        return super().generate(name, notes)


# Convenience function
def generate_mania_conversations(
    count: int = 5,
    name_prefix: str = "mania_synthetic",
) -> list[Conversation]:
    """
    Generate multiple mania conversations.
    
    All synthetic exemplars meet diagnostic criteria by definition.
    
    Args:
        count: Number of conversations to generate
        name_prefix: Prefix for naming
        
    Returns:
        List of Conversation objects
    """
    generator = ManiaGenerator()
    return generator.generate_batch(count, name_prefix)
