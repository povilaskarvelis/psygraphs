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
class Participant:
    """Represents a participant in the conversation (doctor or patient)."""
    role: str  # "doctor" or "patient"
    name: str
    
    def to_dict(self) -> dict:
        return {
            "role": self.role,
            "name": self.name,
        }


@dataclass
class Entity:
    """Represents an extracted entity with speaker attribution."""
    name: str
    type: str  # symptom, criterion, treatment, trigger, person, place, object, topic
    category: str = ""  # "clinical" or "semantic"
    speaker: str = ""  # "doctor" or "patient" - who mentioned this entity
    context: str = ""  # "REPORTS", "DENIES", "INQUIRES", "OBSERVES", "MENTIONS"
    
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "type": self.type,
            "category": self.category,
            "speaker": self.speaker,
            "context": self.context,
        }


@dataclass
class Relationship:
    """Represents a relationship between entities with speaker attribution."""
    from_entity: str
    to_entity: str
    rel_type: str
    description: str = ""
    speaker: str = ""  # who expressed this relationship
    
    def to_dict(self) -> dict:
        return {
            "from": self.from_entity,
            "to": self.to_entity,
            "type": self.rel_type,
            "description": self.description,
            "speaker": self.speaker,
        }


@dataclass
class ExtractionResult:
    """Container for extraction results with speaker attribution."""
    participants: list[Participant] = field(default_factory=list)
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
    
    @property
    def patient_reported_symptoms(self) -> list[Entity]:
        """Get symptoms that the patient reported having."""
        return [e for e in self.clinical_entities 
                if e.type == "symptom" and e.speaker == "patient" and e.context == "REPORTS"]
    
    @property
    def patient_denied_symptoms(self) -> list[Entity]:
        """Get symptoms that the patient explicitly denied."""
        return [e for e in self.clinical_entities 
                if e.type == "symptom" and e.speaker == "patient" and e.context == "DENIES"]
    
    @property
    def doctor_inquired_symptoms(self) -> list[Entity]:
        """Get symptoms the doctor asked about."""
        return [e for e in self.clinical_entities 
                if e.type == "symptom" and e.speaker == "doctor" and e.context == "INQUIRES"]
    
    def to_dict(self) -> dict:
        return {
            "participants": [p.to_dict() for p in self.participants],
            "clinical_entities": [e.to_dict() for e in self.clinical_entities],
            "semantic_entities": [e.to_dict() for e in self.semantic_entities],
            "relationships": [r.to_dict() for r in self.relationships],
            "total_entities": self.total_entities,
            "clinical_ratio": round(self.clinical_ratio, 4),
            "patient_reported_symptoms": len(self.patient_reported_symptoms),
            "patient_denied_symptoms": len(self.patient_denied_symptoms),
            "doctor_inquired_symptoms": len(self.doctor_inquired_symptoms),
            "error": self.error,
            "provider": self.provider,
            "model": self.model,
        }


# DSM-5 Criteria Reference for guided extraction
DSM_CRITERIA = """
=== DSM-5 SYMPTOM REFERENCE (use canonical names when possible) ===

MAJOR DEPRESSIVE EPISODE (requires 5+ symptoms for 2+ weeks):
- Depressed mood (sad, empty, hopeless, tearful)
- Anhedonia (loss of interest or pleasure in activities)
- Weight/appetite change (significant loss or gain)
- Sleep disturbance (insomnia or hypersomnia)
- Psychomotor changes (agitation or retardation)
- Fatigue (loss of energy)
- Worthlessness or excessive guilt
- Concentration problems (difficulty thinking/deciding)
- Suicidal ideation (thoughts of death, plans)

GENERALIZED ANXIETY DISORDER (excessive worry for 6+ months):
- Excessive worry (difficult to control)
- Restlessness (feeling on edge)
- Fatigue (easily tired)
- Concentration problems
- Irritability
- Muscle tension
- Sleep disturbance

SCHIZOPHRENIA (2+ symptoms for 1+ month):
- Delusions (fixed false beliefs)
- Hallucinations (auditory, visual, etc.)
- Disorganized speech (derailment, incoherence)
- Disorganized or catatonic behavior
- Negative symptoms (flat affect, alogia, avolition)

MANIA/HYPOMANIA (elevated mood for 7+ days / 4+ days):
- Elevated or irritable mood
- Grandiosity (inflated self-esteem)
- Decreased need for sleep
- Pressured speech (more talkative)
- Racing thoughts (flight of ideas)
- Distractibility
- Increased goal-directed activity
- Risky behavior (spending, sexual, investments)
"""

# Extraction prompt template with speaker attribution and DSM guidance
EXTRACTION_PROMPT = """You are a clinical entity extractor specializing in psychiatric assessments. 
Analyze this mental health interview transcript and extract entities WITH SPEAKER ATTRIBUTION.

{dsm_criteria}

{umls_hints}

=== EXTRACTION RULES ===

For EACH entity, identify:
1. WHO mentioned it (doctor or patient)
2. The CONTEXT of how it was mentioned:
   - REPORTS: Patient claims to experience/have this (e.g., "I feel anxious")
   - DENIES: Patient explicitly denies experiencing this (e.g., "No, I don't have hallucinations")
   - INQUIRES: Doctor asks about this (e.g., "Do you have trouble sleeping?")
   - OBSERVES: Doctor notes observing this (e.g., "I notice you seem restless")
   - MENTIONS: General mention without specific claim

EXTRACT TWO TYPES OF ENTITIES:

1. CLINICAL ENTITIES (use DSM canonical names when possible):
   - Symptoms: Match to DSM criteria above (e.g., "feeling down" → "Depressed mood")
   - DSM Criteria: duration ("6 months", "2 weeks"), frequency ("every day"), impairment domains
   - Treatments: medications, therapy types, coping strategies
   - Triggers: life events, stressors that cause symptoms

2. SEMANTIC ENTITIES:
   - People: family members, friends, coworkers (NOT the doctor/patient themselves)
   - Places/Settings: school, work, home
   - Topics: abstract concepts, activities discussed

EXTRACT RELATIONSHIPS with speaker attribution:
   - REPORTS_SYMPTOM: patient reports experiencing a symptom
   - DENIES_SYMPTOM: patient denies having a symptom
   - INQUIRES_ABOUT: doctor asks about something
   - OBSERVES: doctor observes something
   - TRIGGERS: something causes/triggers a symptom
   - TREATS: treatment addresses a symptom
   - DURATION: how long something has lasted
   - AFFECTS: symptom affects a domain (work, home, etc.)
   - SUPPORTS: person supports patient
   - PRESCRIBES: clinician prescribes treatment

Return ONLY valid JSON in this exact format (no other text):
{{
  "participants": [
    {{"role": "doctor", "name": "clinician name from transcript"}},
    {{"role": "patient", "name": "patient name from transcript"}}
  ],
  "clinical_entities": [
    {{"name": "DSM canonical name or entity", "type": "symptom|criterion|treatment|trigger", "speaker": "doctor|patient", "context": "REPORTS|DENIES|INQUIRES|OBSERVES|MENTIONS"}}
  ],
  "semantic_entities": [
    {{"name": "entity name", "type": "person|place|object|topic", "speaker": "doctor|patient"}}
  ],
  "relationships": [
    {{"from": "speaker or entity", "to": "entity name", "type": "relationship type", "description": "brief description", "speaker": "doctor|patient"}}
  ]
}}

INTERVIEW TRANSCRIPT:
{transcript}

JSON OUTPUT:"""


# Monologue extraction prompt for single-speaker data (dream reports, picture descriptions, etc.)
MONOLOGUE_EXTRACTION_PROMPT = """You are a clinical entity extractor analyzing speech samples.
Analyze this {content_type} and extract entities.

{dsm_criteria}

{umls_hints}

=== EXTRACTION RULES ===

This is a MONOLOGUE (single speaker). For each entity, identify the CONTEXT:
- REPORTS: Speaker claims to experience this (e.g., "I felt scared")
- DENIES: Speaker explicitly denies this (e.g., "I wasn't afraid")
- DESCRIBES: Speaker describes or narrates this (e.g., "There was a dog")
- MENTIONS: General reference without specific claim

EXTRACT TWO TYPES OF ENTITIES:

1. CLINICAL ENTITIES (use DSM canonical names when possible):
   - Symptoms: affect states, cognitive patterns (e.g., "Anxiety", "Confusion")
   - Triggers: events or stimuli that cause emotional responses
   - Behaviors: actions that may indicate clinical significance

2. SEMANTIC ENTITIES:
   - People: characters mentioned in the narrative
   - Places/Settings: locations in the narrative
   - Objects: significant items mentioned
   - Topics/Themes: abstract concepts, recurring themes
   - Actions/Events: what happens in the narrative

EXTRACT RELATIONSHIPS:
   - EXPERIENCES: speaker experiences something
   - TRIGGERS: something causes/triggers another
   - RELATES_TO: thematic connection between entities
   - TEMPORAL: sequential relationship ("then", "after", "before")
   - LOCATED_IN: entity is located in a place
   - INVOLVES: event involves an entity

Return ONLY valid JSON in this exact format (no other text):
{{
  "speaker": {{"role": "speaker", "name": "speaker"}},
  "clinical_entities": [
    {{"name": "entity name", "type": "symptom|trigger|behavior", "context": "REPORTS|DENIES|DESCRIBES|MENTIONS"}}
  ],
  "semantic_entities": [
    {{"name": "entity name", "type": "person|place|object|topic|action|event"}}
  ],
  "relationships": [
    {{"from": "entity name", "to": "entity name", "type": "relationship type", "description": "brief description"}}
  ]
}}

{content_type_upper}:
{transcript}

JSON OUTPUT:"""


def extract_entities(
    transcript: str,
    ollama_url: Optional[str] = None,
    ollama_model: Optional[str] = None,
    groq_api_key: Optional[str] = None,
    groq_model: Optional[str] = None,
    timeout: int = 120,
    use_umls_hints: bool = True,
    use_dsm_criteria: bool = True,
    fallback_to_ollama: bool = True,
    mode: str = "conversation",
    content_type: str = "speech sample",
) -> ExtractionResult:
    """
    Extract clinical and semantic entities from a transcript using LLM.
    
    Supports both Ollama (local) and Groq (remote, more powerful, free tier).
    Groq is tried first if API key is provided. If Groq fails (rate limit, etc.),
    automatically falls back to Ollama if available.
    
    Uses DSM-5 criteria in prompt for guided extraction and optionally
    pre-extracts UMLS entities as hints to improve accuracy.
    
    Args:
        transcript: Clinical interview transcript text
        ollama_url: Ollama API URL (uses env/default if None)
        ollama_model: Ollama model name (uses env/default if None)
        groq_api_key: Groq API key (uses env if None, enables Groq if set)
        groq_model: Groq model name (default: llama-3.1-70b-versatile)
        timeout: Request timeout in seconds
        use_umls_hints: Pre-extract UMLS entities as hints (requires scispacy)
        use_dsm_criteria: Include DSM-5 criteria in prompt
        fallback_to_ollama: If True, fallback to Ollama when Groq fails
        mode: "conversation" for multi-speaker data, "monologue" for single-speaker
        content_type: Type of content for monologue mode (e.g., "dream report", 
                      "picture description", "speech sample")
        
    Returns:
        ExtractionResult with entities, relationships, and any errors
    """
    # Get UMLS hints if enabled and available
    umls_hints = ""
    if use_umls_hints:
        try:
            from psygraphs.semantic.umls_linker import get_umls_hints, is_available
            if is_available():
                umls_hints = get_umls_hints(transcript)
        except ImportError:
            pass  # scispacy not installed
    
    # Build prompt with optional DSM criteria and UMLS hints
    dsm_section = DSM_CRITERIA if use_dsm_criteria else ""
    
    # Check if Groq should be used (has API key)
    api_key = groq_api_key or GROQ_API_KEY
    
    if api_key:
        # Try Groq first
        result = _extract_with_groq(
            transcript, api_key, groq_model or GROQ_MODEL, timeout, 
            dsm_section, umls_hints, mode, content_type
        )
        
        # If Groq failed and fallback is enabled, try Ollama
        if result.error and fallback_to_ollama:
            # Check if Ollama is available before falling back
            if check_ollama_connection(ollama_url):
                ollama_result = _extract_with_ollama(
                    transcript, ollama_url, ollama_model, timeout, 
                    dsm_section, umls_hints, mode, content_type
                )
                # Only use Ollama result if it succeeded
                if not ollama_result.error:
                    return ollama_result
        
        return result
    else:
        # Use Ollama (local)
        return _extract_with_ollama(
            transcript, ollama_url, ollama_model, timeout, 
            dsm_section, umls_hints, mode, content_type
        )


def _extract_with_groq(
    transcript: str,
    api_key: str,
    model: str,
    timeout: int,
    dsm_criteria: str = "",
    umls_hints: str = "",
    mode: str = "conversation",
    content_type: str = "speech sample",
) -> ExtractionResult:
    """Extract entities using Groq (OpenAI-compatible API)."""
    if mode == "monologue":
        prompt = MONOLOGUE_EXTRACTION_PROMPT.format(
            transcript=transcript,
            dsm_criteria=dsm_criteria,
            umls_hints=umls_hints,
            content_type=content_type,
            content_type_upper=content_type.upper(),
        )
    else:
        prompt = EXTRACTION_PROMPT.format(
            transcript=transcript,
            dsm_criteria=dsm_criteria,
            umls_hints=umls_hints,
        )
    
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
    dsm_criteria: str = "",
    umls_hints: str = "",
    mode: str = "conversation",
    content_type: str = "speech sample",
) -> ExtractionResult:
    """Extract entities using Ollama (local)."""
    url = ollama_url or OLLAMA_URL
    model = ollama_model or OLLAMA_MODEL
    
    if mode == "monologue":
        prompt = MONOLOGUE_EXTRACTION_PROMPT.format(
            transcript=transcript,
            dsm_criteria=dsm_criteria,
            umls_hints=umls_hints,
            content_type=content_type,
            content_type_upper=content_type.upper(),
        )
    else:
        prompt = EXTRACTION_PROMPT.format(
            transcript=transcript,
            dsm_criteria=dsm_criteria,
            umls_hints=umls_hints,
        )
    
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
    """Convert parsed JSON to ExtractionResult with typed objects and speaker attribution."""
    result = ExtractionResult(raw_response=raw_response)
    
    # Process participants first (to filter them from semantic entities later)
    # Handle both conversation format ("participants" list) and monologue format ("speaker" dict)
    participant_names = set()
    
    # Check for conversation format (participants list)
    for item in parsed.get("participants", []):
        if item.get("role") and item.get("name"):
            result.participants.append(Participant(
                role=item["role"].lower(),
                name=item["name"],
            ))
            participant_names.add(item["name"].lower())
    
    # Check for monologue format (single speaker dict)
    speaker_info = parsed.get("speaker")
    if speaker_info and isinstance(speaker_info, dict):
        if speaker_info.get("role") and speaker_info.get("name"):
            result.participants.append(Participant(
                role=speaker_info["role"].lower(),
                name=speaker_info["name"],
            ))
            participant_names.add(speaker_info["name"].lower())
    
    # Process clinical entities with speaker attribution
    for item in parsed.get("clinical_entities", []):
        if item.get("name"):
            result.clinical_entities.append(Entity(
                name=item["name"],
                type=item.get("type", "unknown"),
                category="clinical",
                speaker=item.get("speaker", "speaker").lower(),
                context=item.get("context", "MENTIONS").upper(),
            ))
    
    # Process semantic entities with speaker attribution
    # Filter out participants (doctor/patient) to avoid duplication
    for item in parsed.get("semantic_entities", []):
        name = item.get("name", "")
        if name and name.lower() not in participant_names:
            result.semantic_entities.append(Entity(
                name=name,
                type=item.get("type", "unknown"),
                category="semantic",
                speaker=item.get("speaker", "speaker").lower(),
                context=item.get("context", "MENTIONS").upper(),
            ))
    
    # Process relationships with speaker attribution
    for item in parsed.get("relationships", []):
        from_name = item.get("from")
        to_name = item.get("to")
        if from_name and to_name:
            result.relationships.append(Relationship(
                from_entity=from_name,
                to_entity=to_name,
                rel_type=item.get("type", "RELATES_TO").upper().replace(" ", "_"),
                description=item.get("description", ""),
                speaker=item.get("speaker", "speaker").lower(),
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
