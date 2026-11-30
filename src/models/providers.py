"""
Provider classes for different LLM backends with demo mode support.
"""
import json
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
from langchain_core.messages import BaseMessage, AIMessage

logger = logging.getLogger(__name__)


class DemoProvider:
    """
    Enhanced demo provider that uses pattern matching from patrones.json
    to generate realistic responses without calling external APIs.
    """
    
    def __init__(self):
        """Initialize demo provider with pattern data."""
        self.patterns = self._load_patterns()
        logger.info("DemoProvider initialized with pattern-based responses")
    
    def _load_patterns(self) -> List[Dict[str, Any]]:
        """Load patterns from data/patrones.json."""
        try:
            patterns_path = Path(__file__).parent.parent.parent / "data" / "patrones.json"
            with open(patterns_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('patrones', [])
        except Exception as e:
            logger.warning(f"Could not load patterns: {e}")
            return []
    
    def invoke(self, messages: List[BaseMessage]) -> AIMessage:
        """
        Generate demo response using pattern matching.
        
        Args:
            messages: List of messages (last one is typically user query)
        
        Returns:
            AIMessage with pattern-based response
        """
        # Extract query from last message
        last_message = messages[-1] if messages else None
        query = last_message.content if last_message else ""
        
        # Find relevant pattern based on keywords
        relevant_pattern = self._find_relevant_pattern(query)
        
        if relevant_pattern:
            response = self._format_pattern_response(relevant_pattern)
        else:
            response = self._default_response()
        
        return AIMessage(content=response)
    
    def _find_relevant_pattern(self, query: str) -> Optional[Dict[str, Any]]:
        """Find most relevant pattern based on query keywords."""
        query_lower = query.lower()
        
        # Priority species keywords
        species_map = {
            'delfín': 'delfín',
            'delfin': 'delfín',
            'dolphin': 'delfín',
            'cachalote': 'cachalote',
            'sperm whale': 'cachalote',
            'ballena': 'ballena jorobada',
            'whale': 'ballena jorobada',
            'orca': 'orca',
            'bonobo': 'bonobo',
            'chimpancé': 'chimpancé',
            'chimpance': 'chimpancé',
            'chimp': 'chimpancé',
            'mono vervet': 'mono vervet',
            'vervet': 'mono vervet',
            'cuervo': 'cuervo',
            'raven': 'cuervo',
            'crow': 'cuervo',
            'loro': 'loro gris africano',
            'parrot': 'loro gris africano',
            'carbonero': 'carbonero japonés',
            'tit': 'carbonero japonés',
            'elefante': 'elefante',
            'elephant': 'elefante'
        }
        
        # Find species in query
        detected_species = None
        for keyword, species in species_map.items():
            if keyword in query_lower:
                detected_species = species
                break
        
        # Return first matching pattern for that species
        if detected_species:
            for pattern in self.patterns:
                if pattern.get('especie', '').lower() == detected_species.lower():
                    return pattern
        
        # Fallback: return first pattern
        return self.patterns[0] if self.patterns else None
    
    def _format_pattern_response(self, pattern: Dict[str, Any]) -> str:
        """Format a pattern into a natural language response."""
        especie = pattern.get('especie', 'Unknown species')
        familia = pattern.get('familia', 'Animal')
        senal = pattern.get('señal', 'Unknown signal')
        significado = pattern.get('significado', 'Unknown meaning')
        confianza = pattern.get('confianza_base', 85)
        fuente = pattern.get('fuente', 'Scientific literature')
        
        response = f"""**Species identified:** {especie.title()} ({familia.title()})

**Signal observed:** {senal}

**Communicative meaning:**
{significado}

**Confidence level:** {confianza}%

**Scientific basis:** {fuente}

**Recommended action:** Record the spectrogram/temporal sequence and compare with known dialects or repertoires of the population."""
        
        return response
    
    def _default_response(self) -> str:
        """Default response when no pattern matches."""
        return """**Bioacoustic Signal Detected (Demo Mode)**

Animal communication signal registered with structural patterns. 
To obtain detailed syntactic and referential analysis with advanced AI, 
please configure an API key in your `.env` file.

**Recommended action:** Gather more observational data and acoustic recordings for complete analysis."""


class OpenAIProvider:
    """OpenAI provider wrapper for GPT-4o and GPT-4o-mini."""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        """
        Initialize OpenAI provider.
        
        Args:
            api_key: OpenAI API key
            model: Model name (gpt-4o or gpt-4o-mini)
        """
        from langchain_openai import ChatOpenAI
        
        self.model = model
        self.llm = ChatOpenAI(
            api_key=api_key,
            model=model,
            temperature=0.7
        )
        logger.info(f"OpenAIProvider initialized with model: {model}")
    
    def invoke(self, messages: List[BaseMessage]) -> AIMessage:
        """
        Invoke OpenAI model.
        
        Args:
            messages: List of messages
        
        Returns:
            AIMessage response
        """
        return self.llm.invoke(messages)


class AnthropicProvider:
    """Anthropic provider wrapper for Claude 3.5 Sonnet."""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-5-sonnet-20241022"):
        """
        Initialize Anthropic provider.
        
        Args:
            api_key: Anthropic API key
            model: Model name (Claude 3.5 Sonnet)
        """
        from langchain_anthropic import ChatAnthropic
        
        self.model = model
        self.llm = ChatAnthropic(
            api_key=api_key,
            model=model,
            temperature=0.7
        )
        logger.info(f"AnthropicProvider initialized with model: {model}")
    
    def invoke(self, messages: List[BaseMessage]) -> AIMessage:
        """
        Invoke Anthropic model.
        
        Args:
            messages: List of messages
        
        Returns:
            AIMessage response
        """
        return self.llm.invoke(messages)


class GoogleProvider:
    """Google provider wrapper for Gemini 1.5 Pro."""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-1.5-pro"):
        """
        Initialize Google provider.
        
        Args:
            api_key: Google API key
            model: Model name (gemini-1.5-pro)
        """
        from langchain_google_genai import ChatGoogleGenerativeAI
        
        self.model = model
        self.llm = ChatGoogleGenerativeAI(
            google_api_key=api_key,
            model=model,
            temperature=0.7
        )
        logger.info(f"GoogleProvider initialized with model: {model}")
    
    def invoke(self, messages: List[BaseMessage]) -> AIMessage:
        """
        Invoke Google model.
        
        Args:
            messages: List of messages
        
        Returns:
            AIMessage response
        """
        return self.llm.invoke(messages)
