"""
Synthetic Conversation Generators

Generate realistic clinical interview transcripts for testing,
based on DSM-5 criteria and speech patterns from literature.

Available generators:
- SchizophreniaGenerator: Fragmented, tangential speech (low LCC)
- ManiaGenerator: Pressured, recursive speech (high LSC, L2/L3)
- DepressionGenerator: Rigid, self-focused speech (high self-centrality)
"""

from psygraphs.synthetic.base import (
    ConversationGenerator,
    Conversation,
)
from psygraphs.synthetic.schizophrenia import SchizophreniaGenerator
from psygraphs.synthetic.mania import ManiaGenerator
from psygraphs.synthetic.depression import DepressionGenerator

__all__ = [
    "ConversationGenerator",
    "Conversation",
    "SchizophreniaGenerator",
    "ManiaGenerator", 
    "DepressionGenerator",
]
