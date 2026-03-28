"""
Core logic for the Orchestrator Agent.

The orchestrator's job is simple:
  1. Receive a user query.
  2. Decide which sub-agent can best handle it (using Claude as a router).
  3. Forward the query to that sub-agent via the A2A protocol.
  4. Return the sub-agent's response to the caller.

This keeps the orchestrator thin — it does routing, not domain work.
"""

import os
from uuid import uuid4

import google.genai as genai
from google.genai.types import GenerateContentConfig
import httpx

from a2a.client import A2AClient, A2ACardResolver
from a2a.types import MessageSendParams, SendMessageRequest

from common.utils import extract_text_from_response

# ── Sub-agent URLs ─────────────────────────────────────────────────────────
# In production these would be service-discovery URLs or env vars.
MOVIE_AGENT_URL = os.environ.get("MOVIE_AGENT_URL", "http://localhost:8001")
IPL_AGENT_URL = os.environ.get("IPL_AGENT_URL", "http://localhost:8002")

# ── Routing prompt ─────────────────────────────────────────────────────────
# We ask Claude to classify the intent with a very short, deterministic answer
# so parsing is trivial and token cost is minimal.
_ROUTING_SYSTEM = """\
You are a routing classifier for a multi-agent system.
Given a user query, reply with EXACTLY one of these labels and nothing else:

  movie_reviewer  — the query is about a movie or TV show review/rating
  ipl_news        — the query is about IPL cricket scores, news, or players
  unknown         — the query doesn't fit either category

Output the label only, no punctuation, no explanation."""


async def route_and_execute(user_query: str) -> str:
    """
    Classify the user query and delegate to the appropriate A2A sub-agent.

    Returns the sub-agent's text response, or a fallback message if the
    query doesn't match any known agent.
    """
    # ── Step 1: Classify intent ────────────────────────────────────────────
    client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])
    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=user_query,
        config=GenerateContentConfig(system_instruction=_ROUTING_SYSTEM)
    )
    route = response.candidates[0].content.parts[0].text.strip().lower()
    print(f"[Orchestrator] Routing '{user_query[:60]}...' → {route}")

    # ── Step 2: Delegate via A2A ───────────────────────────────────────────
    if route == "movie_reviewer":
        return await _call_a2a_agent(MOVIE_AGENT_URL, user_query)
    elif route == "ipl_news":
        return await _call_a2a_agent(IPL_AGENT_URL, user_query)
    else:
        return (
            "I can help with two things:\n"
            "  🎬 **Movie reviews** — ask me about any film or TV show\n"
            "  🏏 **IPL cricket** — ask me about scores, standings, or news\n\n"
            "Try: 'Review Kalki 2898-AD' or 'Who won last night's IPL match?'"
        )


async def _call_a2a_agent(agent_url: str, message: str) -> str:
    """
    Send a message to an A2A agent server and return the text response.

    This is the A2A client side:
      1. Fetch the agent card from /.well-known/agent.json
      2. Build a SendMessageRequest (A2A JSON-RPC payload)
      3. POST it to the agent and parse the response
    """
    async with httpx.AsyncClient(timeout=120.0) as http_client:
        # A2AClient discovers the agent's endpoint from its published Agent Card
        resolver = A2ACardResolver(httpx_client=http_client, base_url=agent_url)
        card = await resolver.get_agent_card(".well-known/agent-card.json")
        a2a_client = A2AClient(httpx_client=http_client, agent_card=card)

        request = SendMessageRequest(
            id=uuid4().hex,
            jsonrpc="2.0",
            method="message/send",
            params=MessageSendParams(
                message={
                    "role": "user",
                    "parts": [{"type": "text", "text": message}],
                    "messageId": uuid4().hex,   # Each message needs a unique ID
                }
            )
        )

        response = await a2a_client.send_message(request)
        print(response)  # Log the full response for debugging
        return extract_text_from_response(response)
