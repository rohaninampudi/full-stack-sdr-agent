# EliseAI SDR Chatbot

An AI-powered Sales Development Representative (SDR) chatbot that leverages Retrieval-Augmented Generation (RAG) to engage potential customers using EliseAI's blog content as its knowledge base.

## Overview

This project demonstrates building a conversational AI assistant that can:

1. **Retrieve and understand content** from a knowledge base of 92 blog articles
2. **Simulate an SDR persona** by leveraging this content to answer questions accurately
3. **Engage potential customers**, understand their needs, and pitch solutions
4. **Maintain natural conversations** with effective sales techniques and context retention

## Key Features

- **RAG-Powered Responses**: All responses are grounded in actual content from the knowledge base, eliminating hallucination
- **Tool-Based Architecture**: LangGraph agent decides when to search the knowledge base
- **SDR Persona**: Bot introduces itself, asks discovery questions, and guides toward demos
- **Conversation History**: Multi-turn conversations with context retention
- **Observable Logging**: Detailed logs show tool calls and retrieved content

## Tech Stack

| Layer | Technology |
|-------|------------|
| **LLM** | GPT-4o-mini |
| **Agent Framework** | LangGraph (ReAct agent with tool calling) |
| **Vector Store** | ChromaDB |
| **Embeddings** | OpenAI text-embedding-ada-002 |
| **Backend** | FastAPI (Python) |
| **Frontend** | React + TypeScript + Tailwind CSS |
| **Containerization** | Docker Compose |

## EliseAI Products the Bot Knows About

| Product | Capability |
|---------|------------|
| **LeasingAI** | 24/7 prospect inquiries, tour scheduling, lead-to-lease improvement |
| **ResidentAI** | Resident communication, work orders, faster renewals |
| **DelinquencyAI** | Payment reminders, collections, delinquency reduction |
| **EliseCRM** | Omnichannel CRM, call center, centralized scheduling |
| **VoiceAI** | Automated phone handling |
| **MaintenanceAI** | Maintenance workflow automation |
| **LeaseAudits** | Lease compliance review |

## Getting Started

### Prerequisites

- Docker and Docker Compose
- OpenAI API key

### Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/eliseai-sdr-chatbot.git
   cd eliseai-sdr-chatbot
   ```

2. Create a `.env` file in the `backend/` directory:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```

3. Start the application:
   ```bash
   docker-compose up
   ```

4. Access the application:
   - **Frontend**: http://localhost:3000
   - **Backend API**: http://localhost:8000
   - **API Docs**: http://localhost:8000/docs

## Project Structure

```
├── articles/               # 92 JSON blog articles (title, author, date, summary, content)
├── backend/                # Python FastAPI application
│   ├── app.py              # API router and endpoints
│   ├── agent/              # LangGraph SDR agent
│   ├── prompts/            # System prompts for SDR persona
│   ├── tools/              # RAG retrieval tool
│   ├── vectorstore/        # ChromaDB knowledge base
│   └── tests/              # Unit tests
│
├── database/               # SQLite database
│   ├── data/               # Database files + ChromaDB persistence
│   └── init/               # Initialization scripts
│
├── frontend/               # React + TypeScript application
│   └── src/
│       └── App.tsx         # Chat interface component
│
├── docker-compose.yml      # Multi-container Docker configuration
└── IMPLEMENTATION_OVERVIEW.md  # Detailed technical documentation
```

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                           FRONTEND                                   │
│                     React + TypeScript + Tailwind                    │
│                         localhost:3000                               │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │ POST /api/chat
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                           BACKEND                                    │
│                    FastAPI + LangChain + LangGraph                   │
│                         localhost:8000                               │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                      SDR Agent (LangGraph)                    │   │
│  │  ┌─────────────┐    ┌─────────────┐    ┌─────────────────┐   │   │
│  │  │ GPT-4o-mini │◄──►│ Tool Router │◄──►│ search_eliseai_ │   │   │
│  │  │    LLM      │    │             │    │   knowledge()   │   │   │
│  │  └─────────────┘    └─────────────┘    └────────┬────────┘   │   │
│  └─────────────────────────────────────────────────┼────────────┘   │
│                                                    │                 │
│  ┌─────────────────────────────────────────────────▼────────────┐   │
│  │                    ChromaDB Vector Store                      │   │
│  │              896 embedded chunks from 92 articles             │   │
│  └───────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

## How It Works

1. **Knowledge Base Ingestion**: 92 JSON articles are chunked (1000 chars with 200 char overlap) and embedded into ChromaDB
2. **User Query**: User sends a message through the chat interface
3. **Agent Decision**: LangGraph agent decides whether to search the knowledge base
4. **Vector Search**: Top 5 most relevant chunks are retrieved via semantic similarity
5. **Grounded Response**: LLM generates a response using only the retrieved content

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/` | Health check |
| GET | `/api/health` | Detailed health status |
| POST | `/api/chat` | Chat with SDR agent |

### Example Request

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is LeasingAI?", "history": []}'
```

## Future Improvements

- Streaming responses for better UX
- Source citations showing which articles informed the response
- Conversation persistence to database
- Multi-query RAG for complex questions
- Hybrid search (semantic + keyword)
- Rate limiting and authentication for production
