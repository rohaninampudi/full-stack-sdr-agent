# EliseAI SDR Chatbot - Implementation Overview

## Quick Navigation

| Category | Files |
|----------|-------|
| **Core Backend** | [app.py](backend/app.py) • [agent/sdr_agent.py](backend/agent/sdr_agent.py) • [prompts/sdr_prompt.py](backend/prompts/sdr_prompt.py) |
| **RAG System** | [vectorstore/knowledge_base.py](backend/vectorstore/knowledge_base.py) • [tools/retrieval.py](backend/tools/retrieval.py) |
| **Tests** | [test_knowledge_base.py](backend/tests/test_knowledge_base.py) • [test_tools.py](backend/tests/test_tools.py) • [test_agent.py](backend/tests/test_agent.py) |
| **Frontend** | [App.tsx](frontend/src/App.tsx) |
| **Config** | [docker-compose.yml](docker-compose.yml) • [requirements.txt](backend/requirements.txt) |
| **Demo Resources** | [DEMO_PROMPTS.md](DEMO_PROMPTS.md) |

---

## Executive Summary

Built an AI-powered Sales Development Representative (SDR) chatbot that leverages Retrieval-Augmented Generation (RAG) to engage potential customers using EliseAI's actual blog content as its knowledge base.

**Key Achievement**: The chatbot provides grounded, accurate responses about EliseAI products by retrieving relevant content from 92 blog articles before generating responses—eliminating hallucination.

---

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

---

## RAG Pipeline

### 1. Knowledge Base Ingestion (One-time)
```
92 JSON Articles → Document Creation → Chunking (1000 chars) → OpenAI Embeddings → ChromaDB
```
📄 See: [vectorstore/knowledge_base.py](backend/vectorstore/knowledge_base.py)

### 2. Query Flow (Per Request)
```
User Query → Agent Decides Tool Call → Vector Similarity Search → Top 5 Chunks Retrieved → LLM Generates Grounded Response
```
📄 See: [tools/retrieval.py](backend/tools/retrieval.py) | [agent/sdr_agent.py](backend/agent/sdr_agent.py)

### Key RAG Decisions

| Decision | Rationale | Code |
|----------|-----------|------|
| **Chunk Size: 1000 chars** | Balances context richness with retrieval precision | [knowledge_base.py L26](backend/vectorstore/knowledge_base.py) |
| **Chunk Overlap: 200 chars** | Preserves context at chunk boundaries | [knowledge_base.py L27](backend/vectorstore/knowledge_base.py) |
| **Top-K: 5 results** | Provides enough context without token overflow | [retrieval.py L63](backend/tools/retrieval.py) |
| **Tool-based RAG** | Forces agent to search before answering—prevents hallucination | [sdr_agent.py](backend/agent/sdr_agent.py) |

---

## Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **LLM** | GPT-4o-mini | Fast, cost-effective generation |
| **Agent Framework** | LangGraph | ReAct agent with tool calling |
| **Vector Store** | ChromaDB | Persistent embeddings storage |
| **Embeddings** | OpenAI text-embedding-ada-002 | Semantic search |
| **Backend** | FastAPI | Async REST API |
| **Frontend** | React + TypeScript | Chat interface |
| **Containerization** | Docker Compose | Full stack deployment |

---

## Project Structure

| File | Purpose | Link |
|------|---------|------|
| `app.py` | FastAPI entry point, API routes | [backend/app.py](backend/app.py) |
| `vectorstore/knowledge_base.py` | Article loading, chunking, ChromaDB | [backend/vectorstore/knowledge_base.py](backend/vectorstore/knowledge_base.py) |
| `tools/retrieval.py` | `@tool search_eliseai_knowledge` | [backend/tools/retrieval.py](backend/tools/retrieval.py) |
| `prompts/sdr_prompt.py` | SDR persona system prompt | [backend/prompts/sdr_prompt.py](backend/prompts/sdr_prompt.py) |
| `agent/sdr_agent.py` | LangGraph ReAct agent | [backend/agent/sdr_agent.py](backend/agent/sdr_agent.py) |
| `tests/test_knowledge_base.py` | Knowledge base tests | [backend/tests/test_knowledge_base.py](backend/tests/test_knowledge_base.py) |
| `tests/test_tools.py` | Tool tests | [backend/tests/test_tools.py](backend/tests/test_tools.py) |
| `tests/test_agent.py` | Agent tests | [backend/tests/test_agent.py](backend/tests/test_agent.py) |
| `frontend/src/App.tsx` | React chat interface | [frontend/src/App.tsx](frontend/src/App.tsx) |

---

## Key Features

### 1. Grounded Responses (No Hallucination)
- Agent **must** call search tool before answering product questions
- All statistics and claims come directly from retrieved content
- System prompt explicitly forbids making up information
- 📄 See: [prompts/sdr_prompt.py](backend/prompts/sdr_prompt.py)

### 2. SDR Sales Persona
- Introduces itself as EliseAI sales assistant
- Asks discovery questions to understand pain points
- Maps customer needs to specific products
- Guides conversations toward booking demos
- 📄 See: [prompts/sdr_prompt.py](backend/prompts/sdr_prompt.py)

### 3. Conversation History
- Frontend maintains chat history
- Passed to agent for context continuity
- Enables multi-turn conversations
- 📄 See: [agent/sdr_agent.py](backend/agent/sdr_agent.py) (`chat_with_history` method)

### 4. Observability
- Detailed logging of tool calls
- Shows which articles are retrieved
- Request/response tracking for debugging
- 📄 See: [tools/retrieval.py](backend/tools/retrieval.py) and [app.py](backend/app.py)

---

## System Prompt Strategy

The SDR prompt instructs the agent to:

1. ✅ **Always search** the knowledge base before answering
2. ✅ **Only cite** information from search results
3. ✅ **Ask discovery questions** to understand needs
4. ✅ **Map pain points** to EliseAI products
5. ✅ **Guide toward demos** when interest is shown
6. ✅ **Admit uncertainty** when info isn't available

---

## Products the Bot Knows About

| Product | Capability |
|---------|------------|
| **LeasingAI** | 24/7 prospect inquiries, tour scheduling, 30% lead-to-lease improvement |
| **ResidentAI** | Resident communication, work orders, 15-day faster renewals |
| **DelinquencyAI** | Payment reminders, collections, 52% delinquency reduction |
| **EliseCRM** | Omnichannel CRM, call center, centralized scheduling |
| **VoiceAI** | Automated phone handling |
| **MaintenanceAI** | Maintenance workflow automation |
| **LeaseAudits** | Lease compliance review |

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/` | Health check |
| GET | `/api/health` | Detailed health status |
| POST | `/api/chat` | Chat with SDR agent |

### Chat Request
```json
{
  "message": "What is LeasingAI?",
  "history": [
    {"role": "user", "content": "Hi"},
    {"role": "assistant", "content": "Hello! How can I help?"}
  ]
}
```

### Chat Response
```json
{
  "response": "LeasingAI is an AI-powered leasing assistant..."
}
```

---

## What I Would Do With More Time

### Immediate Improvements
- [ ] **Streaming responses** - Better UX with token-by-token display
- [ ] **Frontend polish** - Welcome message, quick-reply buttons, typing indicator
- [ ] **Source citations** - Show which articles informed the response
- [ ] **Conversation persistence** - Save chats to database

### Context Window Management
Long conversations can exceed the LLM's context window. Two strategies to handle this:

| Strategy | How It Works | Trade-offs |
|----------|--------------|------------|
| **Eviction (Simple)** | Drop oldest messages when context exceeds limit | Fast, but loses early conversation context |
| **Summarization (Smart)** | Use a summarizer agent to compress old messages into a summary | Preserves key context, but adds latency and cost |

**Recommended approach**: Hybrid—keep last N messages verbatim + summarize older messages into a "conversation summary" prefix.

### Prompt Engineering Enhancements

#### Few-Shot Exemplars
Add example conversations to the system prompt to guide response style:
```
Example good response:
User: "What is LeasingAI?"
Assistant: "LeasingAI is our AI leasing assistant that... [cites specific stats]. 
What challenges are you facing with your current leasing process?"

Example bad response (avoid):
User: "What is LeasingAI?"
Assistant: "LeasingAI is great! You should buy it!" [no details, pushy]
```

#### Output Formatting & Structured Responses
- [ ] **JSON schema enforcement** - Use Pydantic models with `response_format` for structured outputs
- [ ] **Parsing guardrails** - Validate LLM outputs before returning to user
- [ ] **Fallback handling** - Graceful degradation when parsing fails

#### Decoding Parameter Tuning
Current: `temperature=0.7` (balanced creativity/consistency)

| Parameter | Value | Use Case |
|-----------|-------|----------|
| `temperature=0.3` | More deterministic | Factual product queries |
| `temperature=0.7` | Balanced | General conversation |
| `temperature=0.9` | More creative | Brainstorming, engagement |
| `top_p=0.9` | Nucleus sampling | Alternative to temperature |

**Improvement**: Dynamic temperature based on query type (lower for facts, higher for rapport).

#### Handling Refusals & Edge Cases
- [ ] **Competitor questions** - Redirect gracefully: "I focus on EliseAI, but I'd be happy to explain how we compare on [specific feature]"
- [ ] **Pricing requests** - Policy-driven response: "Pricing varies by portfolio size. I can connect you with our sales team for a custom quote."
- [ ] **Off-topic queries** - Gentle redirect: "I'm here to help with property management solutions. Is there something specific about EliseAI I can help with?"
- [ ] **Uncertainty acknowledgment** - When confidence is low: "I don't have specific information on that. Let me connect you with a specialist."

#### Message Role Layering
Current: Single system prompt. Improvement:

```
┌─────────────────────────────────────────┐
│ SYSTEM: Core SDR persona & rules        │  ← Immutable base behavior
├─────────────────────────────────────────┤
│ DEVELOPER: Session context, user tier   │  ← Dynamic per-session config
├─────────────────────────────────────────┤
│ USER: Actual conversation messages      │  ← User input
└─────────────────────────────────────────┘
```

This allows runtime customization without changing the base prompt.

### Advanced Features
- [ ] **Multi-query RAG** - Break complex questions into sub-queries
- [ ] **Hybrid search** - Combine semantic + keyword search
- [ ] **Reranking** - Use cross-encoder to improve retrieval precision
- [ ] **Guardrails** - Add content safety filters (LlamaGuard, NeMo)
- [ ] **Analytics** - Track common questions, conversion to demo requests
- [ ] **Confidence scoring** - Return confidence level with responses

### Production Readiness
- [ ] **Rate limiting** - Prevent API abuse
- [ ] **Authentication** - Secure endpoints
- [ ] **Monitoring** - Prometheus metrics, alerting
- [ ] **A/B testing** - Compare prompt variations
- [ ] **Cost tracking** - Monitor token usage per conversation

---

## Running the Demo

### Quick Links
| Resource | Link |
|----------|------|
| **Demo Prompts** | [DEMO_PROMPTS.md](DEMO_PROMPTS.md) |
| **Docker Compose** | [docker-compose.yml](docker-compose.yml) |
| **Requirements** | [backend/requirements.txt](backend/requirements.txt) |
| **Sample Articles** | [articles/](articles/) |

### Start the Stack
```bash
docker compose up --build
```

### Access Points
- **Frontend**: http://localhost:3000
- **Backend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### View Logs
```bash
docker compose logs -f backend
```

Look for:
- `🔧 TOOL CALL: search_eliseai_knowledge` - Shows RAG in action
- `✅ Found X relevant sources` - Retrieved articles
- `📤 AGENT RESPONSE` - Final output

📄 Logging implemented in: [tools/retrieval.py](backend/tools/retrieval.py) | [app.py](backend/app.py)

---

## Key Takeaways

1. **RAG eliminates hallucination** by grounding responses in actual content
2. **Tool-based architecture** gives the LLM control over when to search
3. **Clean separation of concerns** makes the codebase maintainable
4. **Comprehensive testing** at each layer ensures reliability
5. **Observable logging** makes debugging and demo-ing easy

---

*A full-stack AI project demonstrating RAG, LangGraph agents, and modern web development.*

