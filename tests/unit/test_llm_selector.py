"""Unit tests for LLM Selector with circuit breaker."""
import pytest
from unittest.mock import Mock, MagicMock
from langchain_core.messages import AIMessage, HumanMessage
from src.models.llm_selector import LLMSelector, TaskType, CircuitState, ProviderCircuit
from src.models.providers import DemoProvider


class TestProviderCircuit:
    """Test circuit breaker functionality."""
    
    def test_circuit_starts_closed(self):
        """Circuit should start in CLOSED state."""
        circuit = ProviderCircuit()
        assert circuit.state == CircuitState.CLOSED
        assert circuit.consecutive_failures == 0
    
    def test_circuit_opens_after_threshold_failures(self):
        """Circuit should OPEN after reaching failure threshold."""
        circuit = ProviderCircuit(failure_threshold=5)
        
        # Record 4 failures - should stay CLOSED
        for _ in range(4):
            circuit.record_failure()
            assert circuit.state == CircuitState.CLOSED
        
        # 5th failure should OPEN circuit
        circuit.record_failure()
        assert circuit.state == CircuitState.OPEN
        assert circuit.consecutive_failures == 5
    
    def test_circuit_resets_on_success(self):
        """Circuit should reset failure count on success."""
        circuit = ProviderCircuit()
        
        circuit.record_failure()
        circuit.record_failure()
        assert circuit.consecutive_failures == 2
        
        circuit.record_success()
        assert circuit.consecutive_failures == 0
        assert circuit.state == CircuitState.CLOSED
    
    def test_circuit_transitions_to_half_open(self):
        """Circuit should transition to HALF_OPEN after recovery timeout."""
        import time
        circuit = ProviderCircuit(failure_threshold=2, recovery_timeout=1)
        
        # Open the circuit
        circuit.record_failure()
        circuit.record_failure()
        assert circuit.state == CircuitState.OPEN
        assert not circuit.can_attempt()
        
        # Wait for recovery timeout
        time.sleep(1.1)
        
        # Should now allow attempt (HALF_OPEN)
        assert circuit.can_attempt()
        assert circuit.state == CircuitState.HALF_OPEN


class TestLLMSelector:
    """Test LLM Selector routing and fallback logic."""
    
    def test_selector_initialization(self):
        """Selector should initialize with primary and fallback providers."""
        primary = DemoProvider()
        fallback1 = DemoProvider()
        fallback2 = DemoProvider()
        
        selector = LLMSelector(
            primary_provider=primary,
            fallback_providers=[fallback1, fallback2]
        )
        
        assert selector.primary_provider == primary
        assert len(selector.fallback_providers) == 2
        assert 'primary' in selector.circuits
        assert 'fallback_0' in selector.circuits
        assert 'fallback_1' in selector.circuits
    
    def test_selector_uses_primary_on_success(self):
        """Selector should use primary provider when it succeeds."""
        primary = Mock()
        primary.invoke.return_value = AIMessage(content="Primary response")
        
        selector = LLMSelector(primary_provider=primary)
        
        messages = [HumanMessage(content="Test")]
        response = selector.invoke_with_retry(messages)
        
        assert response.content == "Primary response"
        primary.invoke.assert_called_once()
    
    def test_selector_fallback_on_primary_failure(self):
        """Selector should fallback when primary fails."""
        primary = Mock()
        primary.invoke.side_effect = Exception("Primary failed")
        
        fallback = Mock()
        fallback.invoke.return_value = AIMessage(content="Fallback response")
        
        selector = LLMSelector(
            primary_provider=primary,
            fallback_providers=[fallback]
        )
        
        messages = [HumanMessage(content="Test")]
        response = selector.invoke_with_retry(messages)
        
        assert response.content == "Fallback response"
        fallback.invoke.assert_called()
    
    def test_circuit_breaker_opens_after_failures(self):
        """Circuit breaker should open after consecutive failures."""
        primary = Mock()
        primary.invoke.side_effect = Exception("Always fails")
        
        selector = LLMSelector(primary_provider=primary)
        
        # Trigger 5 failures to open circuit
        messages = [HumanMessage(content="Test")]
        for _ in range(5):
            try:
                selector.invoke_with_retry(messages)
            except:
                pass
        
        # Circuit should be OPEN
        assert selector.circuits['primary'].state == CircuitState.OPEN
    
    def test_demo_mode_fallback(self):
        """Selector should fallback to demo mode when all providers fail."""
        primary = Mock()
        primary.invoke.side_effect = Exception("Failed")
        
        fallback = Mock()
        fallback.invoke.side_effect = Exception("Failed")
        
        selector = LLMSelector(
            primary_provider=primary,
            fallback_providers=[fallback]
        )
        
        messages = [HumanMessage(content="delfín whistle")]
        response = selector.invoke_with_retry(messages)
        
        # Should get demo response
        assert isinstance(response, AIMessage)
        assert len(response.content) > 0
    
    def test_task_type_routing(self):
        """Selector should route tasks based on task type."""
        primary = DemoProvider()
        selector = LLMSelector(primary_provider=primary)
        
        # Test all task types
        for task_type in [TaskType.DECODE, TaskType.TRANSLATE, TaskType.ANALYZE]:
            model = selector.select_model(task_type)
            assert model is not None
    
    def test_retry_with_exponential_backoff(self):
        """Selector should retry with exponential backoff."""
        attempt_count = [0]
        
        def failing_invoke(messages):
            attempt_count[0] += 1
            if attempt_count[0] < 2:
                raise Exception("Temporary failure")
            return AIMessage(content="Success on retry")
        
        primary = Mock()
        primary.invoke.side_effect = failing_invoke
        
        selector = LLMSelector(primary_provider=primary)
        
        messages = [HumanMessage(content="Test")]
        response = selector.invoke_with_retry(messages)
        
        # Should have retried and succeeded
        assert response.content == "Success on retry"
        assert attempt_count[0] == 2
