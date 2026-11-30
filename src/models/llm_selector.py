"""
LLM Selector with circuit breaker pattern and task-based routing.
"""
import logging
import time
from typing import List, Dict, Any, Optional
from enum import Enum
from tenacity import retry, stop_after_attempt, wait_exponential
from langchain_core.messages import BaseMessage, AIMessage

logger = logging.getLogger(__name__)


class TaskType(str, Enum):
    """Task types for routing to appropriate models."""
    DECODE = "decode"
    TRANSLATE = "translate"
    ANALYZE = "analyze"


class CircuitState(str, Enum):
    """Circuit breaker states."""
    CLOSED = "closed"  # Normal operation
    OPEN = "open"  # Circuit broken, skip provider
    HALF_OPEN = "half_open"  # Testing if provider recovered


class ProviderCircuit:
    """Circuit breaker for a single provider."""
    
    def __init__(self, failure_threshold: int = 5, recovery_timeout: int = 60):
        """
        Initialize circuit breaker.
        
        Args:
            failure_threshold: Consecutive failures before opening circuit
            recovery_timeout: Seconds before attempting recovery (half-open)
        """
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.consecutive_failures = 0
        self.state = CircuitState.CLOSED
        self.last_failure_time = 0
    
    def record_success(self):
        """Record successful call."""
        self.consecutive_failures = 0
        self.state = CircuitState.CLOSED
        logger.debug("Circuit breaker: success recorded, state CLOSED")
    
    def record_failure(self):
        """Record failed call."""
        self.consecutive_failures += 1
        self.last_failure_time = time.time()
        
        if self.consecutive_failures >= self.failure_threshold:
            self.state = CircuitState.OPEN
            logger.warning(f"Circuit breaker: OPEN after {self.consecutive_failures} failures")
        else:
            logger.debug(f"Circuit breaker: failure {self.consecutive_failures}/{self.failure_threshold}")
    
    def can_attempt(self) -> bool:
        """Check if provider can be attempted."""
        if self.state == CircuitState.CLOSED:
            return True
        
        if self.state == CircuitState.OPEN:
            # Check if recovery timeout passed
            if time.time() - self.last_failure_time >= self.recovery_timeout:
                self.state = CircuitState.HALF_OPEN
                logger.info("Circuit breaker: transitioning to HALF_OPEN for recovery attempt")
                return True
            return False
        
        # HALF_OPEN state - allow one attempt
        return True


class LLMSelector:
    """
    LLM selector with circuit breaker and task-based routing.
    
    Routes tasks to appropriate models:
    - decode: GPT-4o-mini (fast pattern recognition)
    - translate: Claude 3.5 Sonnet (superior language generation)
    - analyze: Gemini 1.5 Pro (multimodal analysis)
    
    Falls back to demo mode if all providers fail.
    """
    
    def __init__(
        self,
        primary_provider: Any,
        fallback_providers: Optional[List[Any]] = None,
        task_model_map: Optional[Dict[str, str]] = None
    ):
        """
        Initialize LLM selector.
        
        Args:
            primary_provider: Primary provider instance
            fallback_providers: List of fallback provider instances
            task_model_map: Optional mapping of task types to provider names
        """
        self.primary_provider = primary_provider
        self.fallback_providers = fallback_providers or []
        self.demo_provider = None
        
        # Circuit breakers for each provider
        self.circuits = {
            'primary': ProviderCircuit(),
            **{f'fallback_{i}': ProviderCircuit() for i in range(len(self.fallback_providers))}
        }
        
        # Task routing (can be customized)
        self.task_model_map = task_model_map or {}
        
        logger.info(f"LLMSelector initialized with {len(self.fallback_providers)} fallback providers")
    
    def select_model(self, task_type: TaskType) -> Any:
        """
        Select best model for task type.
        
        Args:
            task_type: Type of task (decode/translate/analyze)
        
        Returns:
            Selected provider instance
        """
        # For now, return primary provider
        # Task routing can be enhanced with specific provider selection
        return self.primary_provider
    
    def invoke_with_retry(
        self,
        messages: List[BaseMessage],
        task_type: TaskType = TaskType.TRANSLATE
    ) -> AIMessage:
        """
        Invoke LLM with retry logic and circuit breaker.
        
        Args:
            messages: Messages to send to LLM
            task_type: Type of task for routing
        
        Returns:
            AIMessage response
        """
        # Try primary provider first
        if self.circuits['primary'].can_attempt():
            try:
                response = self._invoke_with_exponential_backoff(
                    self.primary_provider,
                    messages
                )
                self.circuits['primary'].record_success()
                return response
            except Exception as e:
                logger.error(f"Primary provider failed: {e}")
                self.circuits['primary'].record_failure()
        else:
            logger.warning("Primary provider circuit is OPEN, skipping")
        
        # Try fallback providers
        for i, fallback in enumerate(self.fallback_providers):
            circuit_key = f'fallback_{i}'
            
            if self.circuits[circuit_key].can_attempt():
                try:
                    response = self._invoke_with_exponential_backoff(
                        fallback,
                        messages
                    )
                    self.circuits[circuit_key].record_success()
                    logger.info(f"Fallback provider {i} succeeded")
                    return response
                except Exception as e:
                    logger.error(f"Fallback provider {i} failed: {e}")
                    self.circuits[circuit_key].record_failure()
            else:
                logger.warning(f"Fallback provider {i} circuit is OPEN, skipping")
        
        # All providers failed, fall back to demo mode
        logger.warning("All providers failed, falling back to demo mode")
        return self._fallback_to_demo(messages)
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10)
    )
    def _invoke_with_exponential_backoff(
        self,
        provider: Any,
        messages: List[BaseMessage]
    ) -> AIMessage:
        """
        Invoke provider with exponential backoff retry.
        
        Args:
            provider: Provider instance
            messages: Messages to send
        
        Returns:
            AIMessage response
        """
        return provider.invoke(messages)
    
    def _fallback_to_demo(self, messages: List[BaseMessage]) -> AIMessage:
        """
        Fallback to demo provider when all real providers fail.
        
        Args:
            messages: Messages to send
        
        Returns:
            AIMessage from demo provider
        """
        if self.demo_provider is None:
            from src.models.providers import DemoProvider
            self.demo_provider = DemoProvider()
        
        return self.demo_provider.invoke(messages)
    
    def get_circuit_status(self) -> Dict[str, str]:
        """
        Get status of all circuit breakers.
        
        Returns:
            Dictionary mapping provider names to circuit states
        """
        return {
            name: circuit.state.value
            for name, circuit in self.circuits.items()
        }
