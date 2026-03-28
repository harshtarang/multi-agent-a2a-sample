"""
A simple test client to interact with the Orchestrator via A2A.

Run this after all three servers are up:
    python test_client.py
"""

import asyncio
from uuid import uuid4

import httpx
from a2a.client import A2AClient
from a2a.types import MessageSendParams, SendMessageRequest
from dotenv import load_dotenv

load_dotenv()

ORCHESTRATOR_URL = "http://localhost:8000"


async def ask(query: str) -> str:
    """Send a query to the orchestrator and print the response."""
    async with httpx.AsyncClient(timeout=120.0) as http_client:
        client = await A2AClient.get_client_from_agent_card_url(
            http_client, ORCHESTRATOR_URL
        )
        request = SendMessageRequest(
            params=MessageSendParams(
                message={
                    "role": "user",
                    "parts": [{"type": "text", "text": query}],
                    "messageId": uuid4().hex,
                }
            )
        )
        response = await client.send_message(request)

        # Extract and return the text from the A2A response
        result = response.result
        if hasattr(result, "parts"):
            return "\n".join(
                p.root.text for p in result.parts if hasattr(p.root, "text")
            )
        return str(result)


async def main():
    test_queries = [
        "Review the movie Interstellar",
        "Who won the last IPL match and what was the scorecard?",
        "What's the weather today?",  # Should hit the 'unknown' fallback
    ]

    for query in test_queries:
        print(f"\n{'─'*60}")
        print(f"USER: {query}")
        print("─" * 60)
        response = await ask(query)
        print(f"AGENT:\n{response}")


if __name__ == "__main__":
    asyncio.run(main())
