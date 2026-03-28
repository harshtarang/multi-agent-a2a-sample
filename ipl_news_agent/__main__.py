"""
Entry point for the IPL News A2A server.

Run from the project root with:
    python -m ipl_news_agent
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

from ipl_news_agent.agent_executor import IplNewsAgentExecutor

load_dotenv()

PORT = 8002

skill = AgentSkill(
    id="ipl_news",
    name="IPL News & Scores",
    description=(
        "Fetches the latest IPL match scores, results, points table, "
        "player stats, and news from the web."
    ),
    tags=["ipl", "cricket", "sports", "scores", "india"],
    examples=[
        "What was the score in last night's IPL match?",
        "Who is leading the IPL points table?",
        "How many runs did Virat Kohli score today?",
        "Latest IPL news",
    ],
)

agent_card = AgentCard(
    name="IPL News Agent",
    description="An A2A agent that answers questions about IPL scores, results, and news.",
    url=f"http://localhost:{PORT}/",
    version="1.0.0",
    defaultInputModes=["text"],
    defaultOutputModes=["text"],
    capabilities=AgentCapabilities(streaming=False),
    skills=[skill],
)

if __name__ == "__main__":
    request_handler = DefaultRequestHandler(
        agent_executor=IplNewsAgentExecutor(),
        task_store=InMemoryTaskStore(),
    )
    app = A2AStarletteApplication(
        agent_card=agent_card,
        http_handler=request_handler,
    ).build()

    print(f"🏏 IPL News Agent running on http://localhost:{PORT}")
    print(f"   Agent Card: http://localhost:{PORT}/.well-known/agent-card.json")
    uvicorn.run(app, host="0.0.0.0", port=PORT)
