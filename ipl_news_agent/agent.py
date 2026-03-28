"""
Core logic for the IPL News Agent.

Handles any question about the Indian Premier League — live scores,
match results, points table, player stats, and latest news.
"""

import os
import google.genai as genai
from google.genai.types import GenerateContentConfig

_SYSTEM_PROMPT = """\
You are an IPL (Indian Premier League) cricket expert.
When asked about IPL matches, scores, standings, or news, provide information based on your knowledge:

- Accurate match scores or results
- Key player performances (top scorers, wicket-takers)
- Points table / standings if relevant
- Short news highlights if asked

Keep your response concise, factual, and well-formatted. Use bullet points where
appropriate. Note that information may not be the most current.
"""


async def get_ipl_info(query: str) -> str:
    """
    Answer an IPL-related query based on knowledge.

    Uses Gemini to provide IPL information.
    """
    client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=query,
        config=GenerateContentConfig(system_instruction=_SYSTEM_PROMPT)
    )
    return response.candidates[0].content.parts[0].text
