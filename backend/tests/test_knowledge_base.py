"""
Tests for the Knowledge Base Module

Run with: python -m tests.test_knowledge_base
Or: pytest tests/test_knowledge_base.py -v
"""

import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vectorstore.knowledge_base import (
    load_articles,
    create_documents_from_articles,
    chunk_documents,
    get_or_create_vectorstore,
    search_knowledge_base,
    ARTICLES_PATH,
    CHROMA_PERSIST_DIR
)


def test_load_articles():
    """Test loading articles from JSON files."""
    print("\n[Test 1] Loading articles...")
    articles = load_articles()
    
    assert len(articles) > 0, "No articles loaded"
    assert len(articles) == 92, f"Expected 92 articles, got {len(articles)}"
    
    # Check article structure
    sample = articles[0]
    assert "title" in sample, "Article missing 'title'"
    assert "main_content" in sample, "Article missing 'main_content'"
    
    print(f"✓ Loaded {len(articles)} articles")
    
    # Show sample article titles
    print("\nSample articles:")
    for article in articles[:5]:
        print(f"  - {article.get('title', 'Unknown')}")
    
    return articles


def test_create_documents(articles):
    """Test converting articles to LangChain Documents."""
    print("\n[Test 2] Creating documents...")
    documents = create_documents_from_articles(articles)
    
    assert len(documents) == len(articles), "Document count mismatch"
    
    # Check document structure
    doc = documents[0]
    assert doc.page_content, "Document has no content"
    assert "title" in doc.metadata, "Document missing 'title' metadata"
    
    print(f"✓ Created {len(documents)} documents")
    return documents


def test_chunk_documents(documents):
    """Test splitting documents into chunks."""
    print("\n[Test 3] Chunking documents...")
    chunks = chunk_documents(documents)
    
    assert len(chunks) > len(documents), "Chunking should create more pieces than original docs"
    
    avg_size = sum(len(c.page_content) for c in chunks) // len(chunks)
    print(f"✓ Created {len(chunks)} chunks")
    print(f"  Average chunk size: {avg_size} chars")
    
    return chunks


def test_vectorstore(force_rebuild: bool = False):
    """Test creating/loading the ChromaDB vectorstore."""
    print("\n[Test 4] Creating vectorstore (this may take a moment)...")
    
    vectorstore = get_or_create_vectorstore(force_rebuild=force_rebuild)
    count = vectorstore._collection.count()
    
    assert count > 0, "Vectorstore is empty"
    print(f"✓ Vectorstore ready with {count} chunks")
    
    return vectorstore


def test_search_queries(vectorstore):
    """Test searching the knowledge base."""
    print("\n[Test 5] Testing search queries...")
    
    test_queries = [
        ("What is LeasingAI?", ["leasing", "LeasingAI"]),
        ("How does EliseAI reduce delinquency?", ["delinquency", "payment"]),
        ("What is EliseCRM?", ["CRM", "EliseCRM"])
    ]
    
    for query, expected_keywords in test_queries:
        print(f"\n  Query: '{query}'")
        results = search_knowledge_base(query, vectorstore, k=2)
        
        assert len(results) > 0, f"No results for query: {query}"
        
        for i, result in enumerate(results, 1):
            title = result["metadata"].get("title", "Unknown")
            score = result["relevance_score"]
            preview = result["content"][:100].replace("\n", " ") + "..."
            print(f"    [{i}] {title} (score: {score:.4f})")
            print(f"        {preview}")
    
    print("\n✓ Search queries completed successfully")


def run_all_tests(force_rebuild: bool = True):
    """Run all knowledge base tests."""
    print("=" * 60)
    print("EliseAI Knowledge Base - Test Suite")
    print("=" * 60)
    
    try:
        # Test 1: Load articles
        articles = test_load_articles()
        
        # Test 2: Create documents
        documents = test_create_documents(articles)
        
        # Test 3: Chunk documents
        chunks = test_chunk_documents(documents)
        
        # Test 4: Create/load vectorstore
        vectorstore = test_vectorstore(force_rebuild=force_rebuild)
        
        # Test 5: Search queries
        test_search_queries(vectorstore)
        
        print("\n" + "=" * 60)
        print("All tests passed! Knowledge base is ready.")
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
    import argparse
    
    parser = argparse.ArgumentParser(description="Test the EliseAI Knowledge Base")
    parser.add_argument(
        "--rebuild", 
        action="store_true", 
        help="Force rebuild the vectorstore"
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="Quick test - skip vectorstore rebuild if exists"
    )
    args = parser.parse_args()
    
    force_rebuild = args.rebuild or not args.quick
    success = run_all_tests(force_rebuild=force_rebuild)
    exit(0 if success else 1)
