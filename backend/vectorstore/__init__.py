"""
Vectorstore module for EliseAI SDR Chatbot

Handles ChromaDB vector storage and knowledge base operations.
"""

from .knowledge_base import (
    load_articles,
    create_documents_from_articles,
    chunk_documents,
    get_or_create_vectorstore,
    search_knowledge_base,
    ARTICLES_PATH,
    CHROMA_PERSIST_DIR,
    COLLECTION_NAME,
)

__all__ = [
    "load_articles",
    "create_documents_from_articles", 
    "chunk_documents",
    "get_or_create_vectorstore",
    "search_knowledge_base",
    "ARTICLES_PATH",
    "CHROMA_PERSIST_DIR",
    "COLLECTION_NAME",
]

