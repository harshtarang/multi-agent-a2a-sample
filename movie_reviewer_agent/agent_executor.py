"""
A2A AgentExecutor for the Movie Reviewer Agent.

The AgentExecutor is the bridge between the A2A protocol and your agent's
business logic. It receives a RequestContext (the incoming A2A task) and
writes results back via an EventQueue.
"""

from typing_extensions import override

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.utils import new_agent_text_message

from common.utils import get_user_text
from movie_reviewer_agent.agent import review_movie


class MovieReviewerAgentExecutor(AgentExecutor):
    """Handles A2A tasks for the Movie Reviewer Agent."""

    @override
    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """
        Called by the A2A server for each incoming message/send request.

        1. Extract the user's movie query from the request context.
        2. Call the core agent logic to fetch and summarise reviews.
        3. Push the result back onto the event queue as an agent message.
        """
        user_query = get_user_text(context)
        result = await review_movie(user_query)
        # new_agent_text_message wraps the string in a proper A2A Message object
        await event_queue.enqueue_event(new_agent_text_message(result))

    @override
    async def cancel(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        # Cancellation isn't needed for this simple synchronous agent
        raise NotImplementedError("Cancellation is not supported by this agent.")