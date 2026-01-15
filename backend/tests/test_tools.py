"""
Tests for the Tools Module

Run with: python -m tests.test_tools
"""

import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.retrieval import (
    search_eliseai_knowledge,
    get_vectorstore,
    initialize_vectorstore,
    TOOLS
)


def test_vectorstore_initialization():
    """Test that vectorstore can be initialized."""
    print("\n[Test 1] Initializing vectorstore...")
    
    vectorstore = get_vectorstore()
    count = vectorstore._collection.count()
    
    assert count > 0, "Vectorstore is empty"
    print(f"✓ Vectorstore initialized with {count} chunks")
    
    return vectorstore


def test_tool_definition():
    """Test that the tool is properly defined."""
    print("\n[Test 2] Checking tool definition...")
    
    assert len(TOOLS) > 0, "No tools defined"
    assert search_eliseai_knowledge in TOOLS, "search_eliseai_knowledge not in TOOLS"
    
    # Check tool has required attributes
    assert hasattr(search_eliseai_knowledge, 'name'), "Tool missing 'name'"
    assert hasattr(search_eliseai_knowledge, 'description'), "Tool missing 'description'"
    
    print(f"✓ Tool defined: {search_eliseai_knowledge.name}")
    print(f"  Description: {search_eliseai_knowledge.description[:100]}...")


def test_search_tool_leasingai():
    """Test searching for LeasingAI information."""
    print("\n[Test 3] Testing search: 'What is LeasingAI?'...")
    
    result = search_eliseai_knowledge.invoke("What is LeasingAI?")
    
    assert result, "No result returned"
    assert "No relevant information found" not in result, "Search found no results"
    assert "Source" in result, "Result not properly formatted"
    
    # Check that relevant content is found
    result_lower = result.lower()
    assert any(kw in result_lower for kw in ["leasing", "leasingai", "tour", "prospect"]), \
        "Result doesn't contain expected keywords"
    
    print(f"✓ Search returned relevant results")
    print(f"  Preview: {result[:200]}...")


def test_search_tool_delinquency():
    """Test searching for delinquency information."""
    print("\n[Test 4] Testing search: 'How does EliseAI help with rent collection?'...")
    
    result = search_eliseai_knowledge.invoke("How does EliseAI help with rent collection?")
    
    assert result, "No result returned"
    assert "No relevant information found" not in result, "Search found no results"
    
    result_lower = result.lower()
    assert any(kw in result_lower for kw in ["delinquency", "payment", "rent", "collection"]), \
        "Result doesn't contain expected keywords"
    
    print(f"✓ Search returned relevant results")
    print(f"  Preview: {result[:200]}...")


def test_search_tool_crm():
    """Test searching for CRM information."""
    print("\n[Test 5] Testing search: 'Tell me about EliseCRM features'...")
    
    result = search_eliseai_knowledge.invoke("Tell me about EliseCRM features")
    
    assert result, "No result returned"
    assert "No relevant information found" not in result, "Search found no results"
    
    result_lower = result.lower()
    assert any(kw in result_lower for kw in ["crm", "elisecrm", "automation"]), \
        "Result doesn't contain expected keywords"
    
    print(f"✓ Search returned relevant results")
    print(f"  Preview: {result[:200]}...")


def run_all_tests():
    """Run all tool tests."""
    print("=" * 60)
    print("EliseAI Tools - Test Suite")
    print("=" * 60)
    
    try:
        # Test 1: Vectorstore initialization
        test_vectorstore_initialization()
        
        # Test 2: Tool definition
        test_tool_definition()
        
        # Test 3-5: Search tool functionality
        test_search_tool_leasingai()
        test_search_tool_delinquency()
        test_search_tool_crm()
        
        print("\n" + "=" * 60)
        print("All tests passed! Tools are ready.")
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
