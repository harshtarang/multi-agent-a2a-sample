"""
A2A AgentExecutor for the IPL News Agent.
"""

from typing_extensions import override

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.utils import new_agent_text_message

from common.utils import get_user_text
from ipl_news_agent.agent import get_ipl_info


class IplNewsAgentExecutor(AgentExecutor):
    """Handles A2A tasks for the IPL News Agent."""

    @override
    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        user_query = get_user_text(context)
        result = await get_ipl_info(user_query)
        await event_queue.enqueue_event(new_agent_text_message(result))

    @override
    async def cancel(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        raise NotImplementedError("Cancellation is not supported by this agent.")
