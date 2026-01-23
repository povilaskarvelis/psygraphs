"""
Neo4j Storage Layer for Semantic Knowledge Graphs

Handles all Neo4j database operations for storing extracted entities
and relationships from clinical interviews.

Graph Schema (Speaker-Attributed):
- (:Episode) - A clinical interview/conversation
- (:Speaker:Doctor) - The clinician/interviewer
- (:Speaker:Patient) - The patient being interviewed
- (:Entity:Clinical) - Clinical entities (symptoms, treatments, etc.)
- (:Entity:Semantic) - Semantic entities (people, places, etc.)

Relationships:
- [:HAS_PARTICIPANT] - Episode has a participant (doctor/patient)
- [:REPORTS_SYMPTOM] - Patient reports experiencing a symptom
- [:DENIES_SYMPTOM] - Patient denies having a symptom
- [:INQUIRES_ABOUT] - Doctor asks about something
- [:OBSERVES] - Doctor observes something
- [:MENTIONS] - General mention without specific claim
- [:<REL_TYPE>] - Entity-to-entity relationships
"""

import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv
from neo4j import GraphDatabase, Driver

from psygraphs.semantic.extractor import ExtractionResult, Entity, Relationship, Participant

load_dotenv()

# Configuration
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password123")


@dataclass
class StorageResult:
    """Result of a storage operation with speaker attribution."""
    episode_name: str
    clinical_count: int
    semantic_count: int
    relationship_count: int
    success: bool
    error: Optional[str] = None
    # Speaker attribution counts
    speaker_count: int = 0
    patient_reported: int = 0
    patient_denied: int = 0
    doctor_inquired: int = 0


# Context to relationship type mapping
CONTEXT_TO_RELATIONSHIP = {
    "REPORTS": "REPORTS_SYMPTOM",
    "DENIES": "DENIES_SYMPTOM",
    "INQUIRES": "INQUIRES_ABOUT",
    "OBSERVES": "OBSERVES",
    "MENTIONS": "MENTIONS",
}


class Neo4jStore:
    """
    Neo4j storage manager for semantic knowledge graphs.
    
    Example:
        >>> store = Neo4jStore()
        >>> store.store_extraction("interview_001", "GAD", True, extraction_result)
        >>> store.close()
        
    Or use as context manager:
        >>> with Neo4jStore() as store:
        ...     store.store_extraction(...)
    """
    
    def __init__(
        self,
        uri: Optional[str] = None,
        user: Optional[str] = None,
        password: Optional[str] = None,
    ):
        """
        Initialize Neo4j connection.
        
        Args:
            uri: Neo4j bolt URI (uses env/default if None)
            user: Neo4j username (uses env/default if None)
            password: Neo4j password (uses env/default if None)
        """
        self.uri = uri or NEO4J_URI
        self.user = user or NEO4J_USER
        self.password = password or NEO4J_PASSWORD
        self.driver: Optional[Driver] = None
    
    def connect(self) -> bool:
        """Establish database connection."""
        try:
            self.driver = GraphDatabase.driver(
                self.uri, 
                auth=(self.user, self.password)
            )
            # Verify connection
            with self.driver.session() as session:
                session.run("RETURN 1")
            return True
        except Exception as e:
            self.driver = None
            return False
    
    def close(self):
        """Close database connection."""
        if self.driver:
            self.driver.close()
            self.driver = None
    
    def __enter__(self):
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False
    
    def _ensure_connected(self):
        """Ensure we have an active connection."""
        if not self.driver:
            if not self.connect():
                raise ConnectionError(f"Could not connect to Neo4j at {self.uri}")
    
    def store_extraction(
        self,
        episode_name: str,
        diagnosis: str,
        extraction: ExtractionResult,
        clear_existing: bool = False,
    ) -> StorageResult:
        """
        Store an extraction result in Neo4j with speaker attribution.
        
        Creates:
        - Episode node for the conversation
        - Speaker nodes (Doctor, Patient) linked to Episode
        - Entity nodes linked to Speakers via context-aware relationships
        - Entity-to-entity relationships
        
        Args:
            episode_name: Unique name for this conversation
            diagnosis: Disorder diagnosis label
            extraction: ExtractionResult from extractor
            clear_existing: If True, clear existing data for this episode first
            
        Returns:
            StorageResult with counts and success status
        """
        self._ensure_connected()
        
        # Track speaker attribution counts
        patient_reported = 0
        patient_denied = 0
        doctor_inquired = 0
        
        try:
            with self.driver.session() as session:
                # Optionally clear existing episode data
                if clear_existing:
                    self._clear_episode_data(session, episode_name)
                
                # Create Episode node
                session.run("""
                    MERGE (e:Episode {name: $name})
                    SET e.diagnosis = $diagnosis
                """, name=episode_name, diagnosis=diagnosis)
                
                # Create Speaker nodes from participants
                for participant in extraction.participants:
                    self._create_speaker(session, episode_name, participant)
                
                # If no participants extracted, create default speakers
                if not extraction.participants:
                    self._create_default_speakers(session, episode_name)
                
                # Create Clinical entities with speaker attribution
                for entity in extraction.clinical_entities:
                    self._create_entity_with_speaker(session, episode_name, entity, "Clinical")
                    # Track counts
                    if entity.speaker == "patient" and entity.context == "REPORTS":
                        patient_reported += 1
                    elif entity.speaker == "patient" and entity.context == "DENIES":
                        patient_denied += 1
                    elif entity.speaker == "doctor" and entity.context == "INQUIRES":
                        doctor_inquired += 1
                
                # Create Semantic entities with speaker attribution
                for entity in extraction.semantic_entities:
                    self._create_entity_with_speaker(session, episode_name, entity, "Semantic")
                
                # Create entity-to-entity relationships
                for rel in extraction.relationships:
                    self._create_relationship(session, episode_name, rel)
            
            return StorageResult(
                episode_name=episode_name,
                clinical_count=len(extraction.clinical_entities),
                semantic_count=len(extraction.semantic_entities),
                relationship_count=len(extraction.relationships),
                success=True,
                speaker_count=len(extraction.participants) or 2,
                patient_reported=patient_reported,
                patient_denied=patient_denied,
                doctor_inquired=doctor_inquired,
            )
            
        except Exception as e:
            return StorageResult(
                episode_name=episode_name,
                clinical_count=0,
                semantic_count=0,
                relationship_count=0,
                success=False,
                error=str(e),
            )
    
    def _clear_episode_data(self, session, episode_name: str):
        """Clear all data for an episode including speakers."""
        session.run("""
            MATCH (e:Episode {name: $name})
            OPTIONAL MATCH (e)-[:HAS_PARTICIPANT]->(s:Speaker)
            OPTIONAL MATCH (s)-[]->(n:Entity)
            DETACH DELETE e, s, n
        """, name=episode_name)
        # Also clean up any orphaned entities for this episode
        session.run("""
            MATCH (n:Entity {episode: $name})
            DETACH DELETE n
        """, name=episode_name)
    
    def _create_speaker(self, session, episode_name: str, participant: Participant):
        """Create a Speaker node and link to Episode."""
        label = "Doctor" if participant.role == "doctor" else "Patient"
        session.run(f"""
            MERGE (s:Speaker:{label} {{name: $name, episode: $episode, role: $role}})
            WITH s
            MATCH (e:Episode {{name: $episode}})
            MERGE (e)-[:HAS_PARTICIPANT]->(s)
        """, name=participant.name, episode=episode_name, role=participant.role)
    
    def _create_default_speakers(self, session, episode_name: str):
        """Create default Doctor and Patient speaker nodes when not extracted."""
        # Create default doctor
        session.run("""
            MERGE (s:Speaker:Doctor {name: 'Doctor', episode: $episode, role: 'doctor'})
            WITH s
            MATCH (e:Episode {name: $episode})
            MERGE (e)-[:HAS_PARTICIPANT]->(s)
        """, episode=episode_name)
        # Create default patient
        session.run("""
            MERGE (s:Speaker:Patient {name: 'Patient', episode: $episode, role: 'patient'})
            WITH s
            MATCH (e:Episode {name: $episode})
            MERGE (e)-[:HAS_PARTICIPANT]->(s)
        """, episode=episode_name)
    
    def _create_entity_with_speaker(
        self, 
        session, 
        episode_name: str, 
        entity: Entity, 
        label: str,
    ):
        """Create an entity node and link to the appropriate speaker."""
        # Create entity with appropriate label and speaker/context info
        session.run(f"""
            MERGE (n:Entity:{label} {{name: $name, episode: $episode}})
            SET n.type = $type, n.speaker = $speaker, n.context = $context
        """, name=entity.name, episode=episode_name, type=entity.type,
           speaker=entity.speaker, context=entity.context)
        
        # Link to speaker with context-aware relationship
        if entity.speaker:
            rel_type = CONTEXT_TO_RELATIONSHIP.get(entity.context, "MENTIONS")
            speaker_label = "Doctor" if entity.speaker == "doctor" else "Patient"
            session.run(f"""
                MATCH (s:Speaker:{speaker_label} {{episode: $episode}})
                MATCH (n:Entity:{label} {{name: $name, episode: $episode}})
                MERGE (s)-[r:{rel_type}]->(n)
            """, episode=episode_name, name=entity.name)
        else:
            # Fallback: link to Episode if no speaker (backward compatibility)
            session.run(f"""
                MATCH (e:Episode {{name: $episode}})
                MATCH (n:Entity:{label} {{name: $name, episode: $episode}})
                MERGE (e)-[:MENTIONS]->(n)
            """, episode=episode_name, name=entity.name)
    
    def _create_entity(
        self, 
        session, 
        episode_name: str, 
        entity: Entity, 
        label: str,
    ):
        """Create an entity node and link to episode (backward compatibility)."""
        # Delegate to speaker-aware method
        self._create_entity_with_speaker(session, episode_name, entity, label)
    
    def _create_relationship(
        self,
        session,
        episode_name: str,
        rel: Relationship,
    ):
        """Create a relationship between entities with speaker attribution."""
        rel_type = rel.rel_type.upper().replace(" ", "_")
        
        # Try to find entities (could be clinical or semantic)
        session.run(f"""
            MATCH (a:Entity {{name: $from_name, episode: $episode}})
            MATCH (b:Entity {{name: $to_name, episode: $episode}})
            MERGE (a)-[r:{rel_type}]->(b)
            SET r.description = $description, r.speaker = $speaker
        """, 
            from_name=rel.from_entity,
            to_name=rel.to_entity,
            episode=episode_name,
            description=rel.description,
            speaker=rel.speaker,
        )
    
    def get_episode_stats(self, episode_name: str) -> dict:
        """Get statistics for a specific episode including speaker attribution."""
        self._ensure_connected()
        
        with self.driver.session() as session:
            # Clinical count
            result = session.run("""
                MATCH (n:Clinical {episode: $name})
                RETURN count(n) as count
            """, name=episode_name)
            clinical = result.single()["count"]
            
            # Semantic count
            result = session.run("""
                MATCH (n:Semantic {episode: $name})
                RETURN count(n) as count
            """, name=episode_name)
            semantic = result.single()["count"]
            
            # Relationship count (entity-to-entity)
            result = session.run("""
                MATCH (n1:Entity {episode: $name})-[r]->(n2:Entity {episode: $name})
                WHERE n1 <> n2
                RETURN count(DISTINCT r) as count
            """, name=episode_name)
            rels = result.single()["count"]
            
            # Patient reported symptoms
            result = session.run("""
                MATCH (s:Patient {episode: $name})-[:REPORTS_SYMPTOM]->(n:Clinical)
                RETURN count(n) as count
            """, name=episode_name)
            patient_reported = result.single()["count"]
            
            # Patient denied symptoms
            result = session.run("""
                MATCH (s:Patient {episode: $name})-[:DENIES_SYMPTOM]->(n:Clinical)
                RETURN count(n) as count
            """, name=episode_name)
            patient_denied = result.single()["count"]
            
            # Doctor inquired
            result = session.run("""
                MATCH (s:Doctor {episode: $name})-[:INQUIRES_ABOUT]->(n:Entity)
                RETURN count(n) as count
            """, name=episode_name)
            doctor_inquired = result.single()["count"]
            
            # Speaker count
            result = session.run("""
                MATCH (e:Episode {name: $name})-[:HAS_PARTICIPANT]->(s:Speaker)
                RETURN count(s) as count
            """, name=episode_name)
            speakers = result.single()["count"]
            
            return {
                "episode": episode_name,
                "clinical_entities": clinical,
                "semantic_entities": semantic,
                "relationships": rels,
                "total_entities": clinical + semantic,
                "speakers": speakers,
                "patient_reported_symptoms": patient_reported,
                "patient_denied_symptoms": patient_denied,
                "doctor_inquired": doctor_inquired,
            }
    
    def get_all_stats(self) -> dict:
        """Get statistics for all episodes including speaker attribution."""
        self._ensure_connected()
        
        with self.driver.session() as session:
            # Total entities
            result = session.run("MATCH (n:Entity) RETURN count(n) as count")
            total_entities = result.single()["count"]
            
            # Clinical entities
            result = session.run("MATCH (n:Clinical) RETURN count(n) as count")
            clinical = result.single()["count"]
            
            # Semantic entities
            result = session.run("MATCH (n:Semantic) RETURN count(n) as count")
            semantic = result.single()["count"]
            
            # Total relationships
            result = session.run("MATCH ()-[r]->() RETURN count(r) as count")
            total_rels = result.single()["count"]
            
            # Episodes
            result = session.run("MATCH (e:Episode) RETURN count(e) as count")
            episodes = result.single()["count"]
            
            # Speakers
            result = session.run("MATCH (s:Speaker) RETURN count(s) as count")
            speakers = result.single()["count"]
            
            # Patient reported symptoms (across all episodes)
            result = session.run("""
                MATCH (s:Patient)-[:REPORTS_SYMPTOM]->(n:Clinical)
                RETURN count(n) as count
            """)
            patient_reported = result.single()["count"]
            
            # Patient denied symptoms
            result = session.run("""
                MATCH (s:Patient)-[:DENIES_SYMPTOM]->(n:Clinical)
                RETURN count(n) as count
            """)
            patient_denied = result.single()["count"]
            
            # Doctor inquired
            result = session.run("""
                MATCH (s:Doctor)-[:INQUIRES_ABOUT]->(n:Entity)
                RETURN count(n) as count
            """)
            doctor_inquired = result.single()["count"]
            
            return {
                "total_entities": total_entities,
                "clinical_entities": clinical,
                "semantic_entities": semantic,
                "total_relationships": total_rels,
                "episodes": episodes,
                "speakers": speakers,
                "patient_reported_symptoms": patient_reported,
                "patient_denied_symptoms": patient_denied,
                "doctor_inquired": doctor_inquired,
            }
    
    def clear_all(self):
        """Clear all data from the database. Use with caution!"""
        self._ensure_connected()
        
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
    
    def clear_episode(self, episode_name: str):
        """Clear data for a specific episode including speakers."""
        self._ensure_connected()
        
        with self.driver.session() as session:
            self._clear_episode_data(session, episode_name)


# Convenience function
def store_extraction(
    episode_name: str,
    diagnosis: str,
    extraction: ExtractionResult,
    neo4j_uri: Optional[str] = None,
    neo4j_user: Optional[str] = None,
    neo4j_password: Optional[str] = None,
) -> StorageResult:
    """
    Store extraction result in Neo4j (convenience function).
    
    Opens a connection, stores the data, and closes the connection.
    For batch operations, use Neo4jStore directly.
    """
    with Neo4jStore(neo4j_uri, neo4j_user, neo4j_password) as store:
        return store.store_extraction(
            episode_name, diagnosis, extraction
        )


def check_neo4j_connection(
    uri: Optional[str] = None,
    user: Optional[str] = None,
    password: Optional[str] = None,
) -> bool:
    """Check if Neo4j is available and accessible."""
    store = Neo4jStore(uri, user, password)
    result = store.connect()
    store.close()
    return result
