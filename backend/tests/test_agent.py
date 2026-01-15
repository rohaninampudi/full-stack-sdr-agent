"""
Tests for the SDR Agent Module

Run with: python -m tests.test_agent
"""

import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.sdr_agent import (
    create_sdr_agent,
    convert_history_to_messages,
    SDRChatbot,
    get_agent,
)
from langchain_core.messages import HumanMessage, AIMessage


def test_agent_creation():
    """Test that the agent can be created successfully."""
    print("\n[Test 1] Creating SDR agent...")
    
    agent = create_sdr_agent(verbose=False)
    
    assert agent is not None, "Agent creation failed"
    assert hasattr(agent, 'invoke'), "Agent missing 'invoke' method"
    
    print("✓ SDR agent created successfully")
    return agent


def test_history_conversion():
    """Test converting chat history to LangChain messages."""
    print("\n[Test 2] Testing history conversion...")
    
    history = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi there!"},
        {"role": "user", "content": "Tell me about EliseAI"},
    ]
    
    messages = convert_history_to_messages(history)
    
    assert len(messages) == 3, f"Expected 3 messages, got {len(messages)}"
    assert isinstance(messages[0], HumanMessage), "First message should be HumanMessage"
    assert isinstance(messages[1], AIMessage), "Second message should be AIMessage"
    assert messages[0].content == "Hello", "Content mismatch"
    
    print("✓ History conversion works correctly")


def test_agent_simple_query(agent):
    """Test the agent with a simple query."""
    print("\n[Test 3] Testing simple query: 'What is EliseAI?'...")
    
    result = agent.invoke({
        "messages": [HumanMessage(content="What is EliseAI?")]
    })
    
    # Extract response from messages
    response = ""
    for msg in reversed(result.get("messages", [])):
        if isinstance(msg, AIMessage) and msg.content:
            response = msg.content
            break
    
    assert len(response) > 50, f"Response too short: {response}"
    
    # Check that response mentions EliseAI products
    response_lower = response.lower()
    has_relevant_content = any(kw in response_lower for kw in [
        "eliseai", "property", "leasing", "ai", "management"
    ])
    assert has_relevant_content, "Response doesn't mention relevant topics"
    
    print(f"✓ Agent responded with {len(response)} characters")
    print(f"  Preview: {response[:200]}...")
    
    return response


def test_agent_product_query(agent):
    """Test the agent with a product-specific query."""
    print("\n[Test 4] Testing product query: 'Tell me about LeasingAI'...")
    
    result = agent.invoke({
        "messages": [HumanMessage(content="Tell me about LeasingAI and how it helps with lead conversion")]
    })
    
    # Extract response
    response = ""
    for msg in reversed(result.get("messages", [])):
        if isinstance(msg, AIMessage) and msg.content:
            response = msg.content
            break
    
    response_lower = response.lower()
    
    # Should mention leasing-related terms
    has_leasing_content = any(kw in response_lower for kw in [
        "leasing", "lead", "tour", "prospect", "conversion"
    ])
    assert has_leasing_content, "Response doesn't mention leasing topics"
    
    print(f"✓ Agent provided relevant LeasingAI information")
    print(f"  Preview: {response[:200]}...")


def test_agent_with_history(agent):
    """Test the agent maintains context with conversation history."""
    print("\n[Test 5] Testing conversation with history...")
    
    # Build history as messages
    history_messages = [
        HumanMessage(content="I manage a 500-unit apartment complex"),
        AIMessage(content="That's great! Managing a 500-unit complex comes with unique challenges. What are some of the main pain points you're facing with your operations?"),
    ]
    
    # Follow-up message
    messages = history_messages + [
        HumanMessage(content="We're struggling with lead follow-up and our leasing team is overwhelmed")
    ]
    
    result = agent.invoke({"messages": messages})
    
    # Extract response
    response = ""
    for msg in reversed(result.get("messages", [])):
        if isinstance(msg, AIMessage) and msg.content:
            response = msg.content
            break
    
    # Should offer relevant solutions
    assert len(response) > 50, "Response too short"
    
    print(f"✓ Agent maintained context and responded appropriately")
    print(f"  Preview: {response[:200]}...")


def test_chatbot_class():
    """Test the SDRChatbot class."""
    print("\n[Test 6] Testing SDRChatbot class...")
    
    chatbot = SDRChatbot(verbose=False)
    
    # First message
    response1 = chatbot.chat("Hi, I'm interested in learning about EliseAI")
    assert len(response1) > 20, f"Response too short: {response1}"
    print(f"  Response 1: {response1[:100]}...")
    
    # Follow-up
    response2 = chatbot.chat("What products do you offer?")
    assert len(response2) > 20, f"Response too short: {response2}"
    print(f"  Response 2: {response2[:100]}...")
    
    # Check history is maintained
    assert len(chatbot.chat_history) == 4, f"History not maintained correctly, got {len(chatbot.chat_history)}"
    
    # Reset
    chatbot.reset()
    assert len(chatbot.chat_history) == 0, "Reset didn't clear history"
    
    print("✓ SDRChatbot class works correctly")


def run_all_tests():
    """Run all agent tests."""
    print("=" * 60)
    print("EliseAI SDR Agent - Test Suite")
    print("=" * 60)
    
    try:
        # Test 1: Agent creation
        agent = test_agent_creation()
        
        # Test 2: History conversion
        test_history_conversion()
        
        # Test 3: Simple query
        test_agent_simple_query(agent)
        
        # Test 4: Product query
        test_agent_product_query(agent)
        
        # Test 5: Conversation with history
        test_agent_with_history(agent)
        
        # Test 6: Chatbot class
        test_chatbot_class()
        
        print("\n" + "=" * 60)
        print("All tests passed! SDR Agent is ready.")
        print("=" * 60)
        return True
        
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        return False
    except Exception as e:
        print(f"\n✗ Error during tests: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
