"""
Picture Description Generators (Cookie Theft Task)

Generates synthetic picture description monologues demonstrating speech patterns
characteristic of different disorders. The Cookie Theft picture is a standard
neuropsychological assessment tool where subjects describe what they see.

Key elements in the Cookie Theft picture:
- A woman washing dishes at a sink (water overflowing)
- A boy standing on a tilting stool reaching for cookies
- A girl with hand outstretched (receiving cookies)
- An open cabinet with cookie jar
- Kitchen setting with window, curtains

Structural signatures in picture descriptions:
- Schizophrenia: Tangential, irrelevant details, loose associations
- Mania: Elaborate embellishments, story invention beyond image
- Depression: Minimal description, negative interpretations, poverty of content
"""

import random
from psygraphs.synthetic.monologue_base import (
    MonologueGenerator,
    Monologue,
    COOKIE_THEFT_ELEMENTS,
)
from psygraphs.synthetic.base import (
    add_hesitations,
    fragment_sentence,
)


class SchizophreniaPictureGenerator(MonologueGenerator):
    """
    Generates Cookie Theft descriptions with schizophrenia speech patterns.
    
    Characteristics:
    - Tangential observations (goes off on unrelated topics)
    - Loose associations between elements
    - Bizarre interpretations
    - Irrelevant details emphasized
    - Poor coherence, derailment
    
    Expected structural signature: fragmented
    - Low-medium LCC, Low LSC, Low L2/L3, High modularity
    """
    
    def __init__(self):
        super().__init__(
            disorder="Schizophrenia",
            structural_signature="fragmented",
            semantic_signature="low_clinical",
        )
    
    # Tangential/irrelevant additions (creates disconnection)
    TANGENTIAL_CLUSTERS = [
        [  # Surveillance/paranoid
            "the window might have cameras watching from outside",
            "signals could be transmitting through the water pipes",
            "the curtains hide what is really happening out there",
        ],
        [  # Abstract/philosophical
            "existence manifests in patterns we cannot perceive",
            "the meaning of the image transcends normal interpretation",
            "reality in pictures differs from reality in dimensions",
        ],
        [  # Body/sensation
            "the woman's hands dissolve into the water molecules",
            "skin absorbs the moisture from the atmosphere",
            "bones feel pressure from the gravity in the room",
        ],
        [  # Time/memory
            "this moment already happened in a different timeline",
            "the past and present overlap in domestic scenes",
            "memory fragments scatter across kitchen surfaces",
        ],
    ]
    
    def generate_content(self, content_type: str) -> str:
        """Generate tangential picture description."""
        if content_type == "dream_report":
            # Delegate to dream generator style
            return self._generate_as_dream()
        return self._generate_picture_description()
    
    def _generate_picture_description(self) -> str:
        """Generate picture description with loose associations and tangents."""
        
        # Mix relevant observations with tangential content
        relevant = [
            "I see a picture",
            "There is a woman",
            "Water is somewhere",
            "Children are there",
            "A kitchen",
            "Something with cookies",
            "A stool or chair",
        ]
        
        segments = []
        used_clusters = []
        
        for obs in relevant:
            segments.append(obs)
            
            # Add tangential content from different clusters
            if random.random() < 0.6:
                available = [c for c in self.TANGENTIAL_CLUSTERS if c not in used_clusters[-1:]]
                if not available:
                    available = self.TANGENTIAL_CLUSTERS
                cluster = random.choice(available)
                used_clusters.append(cluster)
                tangent = random.choice(cluster)
                segments.append(tangent)
        
        # Shuffle to increase fragmentation
        middle = segments[1:-1]
        random.shuffle(middle)
        segments = [segments[0]] + middle + ["Things are in the picture."]
        
        # Build with abrupt transitions
        text = ". ".join(segments) + "."
        
        # Add some fragmentation
        if random.random() < 0.3:
            sentences = text.split(". ")
            fragmented = [fragment_sentence(s) if random.random() < 0.2 else s for s in sentences]
            text = ". ".join(fragmented)
        
        return text
    
    def _generate_as_dream(self) -> str:
        """Generate dream-like content using same patterns."""
        return self._generate_picture_description()


class ManiaPictureGenerator(MonologueGenerator):
    """
    Generates Cookie Theft descriptions with manic speech patterns.
    
    Characteristics:
    - Elaborate story invention beyond what's shown
    - Pressured speech (high word count)
    - Returns to exciting elements (creates loops)
    - Grandiose interpretations
    - Over-inclusive detail
    
    Expected structural signature: recursive
    - High LCC, High LSC, High L2/L3, High density
    """
    
    def __init__(self):
        super().__init__(
            disorder="Bipolar Disorder - Manic Episode",
            structural_signature="recursive",
            semantic_signature="high_connectivity",
        )
    
    def generate_content(self, content_type: str) -> str:
        """Generate elaborate, grandiose picture description."""
        if content_type == "dream_report":
            return self._generate_as_dream()
        return self._generate_picture_description()
    
    def _generate_picture_description(self) -> str:
        """Generate pressured, elaborate picture description with story invention."""
        
        segments = [
            "This is an amazing picture! Look at everything happening! So much energy!",
            "There's this incredible woman! She's doing so much! She's multitasking brilliantly!",
            "The water is flowing like a fountain! It's incredible! Water everywhere! Amazing!",
            "And these children! These brilliant children! The boy is a genius climber!",
            "He's reaching for cookies! Incredible cookies! The most amazing cookies!",
            "The stool is perfect! What incredible balance! He's so talented! Amazing!",
            "The girl is brilliant too! She knows exactly what's happening! Genius!",
            "This kitchen is amazing! Look at all the details! Everything is perfect!",
            "The window shows the most incredible day outside! Golden sunlight! Amazing!",
            "The woman is actually a brilliant inventor! She invented water recycling!",
            "Those cookies are special! They give you incredible energy! Power cookies!",
            "The boy will grow up to be a genius! I can see it! Such potential!",
            "Water flowing! Cookies reaching! Children succeeding! Incredible scene!",
            "Look at the water again! It's magical! The kitchen is magical! Amazing!",
            "The boy is reaching! Incredible reaching! The cookies are incredible!",
            "Everything connects! The water! The cookies! The genius children! Brilliant!",
        ]
        
        # Include many segments (pressured speech)
        selected = segments[:12]
        # Add returns to create loops
        selected.append(segments[2])  # Return to water
        selected.append(segments[4])  # Return to cookies
        selected.append(segments[3])  # Return to children
        
        text = " ".join(selected)
        return text
    
    def _generate_as_dream(self) -> str:
        """Generate dream-like content using same patterns."""
        return self._generate_picture_description()


class DepressionPictureGenerator(MonologueGenerator):
    """
    Generates Cookie Theft descriptions with depressive speech patterns.
    
    Characteristics:
    - Minimal description (poverty of content)
    - Negative interpretations of neutral elements
    - Self-referential negative comments
    - Sparse vocabulary, repetitive
    - Focus on negative aspects (water overflow = failure)
    
    Expected structural signature: rigid
    - High LCC, High LSC, Medium-High L2/L3 (rumination)
    """
    
    def __init__(self):
        super().__init__(
            disorder="Major Depressive Disorder",
            structural_signature="rigid",
            semantic_signature="self_focused",
        )
    
    def generate_content(self, content_type: str) -> str:
        """Generate sparse, negative picture description."""
        if content_type == "dream_report":
            return self._generate_as_dream()
        return self._generate_picture_description()
    
    def _generate_picture_description(self) -> str:
        """Generate minimal picture description with negative interpretations."""
        
        segments = [
            "I see a picture. It's a sad scene.",
            "There's a woman. She looks tired. She looks overwhelmed.",
            "Water is overflowing. She can't handle it. She's failing.",
            "Everything is going wrong. The water won't stop. She can't cope.",
            "There are children. They're taking cookies. She doesn't notice.",
            "She's too tired to notice. She's too exhausted. She can't keep up.",
            "The boy might fall. Nobody is helping. Nobody cares.",
            "It all feels hopeless. The mess keeps growing. Nothing changes.",
            "She's alone with all this. I feel sad looking at her.",
            "I feel tired just looking at this. It reminds me of feeling stuck.",
            "She feels worthless. She can't manage. She's failing.",
            "I feel empty. This picture makes me feel empty.",
        ]
        
        # Select fewer segments (poverty of content)
        num_segments = random.randint(5, 7)
        selected = random.sample(segments[:8], num_segments)
        
        # Add rumination (return to failure/sad theme)
        selected.append("She's failing. Everything is failing. I feel sad.")
        selected.append("I feel tired. I feel so tired. Like her.")
        
        text = " ".join(selected)
        
        # Add hesitations
        text = add_hesitations(text, probability=0.12)
        
        return text
    
    def _generate_as_dream(self) -> str:
        """Generate dream-like content using same patterns."""
        return self._generate_picture_description()


def generate_picture_descriptions(
    disorder: str,
    count: int = 5,
    name_prefix: str | None = None,
) -> list[Monologue]:
    """
    Generate picture description monologues for a specific disorder.
    
    Args:
        disorder: One of "schizophrenia", "mania", "depression"
        count: Number of descriptions to generate
        name_prefix: Optional prefix for names (defaults to disorder name)
        
    Returns:
        List of Monologue objects with picture description content
    """
    generators = {
        "schizophrenia": SchizophreniaPictureGenerator,
        "mania": ManiaPictureGenerator,
        "depression": DepressionPictureGenerator,
    }
    
    disorder_lower = disorder.lower()
    if disorder_lower not in generators:
        raise ValueError(f"Unknown disorder: {disorder}. Choose from: {list(generators.keys())}")
    
    generator = generators[disorder_lower]()
    prefix = name_prefix or f"{disorder_lower}_picture"
    
    return generator.generate_batch(count, prefix, content_type="picture_description")
