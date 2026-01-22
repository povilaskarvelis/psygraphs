"""
Base Conversation Generator

Provides the foundation for generating synthetic clinical interview
transcripts that match the format of empirical conversations while
exhibiting specific speech patterns characteristic of different disorders.

The generators are designed to produce conversations that:
1. Follow realistic clinical interview structure
2. Exhibit speech patterns documented in the literature
3. Have predictable structural graph signatures for testing
"""

import random
from dataclasses import dataclass, field
from typing import Optional
from abc import ABC, abstractmethod


@dataclass
class Conversation:
    """
    Represents a synthetic clinical conversation.
    
    Synthetic conversations demonstrate the disorder by definition.
    For non-disorder cases, use a different diagnosis label (e.g., "Healthy Control").
    """
    name: str
    source_description: str
    diagnosis: str
    content: str
    structural_signature: str = ""  # e.g., "fragmented", "recursive", "rigid"
    semantic_signature: str = ""  # e.g., "low_clinical", "self_focused"
    notes: str = ""
    
    def to_dict(self) -> dict:
        """Convert to dictionary format matching empirical data."""
        return {
            "name": self.name,
            "source_description": self.source_description,
            "diagnosis": self.diagnosis,
            "structural_signature": self.structural_signature,
            "semantic_signature": self.semantic_signature,
            "notes": self.notes,
            "content": self.content,
        }


# Common clinician questions for structured interviews
CLINICIAN_QUESTIONS = {
    "opening": [
        "Hi {name}, how are you doing today?",
        "Hello {name}, how have you been?",
        "Good to see you {name}. How are things going?",
    ],
    "symptoms_general": [
        "Can you tell me what's been bothering you?",
        "What brings you in today?",
        "I understand you've been having some symptoms. Can you tell me about those?",
    ],
    "duration": [
        "How long has this been going on?",
        "When did you first notice these symptoms?",
        "How long have you been experiencing this?",
    ],
    "frequency": [
        "How often does this happen?",
        "Is this something you experience every day?",
        "Would you say this happens more days than not?",
    ],
    "impact": [
        "How has this been affecting your daily life?",
        "Has this impacted your work or relationships?",
        "Is this interfering with your ability to function?",
    ],
    "sleep": [
        "Tell me about your sleep.",
        "How have you been sleeping?",
        "Any trouble with sleep?",
    ],
    "mood": [
        "How would you describe your mood?",
        "Have you been feeling sad or down?",
        "Any changes in your mood?",
    ],
    "energy": [
        "How are your energy levels?",
        "Do you feel tired or fatigued?",
        "How about your energy throughout the day?",
    ],
    "concentration": [
        "Any trouble concentrating?",
        "How is your focus?",
        "Do you have difficulty paying attention?",
    ],
    "anxiety": [
        "Do you feel anxious or worried?",
        "Any feelings of nervousness?",
        "Do you experience anxiety?",
    ],
    "substances": [
        "Do you use any alcohol or drugs?",
        "Any substance use I should know about?",
        "How about alcohol or recreational drugs?",
    ],
    "closing": [
        "Thank you for sharing that with me.",
        "I appreciate you being open about this.",
        "This has been very helpful. Thank you.",
    ],
}

# Common patient names
PATIENT_NAMES = ["Alex", "Jordan", "Sam", "Morgan", "Casey", "Riley", "Taylor", "Jamie"]
CLINICIAN_NAME = "Dr. Williams"


class ConversationGenerator(ABC):
    """
    Abstract base class for conversation generators.
    
    Subclasses implement generate_response() to produce disorder-specific
    speech patterns while inheriting common interview structure.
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
        self.patient_name = random.choice(PATIENT_NAMES)
        self.clinician_name = CLINICIAN_NAME
    
    @abstractmethod
    def generate_response(
        self, 
        question_type: str,
        question: str,
    ) -> str:
        """
        Generate patient response to a clinician question.
        
        This is where disorder-specific speech patterns are implemented.
        
        Args:
            question_type: Category of question (e.g., "symptoms_general")
            question: The actual question text
            
        Returns:
            Patient response with disorder-specific patterns
        """
        pass
    
    def get_question(self, question_type: str) -> str:
        """Get a random question of the specified type."""
        questions = CLINICIAN_QUESTIONS.get(question_type, ["Tell me more."])
        question = random.choice(questions)
        return question.format(name=self.patient_name)
    
    def format_turn(self, speaker: str, text: str) -> str:
        """Format a single conversation turn."""
        return f"{speaker}: {text}"
    
    def generate_interview_section(
        self,
        question_types: list[str],
    ) -> list[str]:
        """
        Generate a section of interview with multiple exchanges.
        
        Args:
            question_types: List of question types to ask
            
        Returns:
            List of formatted conversation turns
        """
        turns = []
        
        for q_type in question_types:
            question = self.get_question(q_type)
            turns.append(self.format_turn(self.clinician_name, question))
            
            response = self.generate_response(q_type, question)
            turns.append(self.format_turn(self.patient_name, response))
        
        return turns
    
    def generate(
        self,
        name: str,
        notes: str = "",
    ) -> Conversation:
        """
        Generate a complete synthetic conversation.
        
        Synthetic conversations demonstrate the disorder by definition.
        
        Args:
            name: Unique identifier for this conversation
            notes: Additional notes about the conversation
            
        Returns:
            Conversation object with full transcript
        """
        # Reset patient name for each generation
        self.patient_name = random.choice(PATIENT_NAMES)
        
        # Standard interview structure
        question_sequence = [
            "opening",
            "symptoms_general",
            "duration",
            "frequency",
            "impact",
            "sleep",
            "mood",
            "energy",
            "concentration",
            "anxiety",
            "substances",
            "closing",
        ]
        
        turns = self.generate_interview_section(question_sequence)
        content = "\n\n".join(turns)
        
        return Conversation(
            name=name,
            source_description=f"Synthetic - {self.disorder} demonstration",
            diagnosis=self.disorder,
            content=content,
            structural_signature=self.structural_signature,
            semantic_signature=self.semantic_signature,
            notes=notes,
        )
    
    def generate_batch(
        self,
        count: int,
        name_prefix: str,
    ) -> list[Conversation]:
        """
        Generate multiple conversations.
        
        All synthetic conversations demonstrate the disorder by definition.
        
        Args:
            count: Number of conversations to generate
            name_prefix: Prefix for conversation names
            
        Returns:
            List of Conversation objects
        """
        conversations = []
        
        for i in range(count):
            name = f"{name_prefix}_{i+1:03d}"
            conv = self.generate(name=name)
            conversations.append(conv)
        
        return conversations


# Utility functions for speech generation

def add_hesitations(text: str, probability: float = 0.1) -> str:
    """Add hesitation markers (um, uh) to text."""
    hesitations = ["um", "uh", "hmm", "well"]
    words = text.split()
    result = []
    
    for i, word in enumerate(words):
        if random.random() < probability and i > 0:
            result.append(random.choice(hesitations) + ",")
        result.append(word)
    
    return " ".join(result)


def add_self_corrections(text: str, probability: float = 0.05) -> str:
    """Add self-correction patterns (I mean, no wait, actually)."""
    corrections = ["I mean", "no wait", "actually", "or rather"]
    words = text.split()
    result = []
    
    for i, word in enumerate(words):
        result.append(word)
        if random.random() < probability and i > 0 and i < len(words) - 1:
            result.append(f"... {random.choice(corrections)},")
    
    return " ".join(result)


def repeat_phrase(phrase: str, count: int = 2) -> str:
    """Repeat a phrase (simulating perseveration)."""
    return " ".join([phrase] * count)


def fragment_sentence(sentence: str) -> str:
    """Break sentence into fragments (simulating derailment)."""
    words = sentence.split()
    if len(words) < 5:
        return sentence
    
    # Insert breaks
    break_points = random.sample(range(2, len(words) - 2), min(2, len(words) // 3))
    break_points.sort()
    
    fragments = []
    prev = 0
    for bp in break_points:
        fragments.append(" ".join(words[prev:bp]))
        prev = bp
    fragments.append(" ".join(words[prev:]))
    
    return "... ".join(fragments)


def make_tangential(original: str, tangent: str) -> str:
    """Insert tangential content into a response."""
    words = original.split()
    if len(words) < 4:
        return f"{original}... {tangent}"
    
    insert_point = len(words) // 2
    return " ".join(words[:insert_point]) + f"... {tangent}... " + " ".join(words[insert_point:])
