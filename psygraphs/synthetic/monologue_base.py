"""
Base Monologue Generator

Provides the foundation for generating synthetic monologue speech samples
(e.g., dream reports, picture descriptions) that exhibit specific speech
patterns characteristic of different disorders.

Unlike conversation generators, monologue generators produce continuous
speech without interviewer turns, making them suitable for:
- Dream report analysis
- Picture description tasks (e.g., Cookie Theft)
- Free speech samples
"""

import random
from dataclasses import dataclass
from abc import ABC, abstractmethod
from typing import Literal

from psygraphs.synthetic.base import (
    add_hesitations,
    add_self_corrections,
    fragment_sentence,
    make_tangential,
    repeat_phrase,
)


@dataclass
class Monologue:
    """
    Represents a synthetic monologue speech sample.
    
    Similar to Conversation but for single-speaker data without
    interviewer turns.
    """
    name: str
    source_description: str
    diagnosis: str
    content: str
    data_type: str  # "dream_report", "picture_description", "free_speech"
    structural_signature: str = ""  # e.g., "fragmented", "recursive", "rigid"
    semantic_signature: str = ""  # e.g., "low_clinical", "self_focused"
    notes: str = ""
    
    def to_dict(self) -> dict:
        """Convert to dictionary format matching empirical data."""
        return {
            "name": self.name,
            "source_description": self.source_description,
            "diagnosis": self.diagnosis,
            "data_type": self.data_type,
            "structural_signature": self.structural_signature,
            "semantic_signature": self.semantic_signature,
            "notes": self.notes,
            "content": self.content,
        }


# Common dream elements for generating dream reports
DREAM_ELEMENTS = {
    "settings": [
        "a dark forest", "my childhood home", "a strange city",
        "an empty building", "a crowded street", "underwater",
        "a hospital", "a school", "a tall building", "a beach",
    ],
    "characters": [
        "a stranger", "my mother", "someone I knew",
        "a shadow figure", "my friend", "a child",
        "an animal", "a group of people", "someone familiar",
    ],
    "actions": [
        "running", "falling", "flying", "searching",
        "hiding", "chasing", "talking", "watching",
        "walking", "climbing", "swimming",
    ],
    "emotions": [
        "scared", "confused", "happy", "anxious",
        "calm", "angry", "sad", "curious", "lost",
    ],
    "objects": [
        "a door", "water", "a mirror", "a key",
        "a phone", "a car", "a book", "stairs",
        "a window", "a light",
    ],
}

# Cookie Theft picture elements for description tasks
COOKIE_THEFT_ELEMENTS = {
    "main_elements": [
        "a woman", "a boy", "a girl", "a stool",
        "cookies", "a cookie jar", "a kitchen",
        "a sink", "water overflowing", "dishes",
        "a window", "curtains", "the floor",
    ],
    "actions": [
        "reaching for cookies", "standing on a stool",
        "the stool is tipping", "washing dishes",
        "looking out the window", "water overflowing",
        "not paying attention", "handing cookies",
    ],
    "details": [
        "the curtains are open", "there are plates",
        "the cabinet is open", "the boy might fall",
        "the woman doesn't notice", "water on the floor",
        "outside the window", "the kitchen counter",
    ],
}


class MonologueGenerator(ABC):
    """
    Abstract base class for monologue generators.
    
    Subclasses implement generate_content() to produce disorder-specific
    speech patterns for different types of monologue tasks.
    """
    
    def __init__(
        self,
        disorder: str,
        structural_signature: str,
        semantic_signature: str,
    ):
        """
        Initialize generator.
        
        Args:
            disorder: Diagnosis name (e.g., "Schizophrenia")
            structural_signature: Expected structural graph pattern
            semantic_signature: Expected semantic graph pattern
        """
        self.disorder = disorder
        self.structural_signature = structural_signature
        self.semantic_signature = semantic_signature
    
    @abstractmethod
    def generate_content(self, content_type: str) -> str:
        """
        Generate monologue content.
        
        This is where disorder-specific speech patterns are implemented.
        
        Args:
            content_type: Type of monologue ("dream_report", "picture_description")
            
        Returns:
            Monologue text with disorder-specific patterns
        """
        pass
    
    def generate(
        self,
        name: str,
        content_type: Literal["dream_report", "picture_description"] = "dream_report",
        notes: str = "",
    ) -> Monologue:
        """
        Generate a complete synthetic monologue.
        
        Args:
            name: Unique identifier for this monologue
            content_type: Type of monologue to generate
            notes: Additional notes about the monologue
            
        Returns:
            Monologue object with full text
        """
        content = self.generate_content(content_type)
        
        return Monologue(
            name=name,
            source_description=f"Synthetic - {self.disorder} {content_type}",
            diagnosis=self.disorder,
            content=content,
            data_type=content_type,
            structural_signature=self.structural_signature,
            semantic_signature=self.semantic_signature,
            notes=notes,
        )
    
    def generate_batch(
        self,
        count: int,
        name_prefix: str,
        content_type: Literal["dream_report", "picture_description"] = "dream_report",
    ) -> list[Monologue]:
        """
        Generate multiple monologues.
        
        Args:
            count: Number of monologues to generate
            name_prefix: Prefix for monologue names
            content_type: Type of monologue to generate
            
        Returns:
            List of Monologue objects
        """
        monologues = []
        
        for i in range(count):
            name = f"{name_prefix}_{i+1:03d}"
            mono = self.generate(name=name, content_type=content_type)
            monologues.append(mono)
        
        return monologues


# Utility functions for monologue generation

def build_dream_narrative(
    segments: list[str],
    transitions: list[str] | None = None,
) -> str:
    """
    Build a dream narrative from segments with transitions.
    
    Args:
        segments: List of narrative segments
        transitions: Optional list of transition phrases
        
    Returns:
        Combined narrative text
    """
    if transitions is None:
        transitions = [
            "And then", "Suddenly", "Then", "After that",
            "Next thing I knew", "And", "But then",
        ]
    
    if not segments:
        return ""
    
    result = [segments[0]]
    for segment in segments[1:]:
        transition = random.choice(transitions)
        result.append(f"{transition} {segment}")
    
    return " ".join(result)


def build_description_narrative(
    elements: list[str],
    connectors: list[str] | None = None,
) -> str:
    """
    Build a picture description from observed elements.
    
    Args:
        elements: List of described elements
        connectors: Optional list of connector phrases
        
    Returns:
        Combined description text
    """
    if connectors is None:
        connectors = [
            "I see", "There is", "And", "Also",
            "I notice", "There's also", "And then",
        ]
    
    if not elements:
        return ""
    
    result = []
    for i, element in enumerate(elements):
        connector = connectors[i % len(connectors)]
        result.append(f"{connector} {element}")
    
    return ". ".join(result) + "."


def add_dream_confusion(text: str, probability: float = 0.15) -> str:
    """Add confusion markers typical of dream recall."""
    confusion_phrases = [
        "or maybe it was", "I'm not sure but",
        "it's hard to remember exactly", "somehow",
        "I think", "it felt like",
    ]
    
    sentences = text.split(". ")
    result = []
    
    for sentence in sentences:
        if random.random() < probability and sentence:
            phrase = random.choice(confusion_phrases)
            sentence = f"{phrase} {sentence}"
        result.append(sentence)
    
    return ". ".join(result)
