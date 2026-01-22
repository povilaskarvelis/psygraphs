"""
Semantic Entity Extraction using LLMs

Extracts clinical and semantic entities from clinical interview transcripts
using local LLMs via Ollama.

Entity Types:
- Clinical: symptoms, DSM criteria, treatments, triggers
- Semantic: people, places, objects, topics

This module handles the LLM interaction and response parsing.
Storage is handled separately by neo4j_store.py.
"""

import json
import os
from dataclasses import dataclass, field
from typing import Optional

import requests
from dotenv import load_dotenv

load_dotenv(override=True)  # Force reload to pick up latest .env changes

# Configuration
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

# Groq (OpenAI-compatible) - for more powerful free models
GROQ_API_KEY = os.getenv("GROQ_API_KEY", None)
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")  # Updated to current model
GROQ_BASE_URL = "https://api.groq.com/openai/v1"


@dataclass
class Entity:
    """Represents an extracted entity."""
    name: str
    type: str  # symptom, criterion, treatment, trigger, person, place, object, topic
    category: str = ""  # "clinical" or "semantic"
    
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "type": self.type,
            "category": self.category,
        }


@dataclass
class Relationship:
    """Represents a relationship between entities."""
    from_entity: str
    to_entity: str
    rel_type: str
    description: str = ""
    
    def to_dict(self) -> dict:
        return {
            "from": self.from_entity,
            "to": self.to_entity,
            "type": self.rel_type,
            "description": self.description,
        }


@dataclass
class ExtractionResult:
    """Container for extraction results."""
    clinical_entities: list[Entity] = field(default_factory=list)
    semantic_entities: list[Entity] = field(default_factory=list)
    relationships: list[Relationship] = field(default_factory=list)
    raw_response: Optional[str] = None
    error: Optional[str] = None
    provider: Optional[str] = None  # "groq" or "ollama"
    model: Optional[str] = None  # Model name used
    
    @property
    def total_entities(self) -> int:
        return len(self.clinical_entities) + len(self.semantic_entities)
    
    @property
    def clinical_ratio(self) -> float:
        if self.total_entities == 0:
            return 0.0
        return len(self.clinical_entities) / self.total_entities
    
    def to_dict(self) -> dict:
        return {
            "clinical_entities": [e.to_dict() for e in self.clinical_entities],
            "semantic_entities": [e.to_dict() for e in self.semantic_entities],
            "relationships": [r.to_dict() for r in self.relationships],
            "total_entities": self.total_entities,
            "clinical_ratio": round(self.clinical_ratio, 4),
            "error": self.error,
            "provider": self.provider,
            "model": self.model,
        }


# Extraction prompt template
EXTRACTION_PROMPT = """You are a clinical entity extractor. Analyze this mental health interview transcript and extract entities and relationships.

EXTRACT TWO TYPES OF ENTITIES:

1. CLINICAL ENTITIES (mental health specific):
   - Symptoms: anxiety, worry, depression, fatigue, sleep problems, attention issues, restlessness, irritability, muscle tension, hyperactivity, fidgeting, hallucinations, delusions, paranoia, disorganized speech, flat affect, etc.
   - DSM Criteria: duration mentions ("6 months", "since March"), frequency ("more days than not", "every day"), impairment domains (work, school, home, social)
   - Treatments: medications (sertraline, bupropion, lithium), therapy types (CBT), coping strategies (meditation, breathing exercises)
   - Triggers: job loss, stress, life events that cause symptoms

2. SEMANTIC ENTITIES (general concepts mentioned):
   - People: patient name, clinician name, family members, friends
   - Places/Settings: school, work, home, clinic
   - Objects: anything physical mentioned
   - Topics: abstract concepts, activities discussed

EXTRACT RELATIONSHIPS between entities:
   - HAS_SYMPTOM: patient experiences a symptom
   - TRIGGERS: something causes/triggers a symptom
   - TREATS: treatment addresses a symptom
   - DURATION: how long something has lasted
   - AFFECTS: symptom affects a domain (work, home, etc.)
   - SUPPORTS: person supports patient
   - PRESCRIBES: clinician prescribes treatment

Return ONLY valid JSON in this exact format (no other text):
{{
  "clinical_entities": [
    {{"name": "entity name", "type": "symptom|criterion|treatment|trigger"}}
  ],
  "semantic_entities": [
    {{"name": "entity name", "type": "person|place|object|topic"}}
  ],
  "relationships": [
    {{"from": "entity name", "to": "entity name", "type": "relationship type", "description": "brief description"}}
  ]
}}

INTERVIEW TRANSCRIPT:
{transcript}

JSON OUTPUT:"""


def extract_entities(
    transcript: str,
    ollama_url: Optional[str] = None,
    ollama_model: Optional[str] = None,
    groq_api_key: Optional[str] = None,
    groq_model: Optional[str] = None,
    timeout: int = 120,
) -> ExtractionResult:
    """
    Extract clinical and semantic entities from a transcript using LLM.
    
    Supports both Ollama (local) and Groq (remote, more powerful, free tier).
    Groq is used if API key is provided, otherwise falls back to Ollama.
    
    Args:
        transcript: Clinical interview transcript text
        ollama_url: Ollama API URL (uses env/default if None)
        ollama_model: Ollama model name (uses env/default if None)
        groq_api_key: Groq API key (uses env if None, enables Groq if set)
        groq_model: Groq model name (default: llama-3.1-70b-versatile)
        timeout: Request timeout in seconds
        
    Returns:
        ExtractionResult with entities, relationships, and any errors
    """
    # Check if Groq should be used (has API key)
    api_key = groq_api_key or GROQ_API_KEY
    
    if api_key:
        # Use Groq (OpenAI-compatible API)
        return _extract_with_groq(transcript, api_key, groq_model or GROQ_MODEL, timeout)
    else:
        # Use Ollama (local)
        return _extract_with_ollama(transcript, ollama_url, ollama_model, timeout)


def _extract_with_groq(
    transcript: str,
    api_key: str,
    model: str,
    timeout: int,
) -> ExtractionResult:
    """Extract entities using Groq (OpenAI-compatible API)."""
    prompt = EXTRACTION_PROMPT.format(transcript=transcript)
    
    try:
        response = requests.post(
            f"{GROQ_BASE_URL}/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.1,
                "max_tokens": 2000,
            },
            timeout=timeout,
        )
        
        if response.status_code != 200:
            return ExtractionResult(
                error=f"Groq API returned status {response.status_code}: {response.text}",
                provider="groq",
                model=model,
            )
        
        result = response.json()
        response_text = result["choices"][0]["message"]["content"].strip()
        
        # Parse JSON from response
        parsed = _parse_json_response(response_text)
        if parsed is None:
            return ExtractionResult(
                raw_response=response_text,
                error="Could not parse JSON from response",
                provider="groq",
                model=model,
            )
        
        # Convert to typed objects
        extraction_result = _convert_to_result(parsed, response_text)
        extraction_result.provider = "groq"
        extraction_result.model = model
        return extraction_result
        
    except requests.exceptions.Timeout:
        return ExtractionResult(error="Groq API request timeout", provider="groq", model=model)
    except requests.exceptions.ConnectionError:
        return ExtractionResult(error="Could not connect to Groq API", provider="groq", model=model)
    except Exception as e:
        return ExtractionResult(error=f"Groq API error: {str(e)}", provider="groq", model=model)


def _extract_with_ollama(
    transcript: str,
    ollama_url: Optional[str],
    ollama_model: Optional[str],
    timeout: int,
) -> ExtractionResult:
    """Extract entities using Ollama (local)."""
    url = ollama_url or OLLAMA_URL
    model = ollama_model or OLLAMA_MODEL
    
    prompt = EXTRACTION_PROMPT.format(transcript=transcript)
    
    try:
        response = requests.post(
            url,
            json={
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,
                    "num_predict": 2000,
                }
            },
            timeout=timeout,
        )
        
        if response.status_code != 200:
            return ExtractionResult(
                error=f"Ollama returned status {response.status_code}",
                provider="ollama",
                model=model,
            )
        
        result = response.json()
        response_text = result.get("response", "").strip()
        
        # Parse JSON from response
        parsed = _parse_json_response(response_text)
        if parsed is None:
            return ExtractionResult(
                raw_response=response_text,
                error="Could not parse JSON from response",
                provider="ollama",
                model=model,
            )
        
        # Convert to typed objects
        extraction_result = _convert_to_result(parsed, response_text)
        extraction_result.provider = "ollama"
        extraction_result.model = model
        return extraction_result
        
    except requests.exceptions.Timeout:
        return ExtractionResult(error="Ollama request timeout", provider="ollama", model=model)
    except requests.exceptions.ConnectionError:
        return ExtractionResult(error="Could not connect to Ollama", provider="ollama", model=model)
    except Exception as e:
        return ExtractionResult(error=str(e), provider="ollama", model=model)


def _parse_json_response(response_text: str) -> Optional[dict]:
    """Extract and parse JSON from LLM response."""
    # Try direct parse first
    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        pass
    
    # Try to find JSON block in response
    json_start = response_text.find('{')
    json_end = response_text.rfind('}') + 1
    
    if json_start >= 0 and json_end > json_start:
        json_str = response_text[json_start:json_end]
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass
    
    return None


def _convert_to_result(parsed: dict, raw_response: str) -> ExtractionResult:
    """Convert parsed JSON to ExtractionResult with typed objects."""
    result = ExtractionResult(raw_response=raw_response)
    
    # Process clinical entities
    for item in parsed.get("clinical_entities", []):
        if item.get("name"):
            result.clinical_entities.append(Entity(
                name=item["name"],
                type=item.get("type", "unknown"),
                category="clinical",
            ))
    
    # Process semantic entities
    for item in parsed.get("semantic_entities", []):
        if item.get("name"):
            result.semantic_entities.append(Entity(
                name=item["name"],
                type=item.get("type", "unknown"),
                category="semantic",
            ))
    
    # Process relationships
    for item in parsed.get("relationships", []):
        from_name = item.get("from")
        to_name = item.get("to")
        if from_name and to_name:
            result.relationships.append(Relationship(
                from_entity=from_name,
                to_entity=to_name,
                rel_type=item.get("type", "RELATES_TO").upper().replace(" ", "_"),
                description=item.get("description", ""),
            ))
    
    return result


def extract_entities_batch(
    transcripts: list[tuple[str, str]],
    ollama_url: Optional[str] = None,
    ollama_model: Optional[str] = None,
    timeout: int = 120,
    progress_callback: Optional[callable] = None,
) -> dict[str, ExtractionResult]:
    """
    Extract entities from multiple transcripts.
    
    Args:
        transcripts: List of (name, transcript) tuples
        ollama_url: Ollama API URL
        ollama_model: Model name  
        timeout: Request timeout in seconds
        progress_callback: Optional callback(name, index, total) for progress
        
    Returns:
        Dictionary mapping names to ExtractionResults
    """
    results = {}
    total = len(transcripts)
    
    for i, (name, transcript) in enumerate(transcripts):
        if progress_callback:
            progress_callback(name, i, total)
        
        results[name] = extract_entities(
            transcript,
            ollama_url=ollama_url,
            ollama_model=ollama_model,
            timeout=timeout,
        )
    
    return results


# Convenience function to check if Ollama is available
def check_ollama_connection(url: Optional[str] = None) -> bool:
    """Check if Ollama server is running and accessible."""
    url = url or OLLAMA_URL
    # Convert generate URL to base URL for health check
    base_url = url.replace("/api/generate", "")
    
    try:
        response = requests.get(f"{base_url}/api/tags", timeout=5)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False
