"""
LangGraph StateGraph implementation for multi-agent workflow.
"""
import logging
from typing import TypedDict, List, Dict, Any, Optional
from langgraph.graph import StateGraph, END

logger = logging.getLogger(__name__)


class SpeciesState(TypedDict):
    """
    State dictionary for the multi-agent workflow.
    
    Tracks all data flowing through decoder -> audio_processor -> translator -> analysis.
    """
    # Input data
    observation: str  # Text observation of species behavior/vocalization
    csv_path: Optional[str]  # Path to sensor CSV data
    audio_path: Optional[str]  # Path to audio file
    
    # Decoder outputs
    species: str  # Identified species
    patterns: List[Dict[str, Any]]  # Matching bioacoustic patterns
    confidence: int  # Confidence level (0-100)
    
    # Audio processor outputs
    audio_features: Dict[str, Any]  # Extracted audio features
    
    # Translator outputs
    translation: str  # Human-readable interpretation
    
    # Analysis outputs
    embeddings: List[float]  # Text embeddings for RAG
    analysis_metrics: Dict[str, Any]  # Bioacoustic metrics
    
    # Error handling and mode
    error: str  # Error message if any
    mode: str  # "demo" or provider name


def should_process_audio(state: SpeciesState) -> str:
    """
    Conditional edge: check if audio processing is needed.
    
    Args:
        state: Current state
    
    Returns:
        "audio_processor" if audio_path exists, else "translator"
    """
    if state.get('audio_path'):
        logger.info("Audio path present, routing to audio_processor")
        return "audio_processor"
    else:
        logger.info("No audio path, skipping to translator")
        return "translator"


def should_analyze(state: SpeciesState) -> str:
    """
    Conditional edge: check if analysis is needed.
    
    Args:
        state: Current state
    
    Returns:
        "analysis" if audio_features present, else "end"
    """
    if state.get('audio_features') and state['audio_features']:
        logger.info("Audio features present, routing to analysis")
        return "analysis"
    else:
        logger.info("No audio features, ending workflow")
        return "end"


def create_frankenstein_graph() -> StateGraph:
    """
    Create the LangGraph StateGraph for the Frankenstein Lingua workflow.
    
    Workflow:
    START -> decoder -> should_process_audio -> [audio_processor -> translator, translator]
         -> should_analyze -> [analysis -> END, END]
    
    Returns:
        Compiled StateGraph ready for execution
    """
    from src.agents.decoder_agent import decode
    from src.agents.translator_agent import translate
    from src.agents.audio_processor_agent import process_audio
    from src.agents.analysis_agent import analyze
    
    # Create graph with SpeciesState type
    workflow = StateGraph(SpeciesState)
    
    # Add agent nodes
    workflow.add_node("decoder", decode)
    workflow.add_node("audio_processor", process_audio)
    workflow.add_node("translator", translate)
    workflow.add_node("analysis", analyze)
    
    # Add edges
    # START -> decoder
    workflow.set_entry_point("decoder")
    
    # decoder -> conditional (audio_processor or translator)
    workflow.add_conditional_edges(
        "decoder",
        should_process_audio,
        {
            "audio_processor": "audio_processor",
            "translator": "translator"
        }
    )
    
    # audio_processor -> translator
    workflow.add_edge("audio_processor", "translator")
    
    # translator -> conditional (analysis or END)
    workflow.add_conditional_edges(
        "translator",
        should_analyze,
        {
            "analysis": "analysis",
            "end": END
        }
    )
    
    # analysis -> END
    workflow.add_edge("analysis", END)
    
    logger.info("StateGraph created with 4 agents and conditional routing")
    
    return workflow.compile()
