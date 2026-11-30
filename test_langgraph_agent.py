"""Test script for LangGraph-enabled FrankensteinAgent."""
from agent.frankenstein_agent import FrankensteinAgent

print("Testing FrankensteinAgent with LangGraph...")

# Test with LangGraph enabled
agent = FrankensteinAgent(use_langgraph=True)
print(f"✓ Agent initialized with LangGraph")

result = agent.traducir('Delfín emitiendo silbido firma individual')
print(f"✓ Species: {result['tipo_ser']}")
print(f"✓ Confidence: {result['confianza']}%")
print(f"✓ Mode: {result['modo']}")
print(f"\nTranslation preview:")
print(result['traduccion'][:200] + "...")

print("\n✓ LangGraph integration working!")
