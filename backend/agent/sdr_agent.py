"""
SDR Agent for EliseAI Chatbot

Configures and runs the LangChain agent with tool calling capabilities.
"""

import os
from typing import List, Dict, Any, Optional

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.prebuilt import create_react_agent

from prompts.sdr_prompt import SDR_SYSTEM_PROMPT
from tools.retrieval import TOOLS, initialize_vectorstore

# Load environment variables
load_dotenv()

# Configuration
MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
TEMPERATURE = 0.7


def create_sdr_agent(
    model_name: str = MODEL_NAME,
    temperature: float = TEMPERATURE,
    verbose: bool = False
):
    """
    Create and return the SDR agent.
    
    Args:
        model_name: OpenAI model to use
        temperature: Model temperature (0-1)
        verbose: Whether to print agent steps (not used with langgraph)
    
    Returns:
        Agent ready to handle conversations
    """
    # Initialize the LLM
    llm = ChatOpenAI(
        model=model_name,
        temperature=temperature
    )
    
    # Create the agent with system prompt using prompt parameter
    agent = create_react_agent(
        llm, 
        TOOLS,
        prompt=SDR_SYSTEM_PROMPT
    )
    
    return agent


def convert_history_to_messages(history: List[Dict[str, str]]) -> List:
    """
    Convert chat history from dict format to LangChain message objects.
    
    Args:
        history: List of {"role": "user"|"assistant", "content": "..."}
    
    Returns:
        List of LangChain message objects
    """
    messages = []
    for msg in history:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        
        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role == "assistant":
            messages.append(AIMessage(content=content))
    
    return messages


class SDRChatbot:
    """
    High-level wrapper for the SDR chatbot.
    Manages conversation state and agent execution.
    """
    
    def __init__(self, verbose: bool = False):
        """Initialize the chatbot."""
        self.agent = create_sdr_agent(verbose=verbose)
        self.chat_history: List = []
    
    def chat(self, user_message: str) -> str:
        """
        Send a message and get a response.
        
        Args:
            user_message: The user's message
        
        Returns:
            The agent's response
        """
        # Build messages with history
        messages = self.chat_history + [HumanMessage(content=user_message)]
        
        # Run the agent
        result = self.agent.invoke({"messages": messages})
        
        # Extract the last AI message
        response = ""
        for msg in reversed(result.get("messages", [])):
            if isinstance(msg, AIMessage) and msg.content:
                response = msg.content
                break
        
        if not response:
            response = "I'm sorry, I couldn't process that request."
        
        # Update chat history
        self.chat_history.append(HumanMessage(content=user_message))
        self.chat_history.append(AIMessage(content=response))
        
        return response
    
    def chat_with_history(
        self, 
        user_message: str, 
        history: List[Dict[str, str]]
    ) -> str:
        """
        Send a message with provided history (stateless mode).
        
        Args:
            user_message: The user's message
            history: List of {"role": "user"|"assistant", "content": "..."}
        
        Returns:
            The agent's response
        """
        chat_history = convert_history_to_messages(history)
        messages = chat_history + [HumanMessage(content=user_message)]
        
        result = self.agent.invoke({"messages": messages})
        
        # Extract the last AI message
        response = ""
        for msg in reversed(result.get("messages", [])):
            if isinstance(msg, AIMessage) and msg.content:
                response = msg.content
                break
        
        return response if response else "I'm sorry, I couldn't process that request."
    
    def reset(self):
        """Clear the conversation history."""
        self.chat_history = []


# Global agent instance (initialized lazily)
_agent = None
_chatbot: Optional[SDRChatbot] = None


def get_agent(verbose: bool = False):
    """Get or create the global agent instance."""
    global _agent
    if _agent is None:
        _agent = create_sdr_agent(verbose=verbose)
    return _agent


def get_chatbot(verbose: bool = False) -> SDRChatbot:
    """Get or create the global chatbot instance."""
    global _chatbot
    if _chatbot is None:
        _chatbot = SDRChatbot(verbose=verbose)
    return _chatbot


def initialize_agent(force_rebuild_vectorstore: bool = False, verbose: bool = False) -> None:
    """
    Initialize the agent and vectorstore at application startup.
    
    Args:
        force_rebuild_vectorstore: Whether to rebuild the vectorstore
        verbose: Whether to enable verbose agent output
    """
    global _agent, _chatbot
    
    # Initialize vectorstore first
    initialize_vectorstore(force_rebuild=force_rebuild_vectorstore)
    
    # Create agent
    _agent = create_sdr_agent(verbose=verbose)
    _chatbot = SDRChatbot(verbose=verbose)
    
    print("SDR Agent initialized successfully")
