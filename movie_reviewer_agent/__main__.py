"""
Entry point for the Movie Reviewer A2A server.

Run from the project root with:
    python -m movie_reviewer_agent

The server exposes:
  GET  /.well-known/agent-card.json   → Agent Card (metadata + skills)
  POST /                          → A2A JSON-RPC endpoint (message/send)
"""

import uvicorn
from dotenv import load_dotenv

from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentSkill,
)

from movie_reviewer_agent.agent_executor import MovieReviewerAgentExecutor

load_dotenv()

PORT = 8001

# ── Agent Skill ────────────────────────────────────────────────────────────
# An AgentSkill describes one capability the agent offers.
# Clients and orchestrators use this to decide which agent to route to.
skill = AgentSkill(
    id="movie_review",
    name="Movie Review",
    description=(
        "Searches the web for critic and audience reviews of a given movie "
        "and returns a structured summary with an overall verdict."
    ),
    tags=["movies", "reviews", "films", "cinema"],
    examples=[
        "Review the movie Oppenheimer",
        "What do critics say about Dune Part 2?",
        "Is Interstellar worth watching?",
    ],
)

# ── Agent Card ─────────────────────────────────────────────────────────────
# The Agent Card is the agent's public identity — think of it as a business
# card that clients fetch from /.well-known/agent.json before sending tasks.
agent_card = AgentCard(
    name="Movie Reviewer Agent",
    description="An A2A agent that fetches and summarises movie reviews from the web.",
    url=f"http://localhost:{PORT}/",
    version="1.0.0",
    defaultInputModes=["text"],
    defaultOutputModes=["text"],
    capabilities=AgentCapabilities(streaming=False),
    skills=[skill],
)

if __name__ == "__main__":
    # Wire up the A2A server:
    #   DefaultRequestHandler  — routes A2A JSON-RPC calls to our executor
    #   InMemoryTaskStore      — tracks task state in memory (fine for dev)
    #   A2AStarletteApplication — builds the ASGI app with the agent card endpoint
    request_handler = DefaultRequestHandler(
        agent_executor=MovieReviewerAgentExecutor(),
        task_store=InMemoryTaskStore(),
    )
    app = A2AStarletteApplication(
        agent_card=agent_card,
        http_handler=request_handler,
    ).build()

    print(f"🎬 Movie Reviewer Agent running on http://localhost:{PORT}")
    print(f"   Agent Card: http://localhost:{PORT}/.well-known/agent-card.json")
    uvicorn.run(app, host="0.0.0.0", port=PORT)
