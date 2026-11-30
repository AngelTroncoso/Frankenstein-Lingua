"""
ChromaDB setup script: Initialize collections and ingest patterns.
"""
import json
import logging
from pathlib import Path
from typing import List, Dict, Any
import chromadb
from chromadb.config import Settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_patterns() -> List[Dict[str, Any]]:
    """Load patterns from data/patrones.json."""
    patterns_path = Path(__file__).parent.parent.parent / "data" / "patrones.json"
    
    with open(patterns_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data.get('patrones', [])


def setup_chromadb(persist_directory: str = "chroma_data") -> chromadb.PersistentClient:
    """
    Initialize ChromaDB with persistent storage.
    
    Args:
        persist_directory: Directory for ChromaDB storage
    
    Returns:
        ChromaDB PersistentClient
    """
    # Create persistent directory if it doesn't exist
    persist_path = Path(__file__).parent.parent.parent / persist_directory
    persist_path.mkdir(exist_ok=True)
    
    logger.info(f"Initializing ChromaDB at {persist_path}")
    
    client = chromadb.PersistentClient(
        path=str(persist_path),
        settings=Settings(
            anonymized_telemetry=False
        )
    )
    
    return client


def create_collections(client: chromadb.PersistentClient) -> Dict[str, Any]:
    """
    Create 4 collections for different data types.
    
    Args:
        client: ChromaDB client
    
    Returns:
        Dictionary of collection objects
    """
    collections = {}
    
    # Collection 1: Vocalizations - species-specific vocal patterns
    try:
        collections['vocalizations'] = client.get_or_create_collection(
            name="vocalizations",
            metadata={
                "description": "Species-specific bioacoustic vocalization patterns",
                "embedding_model": "all-MiniLM-L6-v2"
            }
        )
        logger.info("Collection 'vocalizations' created/retrieved")
    except Exception as e:
        logger.error(f"Error creating vocalizations collection: {e}")
    
    # Collection 2: Patterns - general communication patterns
    try:
        collections['patterns'] = client.get_or_create_collection(
            name="patterns",
            metadata={
                "description": "General bioacoustic and communication patterns",
                "embedding_model": "all-MiniLM-L6-v2"
            }
        )
        logger.info("Collection 'patterns' created/retrieved")
    except Exception as e:
        logger.error(f"Error creating patterns collection: {e}")
    
    # Collection 3: Papers - scientific literature (placeholder)
    try:
        collections['papers'] = client.get_or_create_collection(
            name="papers",
            metadata={
                "description": "Scientific papers and references (placeholder)",
                "embedding_model": "all-MiniLM-L6-v2"
            }
        )
        logger.info("Collection 'papers' created/retrieved")
    except Exception as e:
        logger.error(f"Error creating papers collection: {e}")
    
    # Collection 4: Species profiles - one per species
    try:
        collections['species_profiles'] = client.get_or_create_collection(
            name="species_profiles",
            metadata={
                "description": "Species-specific profiles and characteristics",
                "embedding_model": "all-MiniLM-L6-v2"
            }
        )
        logger.info("Collection 'species_profiles' created/retrieved")
    except Exception as e:
        logger.error(f"Error creating species_profiles collection: {e}")
    
    return collections


def ingest_patterns(collections: Dict[str, Any], patterns: List[Dict[str, Any]]):
    """
    Ingest patterns from patrones.json into ChromaDB collections.
    
    Args:
        collections: Dictionary of collection objects
        patterns: List of pattern dictionaries
    """
    vocalizations_col = collections.get('vocalizations')
    patterns_col = collections.get('patterns')
    species_profiles_col = collections.get('species_profiles')
    
    if not all([vocalizations_col, patterns_col, species_profiles_col]):
        logger.error("Missing collections, cannot ingest patterns")
        return
    
    # Track unique species for profiles
    species_data = {}
    
    # Prepare data for ingestion
    vocalization_docs = []
    vocalization_metadatas = []
    vocalization_ids = []
    
    pattern_docs = []
    pattern_metadatas = []
    pattern_ids = []
    
    for pattern in patterns:
        pattern_id = pattern.get('id')
        especie = pattern.get('especie', 'unknown')
        familia = pattern.get('familia', 'unknown')
        senal = pattern.get('señal', '')
        significado = pattern.get('significado', '')
        confianza_base = pattern.get('confianza_base', 0)
        fuente = pattern.get('fuente', '')
        
        # Document text for embedding
        doc_text = f"{especie} {familia} {senal} {significado}"
        
        # Metadata
        metadata = {
            'familia': familia,
            'especie': especie,
            'señal': senal,
            'significado': significado,
            'confianza_base': confianza_base,
            'fuente': fuente
        }
        
        # Add to vocalizations collection
        vocalization_docs.append(doc_text)
        vocalization_metadatas.append(metadata)
        vocalization_ids.append(f"vocal_{pattern_id}")
        
        # Add to patterns collection
        pattern_docs.append(doc_text)
        pattern_metadatas.append(metadata)
        pattern_ids.append(f"pattern_{pattern_id}")
        
        # Collect species data
        if especie not in species_data:
            species_data[especie] = {
                'especie': especie,
                'familia': familia,
                'patterns_count': 0,
                'avg_confidence': [],
                'signals': []
            }
        
        species_data[especie]['patterns_count'] += 1
        species_data[especie]['avg_confidence'].append(confianza_base)
        species_data[especie]['signals'].append(senal)
    
    # Ingest into vocalizations
    if vocalization_docs:
        try:
            vocalizations_col.add(
                documents=vocalization_docs,
                metadatas=vocalization_metadatas,
                ids=vocalization_ids
            )
            logger.info(f"Ingested {len(vocalization_docs)} patterns into 'vocalizations' collection")
        except Exception as e:
            logger.error(f"Error ingesting into vocalizations: {e}")
    
    # Ingest into patterns
    if pattern_docs:
        try:
            patterns_col.add(
                documents=pattern_docs,
                metadatas=pattern_metadatas,
                ids=pattern_ids
            )
            logger.info(f"Ingested {len(pattern_docs)} patterns into 'patterns' collection")
        except Exception as e:
            logger.error(f"Error ingesting into patterns: {e}")
    
    # Create species profiles
    profile_docs = []
    profile_metadatas = []
    profile_ids = []
    
    for especie, data in species_data.items():
        avg_conf = sum(data['avg_confidence']) / len(data['avg_confidence'])
        
        profile_text = f"{especie} {data['familia']} species profile with {data['patterns_count']} communication patterns"
        
        profile_metadata = {
            'especie': especie,
            'familia': data['familia'],
            'patterns_count': data['patterns_count'],
            'avg_confidence': avg_conf,
            'signal_types': ', '.join(data['signals'][:3])  # First 3 signals
        }
        
        profile_docs.append(profile_text)
        profile_metadatas.append(profile_metadata)
        profile_ids.append(f"profile_{especie.replace(' ', '_')}")
    
    # Ingest species profiles
    if profile_docs:
        try:
            species_profiles_col.add(
                documents=profile_docs,
                metadatas=profile_metadatas,
                ids=profile_ids
            )
            logger.info(f"Ingested {len(profile_docs)} species profiles into 'species_profiles' collection")
        except Exception as e:
            logger.error(f"Error ingesting species profiles: {e}")


def main():
    """Main setup function."""
    logger.info("=" * 60)
    logger.info("ChromaDB Setup - Frankenstein Lingua")
    logger.info("=" * 60)
    
    # Initialize ChromaDB
    client = setup_chromadb()
    
    # Create collections
    collections = create_collections(client)
    
    # Load patterns
    logger.info("Loading patterns from patrones.json...")
    patterns = load_patterns()
    logger.info(f"Loaded {len(patterns)} patterns")
    
    # Ingest patterns
    logger.info("Ingesting patterns into collections...")
    ingest_patterns(collections, patterns)
    
    # Verify collections
    logger.info("\n" + "=" * 60)
    logger.info("Collection Summary:")
    logger.info("=" * 60)
    
    all_collections = client.list_collections()
    for col in all_collections:
        count = col.count()
        logger.info(f"  {col.name}: {count} documents")
    
    logger.info("\n✓ ChromaDB setup complete!")


if __name__ == "__main__":
    main()
