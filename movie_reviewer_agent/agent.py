"""

Core logic for the Movie Reviewer Agent.

This module is intentionally framework-agnostic — it just takes a movie title
string and returns a review summary string. The A2A layer (agent_executor.py)
wraps this and handles all the protocol details.
"""

import os
import google.genai as genai
from google.genai.types import GenerateContentConfig

_SYSTEM_PROMPT = """\
You are a movie review expert. When given a movie title, provide a
concise but thorough review summary based on general knowledge and critic consensus, structured as follows:

1. **Overall verdict** – one sentence
2. **What critics loved** – 2-3 bullet points
3. **What critics didn't like** – 1-2 bullet points
4. **Audience score** – if available
5. **Worth watching?** – a clear yes/no recommendation with a reason

Keep the tone informative and neutral. Cite sources where helpful.
"""


async def review_movie(movie_title: str) -> str:
    """
    Provide a review summary for `movie_title` based on general knowledge.

    Uses Gemini to generate a review summary.
    """
    client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])
    query = f"Find and summarize reviews for the movie: {movie_title}"
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=query,
        config=GenerateContentConfig(system_instruction=_SYSTEM_PROMPT)
    )
    return response.candidates[0].content.parts[0].text
