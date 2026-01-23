"""
Synthetic Data Generators

Generate realistic clinical interview transcripts and monologue speech samples
for testing, based on DSM-5 criteria and speech patterns from literature.

Conversation Generators (for clinical interviews):
- SchizophreniaGenerator: Fragmented, tangential speech (low LCC)
- ManiaGenerator: Pressured, recursive speech (high LSC, L2/L3)
- DepressionGenerator: Rigid, self-focused speech (high self-centrality)

Monologue Generators (for dream reports, picture descriptions):
- SchizophreniaDreamGenerator / SchizophreniaPictureGenerator
- ManiaDreamGenerator / ManiaPictureGenerator
- DepressionDreamGenerator / DepressionPictureGenerator

Convenience functions:
- generate_dream_reports(disorder, count): Generate dream report monologues
- generate_picture_descriptions(disorder, count): Generate picture descriptions
"""

from psygraphs.synthetic.base import (
    ConversationGenerator,
    Conversation,
)
from psygraphs.synthetic.schizophrenia import SchizophreniaGenerator
from psygraphs.synthetic.mania import ManiaGenerator
from psygraphs.synthetic.depression import DepressionGenerator

# Monologue generators
from psygraphs.synthetic.monologue_base import (
    MonologueGenerator,
    Monologue,
)
from psygraphs.synthetic.dream_reports import (
    SchizophreniaDreamGenerator,
    ManiaDreamGenerator,
    DepressionDreamGenerator,
    generate_dream_reports,
)
from psygraphs.synthetic.picture_descriptions import (
    SchizophreniaPictureGenerator,
    ManiaPictureGenerator,
    DepressionPictureGenerator,
    generate_picture_descriptions,
)

__all__ = [
    # Conversation generators
    "ConversationGenerator",
    "Conversation",
    "SchizophreniaGenerator",
    "ManiaGenerator", 
    "DepressionGenerator",
    # Monologue generators
    "MonologueGenerator",
    "Monologue",
    "SchizophreniaDreamGenerator",
    "ManiaDreamGenerator",
    "DepressionDreamGenerator",
    "SchizophreniaPictureGenerator",
    "ManiaPictureGenerator",
    "DepressionPictureGenerator",
    # Convenience functions
    "generate_dream_reports",
    "generate_picture_descriptions",
]
