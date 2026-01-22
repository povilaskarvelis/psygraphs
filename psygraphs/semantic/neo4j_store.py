"""
Neo4j Storage Layer for Semantic Knowledge Graphs

Handles all Neo4j database operations for storing extracted entities
and relationships from clinical interviews.

Graph Schema:
- (:Episode) - A clinical interview/conversation
- (:Entity:Clinical) - Clinical entities (symptoms, treatments, etc.)
- (:Entity:Semantic) - Semantic entities (people, places, etc.)
- [:MENTIONS] - Episode mentions an entity
- [:<REL_TYPE>] - Relationships between entities
"""

import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv
from neo4j import GraphDatabase, Driver

from psygraphs.semantic.extractor import ExtractionResult, Entity, Relationship

load_dotenv()

# Configuration
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password123")


@dataclass
class StorageResult:
    """Result of a storage operation."""
    episode_name: str
    clinical_count: int
    semantic_count: int
    relationship_count: int
    success: bool
    error: Optional[str] = None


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
        Store an extraction result in Neo4j.
        
        Args:
            episode_name: Unique name for this conversation
            diagnosis: Disorder diagnosis label
            extraction: ExtractionResult from extractor
            clear_existing: If True, clear existing data for this episode first
            
        Returns:
            StorageResult with counts and success status
        """
        self._ensure_connected()
        
        try:
            with self.driver.session() as session:
                # Optionally clear existing episode data
                if clear_existing:
                    session.run("""
                        MATCH (e:Episode {name: $name})
                        OPTIONAL MATCH (e)-[:MENTIONS]->(n:Entity)
                        DETACH DELETE e, n
                    """, name=episode_name)
                
                # Create Episode node
                session.run("""
                    MERGE (e:Episode {name: $name})
                    SET e.diagnosis = $diagnosis
                """, name=episode_name, diagnosis=diagnosis)
                
                # Create Clinical entities
                for entity in extraction.clinical_entities:
                    self._create_entity(session, episode_name, entity, "Clinical")
                
                # Create Semantic entities
                for entity in extraction.semantic_entities:
                    self._create_entity(session, episode_name, entity, "Semantic")
                
                # Create relationships
                for rel in extraction.relationships:
                    self._create_relationship(session, episode_name, rel)
            
            return StorageResult(
                episode_name=episode_name,
                clinical_count=len(extraction.clinical_entities),
                semantic_count=len(extraction.semantic_entities),
                relationship_count=len(extraction.relationships),
                success=True,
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
    
    def _create_entity(
        self, 
        session, 
        episode_name: str, 
        entity: Entity, 
        label: str,
    ):
        """Create an entity node and link to episode."""
        # Create entity with appropriate label
        session.run(f"""
            MERGE (n:Entity:{label} {{name: $name, episode: $episode}})
            SET n.type = $type
        """, name=entity.name, episode=episode_name, type=entity.type)
        
        # Link to episode
        session.run(f"""
            MATCH (e:Episode {{name: $episode}})
            MATCH (n:Entity:{label} {{name: $name, episode: $episode}})
            MERGE (e)-[:MENTIONS]->(n)
        """, episode=episode_name, name=entity.name)
    
    def _create_relationship(
        self,
        session,
        episode_name: str,
        rel: Relationship,
    ):
        """Create a relationship between entities."""
        rel_type = rel.rel_type.upper().replace(" ", "_")
        
        # Try to find entities (could be clinical or semantic)
        session.run(f"""
            MATCH (a:Entity {{name: $from_name, episode: $episode}})
            MATCH (b:Entity {{name: $to_name, episode: $episode}})
            MERGE (a)-[r:{rel_type}]->(b)
            SET r.description = $description
        """, 
            from_name=rel.from_entity,
            to_name=rel.to_entity,
            episode=episode_name,
            description=rel.description,
        )
    
    def get_episode_stats(self, episode_name: str) -> dict:
        """Get statistics for a specific episode."""
        self._ensure_connected()
        
        with self.driver.session() as session:
            # Clinical count
            result = session.run("""
                MATCH (e:Episode {name: $name})-[:MENTIONS]->(n:Clinical)
                RETURN count(n) as count
            """, name=episode_name)
            clinical = result.single()["count"]
            
            # Semantic count
            result = session.run("""
                MATCH (e:Episode {name: $name})-[:MENTIONS]->(n:Semantic)
                RETURN count(n) as count
            """, name=episode_name)
            semantic = result.single()["count"]
            
            # Relationship count
            result = session.run("""
                MATCH (e:Episode {name: $name})-[:MENTIONS]->(n1:Entity)
                MATCH (e)-[:MENTIONS]->(n2:Entity)
                MATCH (n1)-[r]->(n2)
                WHERE n1 <> n2 AND NOT type(r) = 'MENTIONS'
                RETURN count(DISTINCT r) as count
            """, name=episode_name)
            rels = result.single()["count"]
            
            return {
                "episode": episode_name,
                "clinical_entities": clinical,
                "semantic_entities": semantic,
                "relationships": rels,
                "total_entities": clinical + semantic,
            }
    
    def get_all_stats(self) -> dict:
        """Get statistics for all episodes."""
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
            
            return {
                "total_entities": total_entities,
                "clinical_entities": clinical,
                "semantic_entities": semantic,
                "total_relationships": total_rels,
                "episodes": episodes,
            }
    
    def clear_all(self):
        """Clear all data from the database. Use with caution!"""
        self._ensure_connected()
        
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
    
    def clear_episode(self, episode_name: str):
        """Clear data for a specific episode."""
        self._ensure_connected()
        
        with self.driver.session() as session:
            session.run("""
                MATCH (e:Episode {name: $name})
                OPTIONAL MATCH (e)-[:MENTIONS]->(n:Entity)
                DETACH DELETE e, n
            """, name=episode_name)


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
