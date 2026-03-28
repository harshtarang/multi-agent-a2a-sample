# Multi-Agent System with A2A Protocol

A simple multi-agent system built with Google's [A2A (Agent2Agent) protocol](https://a2a-protocol.org).
Two specialised agents sit behind an orchestrator that routes user queries to the right one.

```
User
 │
 ▼
Orchestrator Agent  (port 8000)  ← A2A Server + A2A Client
 │                │
 ▼                ▼
Movie Reviewer   IPL News Agent
Agent            (port 8002)
(port 8001)
```

## Agents

| Agent | Port | What it does |
|---|---|---|
| **Orchestrator** | 8000 | Classifies user intent with Claude, routes to a sub-agent via A2A |
| **MovieReviewerAgent** | 8001 | Searches the web for critic reviews and returns a summary |
| **IplNewsAgent** | 8002 | Fetches latest IPL scores, standings, and news from the web |

## Key A2A Concepts Demonstrated

- **Agent Card** — each agent publishes metadata at `/.well-known/agent.json`
- **AgentSkill** — structured description of what an agent can do
- **AgentExecutor** — the bridge between A2A protocol and your business logic
- **A2AClient** — how the orchestrator calls sub-agents as an A2A client
- **EventQueue** — how agents push responses back to callers
- **InMemoryTaskStore** — lightweight task state management

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set your API key
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 3. Start the agents (3 separate terminals)

**Terminal 1 — Movie Reviewer Agent:**
```bash
python -m movie_reviewer_agent
```

**Terminal 2 — IPL News Agent:**
```bash
python -m ipl_news_agent
```

**Terminal 3 — Orchestrator:**
```bash
python -m orchestrator
```

### 4. Test it
```bash
python test_client.py
```

Or curl it directly:
```bash
curl -X POST http://localhost:8000 \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "message/send",
    "id": "1",
    "params": {
      "message": {
        "role": "user",
        "parts": [{"type": "text", "text": "Review the movie RRR"}],
        "messageId": "test-001"
      }
    }
  }'
```

## Project Structure

```
multi_agent_a2a/
├── requirements.txt
├── .env.example
├── test_client.py            # Interactive test client
├── common/
│   └── utils.py              # Shared A2A helpers
├── movie_reviewer_agent/
│   ├── agent.py              # Core logic (Claude + web search)
│   ├── agent_executor.py     # A2A AgentExecutor
│   └── __main__.py           # Server entry point + Agent Card
├── ipl_news_agent/
│   ├── agent.py
│   ├── agent_executor.py
│   └── __main__.py
└── orchestrator/
    ├── agent.py              # Routing logic + A2A client calls
    ├── agent_executor.py
    └── __main__.py
```
