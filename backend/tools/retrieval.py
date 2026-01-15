"""
Retrieval Tool for EliseAI SDR Chatbot

Defines the LangChain tool that the agent uses to search the knowledge base.
"""

import os
import logging
from typing import Optional
from datetime import datetime

from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_chroma import Chroma

from vectorstore.knowledge_base import get_or_create_vectorstore, search_knowledge_base

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("eliseai.tools")

# Global vectorstore instance (initialized lazily)
_vectorstore: Optional[Chroma] = None


def get_vectorstore() -> Chroma:
    """Get or create the global vectorstore instance."""
    global _vectorstore
    if _vectorstore is None:
        _vectorstore = get_or_create_vectorstore()
    return _vectorstore


def initialize_vectorstore(force_rebuild: bool = False) -> None:
    """
    Initialize the vectorstore explicitly.
    Call this at application startup.
    """
    global _vectorstore
    _vectorstore = get_or_create_vectorstore(force_rebuild=force_rebuild)


@tool
def search_eliseai_knowledge(query: str) -> str:
    """
    Search EliseAI's knowledge base for relevant information about products, 
    services, use cases, and solutions.
    
    Use this tool to find accurate information about:
    - LeasingAI: AI-powered leasing assistant
    - ResidentAI: Resident communication and services
    - MaintenanceAI: Maintenance workflow automation
    - DelinquencyAI: Payment reminders and collections
    - EliseCRM: Automation-focused CRM platform
    - LeaseAudits: Lease compliance and auditing
    - VoiceAI: Phone call handling
    - Case studies and success metrics
    - Industry insights and best practices
    
    Args:
        query: The search query to find relevant information
        
    Returns:
        Formatted string with relevant information from the knowledge base
    """
    # Log tool invocation
    logger.info("=" * 60)
    logger.info("🔧 TOOL CALL: search_eliseai_knowledge")
    logger.info(f"📝 Query: \"{query}\"")
    logger.info(f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("-" * 60)
    
    vectorstore = get_vectorstore()
    results = search_knowledge_base(query, vectorstore, k=5)
    
    if not results:
        logger.info("❌ No results found")
        logger.info("=" * 60)
        return "No relevant information found in the knowledge base."
    
    # Log retrieved sources
    logger.info(f"✅ Found {len(results)} relevant sources:")
    for i, result in enumerate(results, 1):
        title = result["metadata"].get("title", "Unknown")
        score = result.get("relevance_score", "N/A")
        logger.info(f"   [{i}] {title} (score: {score:.4f})" if isinstance(score, float) else f"   [{i}] {title}")
    logger.info("=" * 60)
    
    # Format results for the agent
    formatted_output = []
    formatted_output.append(f"Found {len(results)} relevant sources:\n")
    
    for i, result in enumerate(results, 1):
        title = result["metadata"].get("title", "Unknown")
        author = result["metadata"].get("author", "Unknown")
        date = result["metadata"].get("date", "Unknown")
        content = result["content"]
        
        formatted_output.append(f"--- Source {i}: {title} ---")
        formatted_output.append(f"Author: {author} | Date: {date}")
        formatted_output.append(f"Content:\n{content}\n")
    
    return "\n".join(formatted_output)


# List of all available tools for the agent
TOOLS = [search_eliseai_knowledge]

