"""
Knowledge Base Module for EliseAI SDR Chatbot

Loads blog articles from JSON files, chunks them, embeds them using OpenAI,
and stores them in ChromaDB for retrieval.
"""

import os
import json
from typing import List, Dict, Any
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

# Load environment variables
load_dotenv()

# Configuration
ARTICLES_PATH = os.getenv("ARTICLES_PATH", "/articles")
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "/data/chroma_db")
COLLECTION_NAME = "eliseai_knowledge"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


def load_articles(articles_path: str = ARTICLES_PATH) -> List[Dict[str, Any]]:
    """Load all JSON articles from the articles directory."""
    articles = []
    path = Path(articles_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Articles directory not found: {articles_path}")
    
    json_files = list(path.glob("*.json"))
    
    for json_file in json_files:
        try:
            with open(json_file, "r", encoding="utf-8") as f:
                article = json.load(f)
                article["source_file"] = json_file.name
                articles.append(article)
        except json.JSONDecodeError as e:
            print(f"Warning: Could not parse {json_file.name}: {e}")
        except Exception as e:
            print(f"Warning: Error loading {json_file.name}: {e}")
    
    return articles


def create_documents_from_articles(articles: List[Dict[str, Any]]) -> List[Document]:
    """Convert articles to LangChain Documents with metadata."""
    documents = []
    
    for article in articles:
        # Combine title, summary, and main content for better context
        content = f"# {article.get('title', 'Untitled')}\n\n"
        
        if article.get('summary'):
            content += f"**Summary:** {article['summary']}\n\n"
        
        content += article.get('main_content', '')
        
        # Create document with metadata
        doc = Document(
            page_content=content,
            metadata={
                "title": article.get("title", "Unknown"),
                "author": article.get("author", "Unknown"),
                "date": article.get("date", "Unknown"),
                "summary": article.get("summary", ""),
                "source_file": article.get("source_file", "Unknown")
            }
        )
        documents.append(doc)
    
    return documents


def chunk_documents(documents: List[Document]) -> List[Document]:
    """Split documents into smaller chunks for better retrieval."""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n## ", "\n### ", "\n\n", "\n", " ", ""]
    )
    
    chunks = text_splitter.split_documents(documents)
    return chunks


def get_or_create_vectorstore(
    persist_directory: str = CHROMA_PERSIST_DIR,
    force_rebuild: bool = False
) -> Chroma:
    """
    Get existing ChromaDB vectorstore or create a new one.
    
    Args:
        persist_directory: Directory to persist ChromaDB
        force_rebuild: If True, rebuild the vectorstore from scratch
    
    Returns:
        Chroma vectorstore instance
    """
    embeddings = OpenAIEmbeddings()
    
    # Check if vectorstore already exists
    if os.path.exists(persist_directory) and not force_rebuild:
        print(f"Loading existing vectorstore from {persist_directory}")
        vectorstore = Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=embeddings,
            persist_directory=persist_directory
        )
        
        # Check if collection has documents
        collection_count = vectorstore._collection.count()
        if collection_count > 0:
            print(f"Loaded vectorstore with {collection_count} chunks")
            return vectorstore
        else:
            print("Vectorstore is empty, rebuilding...")
    
    # Build vectorstore from articles
    print("Building vectorstore from articles...")
    
    # Load and process articles
    articles = load_articles()
    print(f"Loaded {len(articles)} articles")
    
    documents = create_documents_from_articles(articles)
    print(f"Created {len(documents)} documents")
    
    chunks = chunk_documents(documents)
    print(f"Split into {len(chunks)} chunks")
    
    # Create vectorstore
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=persist_directory
    )
    
    print(f"Vectorstore created and persisted to {persist_directory}")
    return vectorstore


def search_knowledge_base(
    query: str,
    vectorstore: Chroma = None,
    k: int = 5
) -> List[Dict[str, Any]]:
    """
    Search the knowledge base for relevant content.
    
    Args:
        query: Search query
        vectorstore: ChromaDB vectorstore (will load default if None)
        k: Number of results to return
    
    Returns:
        List of results with content and metadata
    """
    if vectorstore is None:
        vectorstore = get_or_create_vectorstore()
    
    results = vectorstore.similarity_search_with_score(query, k=k)
    
    formatted_results = []
    for doc, score in results:
        formatted_results.append({
            "content": doc.page_content,
            "metadata": doc.metadata,
            "relevance_score": score
        })
    
    return formatted_results

