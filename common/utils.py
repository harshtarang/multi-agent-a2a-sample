"""
Shared utilities for extracting data from A2A request/response objects.
"""

from a2a.server.agent_execution import RequestContext


def get_user_text(context: RequestContext) -> str:
    """
    Extract the plain text from the user's message in an A2A RequestContext.

    A2A messages are made up of 'parts' (text, file, data). This helper
    grabs the first text part, which is all we need for these simple agents.
    """
    if context.message and context.message.parts:
        for part in context.message.parts:
            # Each part is a union type; text parts have a `.text` attribute
            if hasattr(part.root, "text"):
                return part.root.text
    return ""


def extract_text_from_response(response) -> str:
    """
    Extract the reply text from an A2A SendMessageResponse.

    The result can be either a Message (for simple responses) or a Task
    (for multi-step work). We handle both cases here.
    """

    result = response.root.result

    # Simple Message response
    if hasattr(result, "parts"):
        texts = [
            part.root.text
            for part in result.parts
            if hasattr(part.root, "text")
        ]
        return "\n".join(texts)

    # Task response — pull text out of the task's artifacts
    if hasattr(result, "artifacts"):
        for artifact in result.artifacts or []:
            for part in artifact.parts or []:
                if hasattr(part.root, "text"):
                    return part.root.text

    return "No text response received from agent."