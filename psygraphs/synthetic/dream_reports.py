"""
Dream Report Generators

Generates synthetic dream report monologues demonstrating speech patterns
characteristic of different disorders. Dream reports are particularly useful
for structural analysis because they lack external visual cues, making the
narrative structure a pure proxy for thought organization.

Structural signatures in dream reports:
- Schizophrenia: Fragmented, abrupt topic shifts, bizarre elements, no return
- Mania: Grandiose themes, rapid pace, topic cycling with returns (loops)
- Depression: Sparse content, negative valence, repetitive themes (rumination)
"""

import random
from psygraphs.synthetic.monologue_base import (
    MonologueGenerator,
    Monologue,
    DREAM_ELEMENTS,
    build_dream_narrative,
    add_dream_confusion,
)
from psygraphs.synthetic.base import (
    add_hesitations,
    fragment_sentence,
)


class SchizophreniaDreamGenerator(MonologueGenerator):
    """
    Generates dream reports with schizophrenia speech patterns.
    
    Characteristics:
    - Fragmented narrative (abrupt disconnections)
    - Bizarre, illogical elements
    - Loose associations between dream segments
    - No return to previous topics (low recurrence)
    - Distinct vocabulary clusters that don't connect
    
    Expected structural signature: fragmented
    - Low-medium LCC, Low LSC, Low L2/L3, High modularity
    """
    
    def __init__(self):
        super().__init__(
            disorder="Schizophrenia",
            structural_signature="fragmented",
            semantic_signature="low_clinical",
        )
    
    # Distinct dream clusters (don't interconnect)
    CLUSTER_A = [  # Surveillance/paranoid
        "people were watching me through windows in the walls",
        "cameras followed every movement I made",
        "signals were being transmitted through the air to me",
        "shadows monitored my location constantly",
    ]
    
    CLUSTER_B = [  # Nature/transformation
        "trees grew through the floor becoming water",
        "birds turned into stones that floated upward",
        "grass became glass that reflected other dimensions",
        "clouds descended and became solid ground beneath feet",
    ]
    
    CLUSTER_C = [  # Body/dissolution
        "my hands dissolved into thousands of particles",
        "skin became transparent showing circuits inside",
        "bones shifted into new configurations",
        "blood turned to light flowing through hollow spaces",
    ]
    
    CLUSTER_D = [  # Time/reality
        "yesterday happened after tomorrow in that place",
        "clocks melted showing wrong numbers that meant something",
        "the future was already visible in broken mirrors",
        "time split into parallel streams that never reconnected",
    ]
    
    CLUSTER_E = [  # Identity/other
        "the person was me but also someone completely different",
        "faces changed into other faces continuously",
        "I was watching myself from outside my body",
        "multiple versions of existence overlapped without merging",
    ]
    
    ALL_CLUSTERS = [CLUSTER_A, CLUSTER_B, CLUSTER_C, CLUSTER_D, CLUSTER_E]
    
    def generate_content(self, content_type: str) -> str:
        """Generate fragmented dream report with loose associations."""
        if content_type == "picture_description":
            return self._generate_picture_description()
        return self._generate_dream_report()
    
    def _generate_dream_report(self) -> str:
        """Generate dream report with fragmented, disconnected content."""
        # Select segments from different clusters to create disconnection
        used_clusters = []
        segments = []
        
        # Opening
        openings = [
            "I had this dream.",
            "There was a dream last night.",
            "I was somewhere.",
        ]
        segments.append(random.choice(openings))
        
        # Add 5-7 segments from different clusters
        num_segments = random.randint(5, 7)
        for _ in range(num_segments):
            # Always try to use a different cluster
            available = [c for c in self.ALL_CLUSTERS if c not in used_clusters[-2:]]
            if not available:
                available = self.ALL_CLUSTERS
            
            cluster = random.choice(available)
            used_clusters.append(cluster)
            segment = random.choice(cluster)
            
            # Sometimes fragment the segment for derailment effect
            if random.random() < 0.3:
                segment = fragment_sentence(segment)
            
            segments.append(segment)
        
        # Abrupt transitions (no smooth connectors)
        transitions = ["Then", "And", "But", "Also", "Suddenly", ""]
        
        result = [segments[0]]
        for segment in segments[1:]:
            transition = random.choice(transitions)
            if transition:
                result.append(f"{transition} {segment}")
            else:
                result.append(segment)
        
        text = ". ".join(result) + "."
        
        # Add confusion markers
        text = add_dream_confusion(text, probability=0.2)
        
        return text
    
    def _generate_picture_description(self) -> str:
        """Generate fragmented picture description."""
        # Mix relevant and irrelevant observations with loose associations
        segments = [
            "I see a picture.",
            random.choice(self.CLUSTER_A),
            "There is a woman or something.",
            random.choice(self.CLUSTER_B),
            "Water is somewhere.",
            random.choice(self.CLUSTER_C),
            "A child or children.",
            random.choice(self.CLUSTER_D),
            "Things are happening in the image.",
            random.choice(self.CLUSTER_E),
        ]
        
        # Shuffle middle segments for more disconnection
        middle = segments[1:-1]
        random.shuffle(middle)
        segments = [segments[0]] + middle + [segments[-1]]
        
        return " ".join(segments)


class ManiaDreamGenerator(MonologueGenerator):
    """
    Generates dream reports with manic speech patterns.
    
    Characteristics:
    - Grandiose, exciting themes
    - Rapid narrative pace (pressured speech)
    - Topic cycling WITH return (creates loops)
    - High connectivity between elements
    - Many ideas packed together
    
    Expected structural signature: recursive
    - High LCC, High LSC, High L2/L3, High density
    """
    
    def __init__(self):
        super().__init__(
            disorder="Bipolar Disorder - Manic Episode",
            structural_signature="recursive",
            semantic_signature="high_connectivity",
        )
    
    # Recurring themes (will create loops through repetition)
    RECURRING_WORDS = [
        "incredible", "amazing", "flying", "power", "energy",
        "brilliant", "genius", "winning", "success", "golden",
    ]
    
    def generate_content(self, content_type: str) -> str:
        """Generate grandiose dream report with topic cycling."""
        if content_type == "picture_description":
            return self._generate_picture_description()
        return self._generate_dream_report()
    
    def _generate_dream_report(self) -> str:
        """Generate dream report with pressured speech and topic recycling."""
        
        # Grandiose dream segments that will recycle themes
        segments = [
            "I was flying! I was actually flying! It was incredible! I had these amazing wings!",
            "I could see everything from above! Everything was golden! The world was golden and incredible!",
            "I had this incredible power! I could do anything! I felt so powerful! I had amazing energy!",
            "People were cheering for me! I was giving this brilliant speech! Everyone thought I was a genius!",
            "I was winning everything! I won this incredible race! I was flying so fast! It was amazing!",
            "Then I was in this golden palace! It was incredible! I was the ruler of everything! Such power!",
            "I flew back up again! Flying is incredible! I had so much energy! I felt amazing! So powerful!",
            "Everyone wanted to hear my ideas! My brilliant ideas! I was a genius! It was amazing!",
            "I was flying over golden cities! Incredible golden cities! Everything was shining! Such incredible energy!",
            "I won again! I kept winning! Victory after victory! I was incredible! I was amazing! Such power!",
            "Back to flying! I love flying! Flying is incredible! The energy is amazing! I felt so powerful!",
        ]
        
        # Select 8-10 segments, deliberately recycling themes
        selected = random.sample(segments, min(8, len(segments)))
        # Add some segments twice to create loops
        selected.append(random.choice(segments[:3]))  # Return to flying theme
        selected.append(random.choice(segments[6:9]))  # Return to power theme
        
        # Fast transitions suggesting pressured speech
        transitions = [
            "And then", "And suddenly", "And", "Then", "And then",
            "Next thing", "And also", "Oh and", "Then suddenly",
        ]
        
        result = [selected[0]]
        for segment in selected[1:]:
            transition = random.choice(transitions)
            result.append(f"{transition} {segment}")
        
        text = " ".join(result)
        return text
    
    def _generate_picture_description(self) -> str:
        """Generate elaborate, embellished picture description."""
        segments = [
            "I see this incredible picture! There's a woman and she looks amazing!",
            "There are children doing something exciting! One is reaching up high! Incredible!",
            "The kitchen is golden! Everything looks golden and incredible!",
            "Water is flowing like a fountain! It's amazing! Like a powerful waterfall!",
            "The boy is so brave! He's climbing! He has incredible energy!",
            "This picture is brilliant! There's so much happening! So much energy!",
            "I think the woman has amazing ideas! She looks powerful! Incredible!",
            "The children are geniuses! Look at that climbing! Such incredible energy!",
            "Water everywhere like a celebration! Golden water! Amazing!",
            "This is the most incredible picture! Everything is connected! Powerful!",
        ]
        
        # Include most segments with repetitive themes
        selected = segments[:8]
        selected.append(segments[0])  # Return to woman (loop)
        selected.append(segments[4])  # Return to climbing (loop)
        
        return " ".join(selected)


class DepressionDreamGenerator(MonologueGenerator):
    """
    Generates dream reports with depressive speech patterns.
    
    Characteristics:
    - Sparse, minimal content
    - Negative valence throughout
    - Repetitive negative themes (rumination)
    - Self-focused ("I" heavy)
    - Poverty of detail
    
    Expected structural signature: rigid
    - High LCC, High LSC, Medium-High L2/L3 (rumination loops)
    """
    
    def __init__(self):
        super().__init__(
            disorder="Major Depressive Disorder",
            structural_signature="rigid",
            semantic_signature="self_focused",
        )
    
    # Recurring negative words (creates rumination loops)
    NEGATIVE_WORDS = [
        "sad", "empty", "dark", "alone", "tired", "lost",
        "worthless", "nothing", "hopeless", "stuck", "heavy",
    ]
    
    def generate_content(self, content_type: str) -> str:
        """Generate sparse, negative dream report with rumination."""
        if content_type == "picture_description":
            return self._generate_picture_description()
        return self._generate_dream_report()
    
    def _generate_dream_report(self) -> str:
        """Generate dream report with negative themes and rumination."""
        
        # Sparse, repetitive segments with heavy self-focus
        segments = [
            "I was in a dark place. I felt sad. I felt so sad.",
            "I was alone. I felt alone. Everything was empty. I felt empty.",
            "I was trying to walk but I felt so tired. I felt heavy. I felt stuck.",
            "I felt worthless. I kept feeling worthless. I was nothing.",
            "It was dark everywhere. I was lost. I felt lost and alone.",
            "I was sad. I felt so sad. I couldn't stop feeling sad.",
            "I was stuck. I couldn't move. I felt hopeless. I felt empty.",
            "Everything was dark. I was alone in the dark. I felt sad.",
            "I felt tired. So tired. I felt worthless. I felt nothing.",
            "I was lost. I felt lost. I felt alone. I felt sad and empty.",
        ]
        
        # Select fewer segments (poverty of content)
        num_segments = random.randint(4, 6)
        selected = random.sample(segments, num_segments)
        
        # Add repetition for rumination effect
        if selected:
            selected.append(selected[0])  # Return to first theme
            selected.append(random.choice(segments[:3]))  # Return to sad/alone
        
        text = " ".join(selected)
        
        # Add hesitations
        text = add_hesitations(text, probability=0.15)
        
        return text
    
    def _generate_picture_description(self) -> str:
        """Generate minimal, negative picture description."""
        segments = [
            "I see a picture. It looks sad.",
            "There's a woman. She looks tired. She looks overwhelmed.",
            "Water is overflowing. Something is wrong. Everything is going wrong.",
            "A child is going to fall. It feels hopeless. Nobody can help.",
            "The kitchen is a mess. Like my life. Everything is broken.",
            "I feel sad looking at this. It makes me feel empty.",
            "The woman can't cope. She is alone. She is tired.",
            "I feel worthless looking at this. I feel nothing.",
        ]
        
        # Select only a few (poverty of content)
        num_segments = random.randint(4, 5)
        selected = random.sample(segments, num_segments)
        
        # Add return to sad theme (rumination)
        selected.append("I feel sad. I feel so sad.")
        
        text = " ".join(selected)
        return add_hesitations(text, probability=0.12)


def generate_dream_reports(
    disorder: str,
    count: int = 5,
    name_prefix: str | None = None,
) -> list[Monologue]:
    """
    Generate dream report monologues for a specific disorder.
    
    Args:
        disorder: One of "schizophrenia", "mania", "depression"
        count: Number of dream reports to generate
        name_prefix: Optional prefix for names (defaults to disorder name)
        
    Returns:
        List of Monologue objects with dream report content
    """
    generators = {
        "schizophrenia": SchizophreniaDreamGenerator,
        "mania": ManiaDreamGenerator,
        "depression": DepressionDreamGenerator,
    }
    
    disorder_lower = disorder.lower()
    if disorder_lower not in generators:
        raise ValueError(f"Unknown disorder: {disorder}. Choose from: {list(generators.keys())}")
    
    generator = generators[disorder_lower]()
    prefix = name_prefix or f"{disorder_lower}_dream"
    
    return generator.generate_batch(count, prefix, content_type="dream_report")
