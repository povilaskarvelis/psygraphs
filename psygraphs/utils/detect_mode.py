"""
Auto-detection of speech data mode (conversation vs monologue).

This module provides utilities to automatically detect whether a speech
transcript is a conversation (with multiple speakers) or a monologue
(single speaker, e.g., dream report, picture description).
"""

import re
from typing import Literal

# Patterns that indicate speaker labels in conversational transcripts
SPEAKER_PATTERNS = [
    r'^[A-Za-z][A-Za-z\.\s]*?:\s',  # "Dr. Williams: " or "Patient: "
    r'^\w+:\s',                       # Simple "Name: " pattern
]


def detect_data_mode(content: str) -> Literal["conversation", "monologue"]:
    """
    Auto-detect if content is conversation or monologue.
    
    Analyzes the first 20 lines of content to check for speaker label
    patterns (e.g., "Dr. Williams:", "Patient:"). If more than 30% of
    lines have speaker labels, the content is classified as a conversation.
    
    Args:
        content: The speech transcript text to analyze
        
    Returns:
        "conversation" if speaker labels are found (>30% of lines),
        "monologue" otherwise
        
    Examples:
        >>> detect_data_mode("Dr. Williams: How are you?\\n\\nPatient: I feel tired.")
        'conversation'
        
        >>> detect_data_mode("I was running through a dark forest. The trees were tall.")
        'monologue'
    """
    if not content or not content.strip():
        return "monologue"
    
    lines = content.strip().split('\n')
    # Filter out empty lines for more accurate detection
    non_empty_lines = [line for line in lines if line.strip()]
    
    if not non_empty_lines:
        return "monologue"
    
    # Check first 20 non-empty lines
    sample_lines = non_empty_lines[:20]
    speaker_lines = 0
    
    for line in sample_lines:
        line = line.strip()
        for pattern in SPEAKER_PATTERNS:
            if re.match(pattern, line):
                speaker_lines += 1
                break
    
    # If >30% of sampled lines have speaker labels → conversation
    threshold = 0.3
    if speaker_lines / len(sample_lines) > threshold:
        return "conversation"
    
    return "monologue"


def get_content_type_hint(content: str) -> str:
    """
    Try to detect the type of monologue content based on keywords.
    
    This is a heuristic helper that tries to identify if a monologue
    is likely a dream report, picture description, or general speech.
    
    Args:
        content: The speech transcript text
        
    Returns:
        A hint string: "dream report", "picture description", or "speech sample"
    """
    content_lower = content.lower()
    
    # Dream report indicators
    dream_keywords = [
        "dream", "dreamt", "dreamed", "nightmare", "sleep", "woke up",
        "in my dream", "i was dreaming", "last night"
    ]
    dream_score = sum(1 for kw in dream_keywords if kw in content_lower)
    
    # Picture description indicators (Cookie Theft or similar)
    picture_keywords = [
        "picture", "image", "see", "looking at", "in the picture",
        "cookie", "jar", "stool", "kitchen", "woman", "boy", "girl",
        "water", "sink", "overflowing", "curtain"
    ]
    picture_score = sum(1 for kw in picture_keywords if kw in content_lower)
    
    if dream_score >= 2:
        return "dream report"
    elif picture_score >= 3:
        return "picture description"
    
    return "speech sample"
