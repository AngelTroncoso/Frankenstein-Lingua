"""
Translator Agent: Generates human-readable interpretation of species communication.
"""
import logging
import os
from typing import Dict, Any
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger(__name__)


def translate(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Translate species patterns to human-readable interpretation.
    
    Args:
        state: Current SpeciesState with species and patterns
    
    Returns:
        Updated state with translation
    """
    logger.info("TranslatorAgent: Starting translation")
    
    species = state.get('species', 'unknown')
    patterns = state.get('patterns', [])
    observation = state.get('observation', '')
    mode = state.get('mode', 'demo')
    audio_features = state.get('audio_features', {})
    
    if not species or species == 'unknown':
        logger.warning("TranslatorAgent: No species identified")
        translation = "Unable to generate translation: species not identified."
    elif mode == 'demo':
        # Use demo mode translation
        translation = _generate_demo_translation(species, patterns, observation, audio_features)
    else:
        # Use LLM for translation
        try:
            translation = _generate_llm_translation(species, patterns, observation, audio_features, mode)
        except Exception as e:
            logger.error(f"TranslatorAgent: LLM translation failed: {e}")
            # Fallback to demo
            translation = _generate_demo_translation(species, patterns, observation, audio_features)
    
    logger.info("TranslatorAgent: Translation complete")
    
    return {
        **state,
        'translation': translation
    }


def _generate_demo_translation(
    species: str,
    patterns: list,
    observation: str,
    audio_features: Dict[str, Any]
) -> str:
    """
    Generate demo mode translation using pattern templates.
    
    Args:
        species: Identified species
        patterns: Matching bioacoustic patterns
        observation: Original observation
        audio_features: Audio analysis results (if any)
    
    Returns:
        Formatted translation string
    """
    if patterns:
        pattern = patterns[0]
        familia = pattern.get('familia', 'Animal')
        senal = pattern.get('señal', 'Unknown signal')
        significado = pattern.get('significado', 'Unknown meaning')
        confianza = pattern.get('confianza_base', 80)
        fuente = pattern.get('fuente', 'Scientific literature')
        
        translation = f"""🧠 **Bioacoustic and Cognitive Interpretation (Demo Mode)**

**Species identified:** {species.title()} ({familia.title()})
**Signal registered:** *{senal}*

🗣️ **Ethological and communicative meaning:**
*{significado}*

🔬 **Scientific basis:** {fuente}
"""
        
        # Add audio analysis if available
        if audio_features:
            snr = audio_features.get('snr_db', 0)
            duration = audio_features.get('duration_s', 0)
            translation += f"""
🎵 **Audio Analysis:**
- Signal-to-Noise Ratio: {snr:.1f} dB
- Duration: {duration:.2f} seconds
- Quality: {"High" if snr > 20 else "Medium" if snr > 10 else "Low"}
"""
        
        translation += f"""
**Confidence level:** {confianza}%

🎯 **Recommended action:** Record the spectrogram/temporal sequence and compare with known dialects or repertoires of the population.

⚠️ **DISCLAIMER:** This is an educational model based on empirical bioacoustic research. Interpretations are inference models and do not represent literal word-for-word translations."""
        
    else:
        translation = f"""🔬 **Bioacoustic Interpretation (Demo Mode)**

**Species:** {species.title() if species != 'animal' else 'Unidentified animal'}

Signal registered with structural patterns suggesting communication.
No specific patterns matched in the database.
"""
        
        # Add audio analysis if available
        if audio_features:
            snr = audio_features.get('snr_db', 0)
            duration = audio_features.get('duration_s', 0)
            translation += f"""
🎵 **Audio Analysis:**
- Signal-to-Noise Ratio: {snr:.1f} dB
- Duration: {duration:.2f} seconds
- Quality: {"High" if snr > 20 else "Medium" if snr > 10 else "Low"}
"""
        
        translation += """
For detailed syntactic and referential analysis with advanced AI,
please configure an API key in your `.env` file.

⚠️ **DISCLAIMER:** This is an educational demonstration model."""
    
    return translation


def _generate_llm_translation(
    species: str,
    patterns: list,
    observation: str,
    audio_features: Dict[str, Any],
    mode: str
) -> str:
    """
    Generate translation using LLM.
    
    Args:
        species: Identified species
        patterns: Matching patterns
        observation: Original observation
        audio_features: Audio analysis (if any)
        mode: LLM provider mode
    
    Returns:
        LLM-generated translation
    """
    from src.models.llm_selector import LLMSelector, TaskType
    from src.models.providers import OpenAIProvider, AnthropicProvider, DemoProvider
    
    # Initialize provider based on mode
    if mode == 'openai':
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OpenAI API key not found")
        primary = OpenAIProvider(api_key=api_key)
    elif mode == 'anthropic':
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("Anthropic API key not found")
        primary = AnthropicProvider(api_key=api_key)
    else:
        primary = DemoProvider()
    
    selector = LLMSelector(primary_provider=primary)
    
    # Build context
    context_parts = []
    if patterns:
        context_parts.append("**Matching bioacoustic patterns:**")
        for i, p in enumerate(patterns[:2], 1):
            context_parts.append(f"{i}. {p.get('especie', '')} - {p.get('señal', '')}")
            context_parts.append(f"   Meaning: {p.get('significado', '')}")
            context_parts.append(f"   Source: {p.get('fuente', '')}")
    
    if audio_features:
        context_parts.append("\n**Audio analysis:**")
        context_parts.append(f"- SNR: {audio_features.get('snr_db', 0):.1f} dB")
        context_parts.append(f"- Duration: {audio_features.get('duration_s', 0):.2f} s")
    
    context_str = "\n".join(context_parts)
    
    # Prepare messages
    system_msg = SystemMessage(content="""You are a specialist in Biolinguistics, Bioacoustics, and Comparative Animal Cognition.
Your goal is to interpret communication signals from animals with advanced cognitive and communicative capabilities.

Generate a clear, scientifically rigorous interpretation that:
1. Explains what the animal is communicating
2. Provides ethological context
3. Suggests recommended actions for researchers
4. Maintains scientific accuracy while being accessible

Format your response with sections using markdown headers and emojis for readability.""")
    
    user_msg = HumanMessage(content=f"""**Observation:** {observation}

**Species identified:** {species.title()}

{context_str}

Provide a comprehensive bioacoustic interpretation following the Frankenstein Lingua format with sections for species, signal, meaning, scientific basis, and recommended action.""")
    
    response = selector.invoke_with_retry(
        [system_msg, user_msg],
        task_type=TaskType.TRANSLATE
    )
    
    # Add disclaimer
    translation = response.content
    translation += """\n\n⚠️ **DISCLAIMER:** This system is an educational model based on empirical bioacoustic research. Interpretations are inference models and do not represent literal translations."""
    
    return translation
