"""
Entry point for the Orchestrator A2A server.

Run from the project root with:
    python -m orchestrator

The orchestrator is the single entry point for end users. It:
  - Exposes its own A2A Agent Card at /.well-known/agent-card.json
  - Accepts queries about movies OR IPL cricket
  - Internally routes each query to the right sub-agent via A2A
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

from orchestrator.agent_executor import OrchestratorAgentExecutor

load_dotenv()

PORT = 8000

# The orchestrator declares both capabilities as its own skills.
# Downstream clients don't need to know about the sub-agents.
movie_skill = AgentSkill(
    id="movie_review",
    name="Movie Review",
    description="Get a review summary for any movie or TV show.",
    tags=["movies", "reviews", "films"],
    examples=["Review Kalki 2898-AD", "Is Interstellar worth watching?"],
)

ipl_skill = AgentSkill(
    id="ipl_news",
    name="IPL News & Scores",
    description="Get latest IPL match scores, standings, and news.",
    tags=["ipl", "cricket", "sports"],
    examples=["Who won last night's IPL match?", "IPL points table today"],
)

agent_card = AgentCard(
    name="Multi-Agent Orchestrator",
    description=(
        "Orchestrator that routes queries to specialised sub-agents: "
        "a Movie Reviewer and an IPL News agent."
    ),
    url=f"http://localhost:{PORT}/",
    version="1.0.0",
    defaultInputModes=["text"],
    defaultOutputModes=["text"],
    capabilities=AgentCapabilities(streaming=False),
    skills=[movie_skill, ipl_skill],
)

if __name__ == "__main__":
    request_handler = DefaultRequestHandler(
        agent_executor=OrchestratorAgentExecutor(),
        task_store=InMemoryTaskStore(),
    )
    app = A2AStarletteApplication(
        agent_card=agent_card,
        http_handler=request_handler,
    ).build()

    print(f"🤖 Orchestrator Agent running on http://localhost:{PORT}")
    print(f"   Agent Card: http://localhost:{PORT}/.well-known/agent-card.json")
    print(f"   Sub-agents expected at :8001 (movies) and :8002 (ipl)")
    uvicorn.run(app, host="0.0.0.0", port=PORT)
