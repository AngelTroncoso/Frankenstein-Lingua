"""
Decoder Agent: Identifies species and matches bioacoustic patterns.
"""
import logging
import os
from typing import Dict, Any
from agent.tools import buscar_patrones
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger(__name__)


def decode(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Decode observation to identify species and patterns.
    
    Args:
        state: Current SpeciesState
    
    Returns:
        Updated state with species, patterns, and confidence
    """
    logger.info("DecoderAgent: Starting species identification")
    
    observation = state.get('observation', '')
    mode = state.get('mode', 'demo')
    
    if not observation:
        logger.warning("DecoderAgent: No observation provided")
        return {
            **state,
            'species': 'unknown',
            'patterns': [],
            'confidence': 0,
            'error': 'No observation provided'
        }
    
    # Identify species from observation
    species = _identify_species(observation)
    logger.info(f"DecoderAgent: Identified species: {species}")
    
    # Search for matching patterns
    pattern_result = buscar_patrones(species, observation)
    patterns = pattern_result.get('patrones', [])
    
    # Calculate base confidence
    confidence = 60  # Base confidence
    if patterns:
        # Use confidence from best matching pattern
        confidence = patterns[0].get('confianza_base', 80)
        logger.info(f"DecoderAgent: Found {len(patterns)} patterns, confidence: {confidence}")
    else:
        logger.warning("DecoderAgent: No patterns found")
        confidence = 40
    
    # Optionally enhance with LLM if not in demo mode
    if mode != 'demo':
        try:
            enhanced_result = _enhance_with_llm(observation, species, patterns, mode)
            if enhanced_result:
                species = enhanced_result.get('species', species)
                confidence = enhanced_result.get('confidence', confidence)
                logger.info("DecoderAgent: Enhanced with LLM")
        except Exception as e:
            logger.error(f"DecoderAgent: LLM enhancement failed: {e}")
    
    return {
        **state,
        'species': species,
        'patterns': patterns,
        'confidence': confidence
    }


def _identify_species(observation: str) -> str:
    """
    Identify species from observation text using keyword matching.
    
    Args:
        observation: Text observation
    
    Returns:
        Identified species name
    """
    observation_lower = observation.lower()
    
    # Species keyword mapping
    species_keywords = {
        'delfín': ['delfín', 'delfin', 'dolphin', 'silbido firma'],
        'cachalote': ['cachalote', 'sperm whale', 'coda', 'clic'],
        'ballena jorobada': ['ballena jorobada', 'ballena', 'humpback', 'canto'],
        'orca': ['orca', 'killer whale'],
        'bonobo': ['bonobo'],
        'chimpancé': ['chimpancé', 'chimpance', 'chimp', 'pant-hoot'],
        'mono vervet': ['mono vervet', 'vervet', 'cercopiteco', 'alarma'],
        'cuervo': ['cuervo', 'raven', 'crow', 'graznido'],
        'loro gris africano': ['loro gris', 'loro', 'parrot', 'african grey'],
        'carbonero japonés': ['carbonero', 'tit', 'japonés'],
        'elefante': ['elefante', 'elephant', 'rumble', 'infrasonido']
    }
    
    # Find first matching species
    for species, keywords in species_keywords.items():
        for keyword in keywords:
            if keyword in observation_lower:
                return species
    
    # Default to 'animal' if no specific species found
    return 'animal'


def _enhance_with_llm(
    observation: str,
    species: str,
    patterns: list,
    mode: str
) -> Dict[str, Any]:
    """
    Enhance species identification using LLM.
    
    Args:
        observation: Original observation
        species: Identified species
        patterns: Matched patterns
        mode: LLM provider mode
    
    Returns:
        Enhanced identification result
    """
    from src.models.llm_selector import LLMSelector, TaskType
    from src.models.providers import OpenAIProvider, DemoProvider
    
    try:
        # Initialize appropriate provider
        if mode == 'openai':
            api_key = os.getenv('OPENAI_API_KEY')
            if not api_key:
                return None
            primary = OpenAIProvider(api_key=api_key)
        else:
            # Fallback to demo
            primary = DemoProvider()
        
        selector = LLMSelector(primary_provider=primary)
        
        # Prepare messages
        system_msg = SystemMessage(content="""You are a bioacoustic specialist. 
Identify the species based on the observation and validate the initial identification.""")
        
        user_msg = HumanMessage(content=f"""Observation: {observation}

Initial identification: {species}
Matching patterns found: {len(patterns)}

Confirm or correct the species identification and provide confidence (0-100).
Format: SPECIES: [name] | CONFIDENCE: [number]""")
        
        response = selector.invoke_with_retry(
            [system_msg, user_msg],
            task_type=TaskType.DECODE
        )
        
        # Parse response
        content = response.content
        result = {'species': species, 'confidence': 60}
        
        if 'SPECIES:' in content:
            parts = content.split('|')
            for part in parts:
                if 'SPECIES:' in part:
                    result['species'] = part.split('SPECIES:')[1].strip().lower()
                elif 'CONFIDENCE:' in part:
                    try:
                        conf_str = ''.join(filter(str.isdigit, part))
                        result['confidence'] = int(conf_str)
                    except:
                        pass
        
        return result
        
    except Exception as e:
        logger.error(f"LLM enhancement error: {e}")
        return None
