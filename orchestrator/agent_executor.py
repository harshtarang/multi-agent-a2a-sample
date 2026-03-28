"""
A2A AgentExecutor for the Orchestrator Agent.

The orchestrator is itself an A2A server — it just happens to also be
an A2A client that delegates work to the sub-agents.
"""

from typing_extensions import override

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.utils import new_agent_text_message

from common.utils import get_user_text
from orchestrator.agent import route_and_execute


class OrchestratorAgentExecutor(AgentExecutor):
    """Routes incoming A2A tasks to the appropriate sub-agent."""

    @override
    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        user_query = get_user_text(context)
        result = await route_and_execute(user_query)
        await event_queue.enqueue_event(new_agent_text_message(result))

    @override
    async def cancel(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        raise NotImplementedError("Cancellation is not supported.")
