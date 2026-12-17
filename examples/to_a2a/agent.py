"""Expose an ADK agent over A2A using ``to_a2a()`` and ``NullSessionService``."""

from __future__ import annotations

from collections.abc import AsyncGenerator

import uvicorn
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.adk.agents.base_agent import BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events.event import Event
from google.adk.runners import Runner
from google.genai import types

from adk_null_session import NullSessionService

HOST = "127.0.0.1"
PORT = 8001


class EchoAgent(BaseAgent):
    """Echo the latest user message along with the session's event count."""

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        user_text = ""
        if ctx.user_content and ctx.user_content.parts:
            user_text = "".join(
                part.text for part in ctx.user_content.parts if part.text
            )
        event_count = len(ctx.session.events)
        yield Event(
            author=self.name,
            invocation_id=ctx.invocation_id,
            content=types.Content(
                role="model",
                parts=[
                    types.Part(
                        text=(
                            f"Echo: {user_text} "
                            f"(events in session: {event_count})"
                        )
                    )
                ],
            ),
        )


root_agent = EchoAgent(
    name="echo_agent",
    description="Stateless echo agent for demonstrating adk-null-session over A2A.",
)

runner = Runner(
    app_name=root_agent.name,
    agent=root_agent,
    session_service=NullSessionService(),
)

a2a_app = to_a2a(
    root_agent,
    host=HOST,
    port=PORT,
    runner=runner,
)

if __name__ == "__main__":
    uvicorn.run(a2a_app, host=HOST, port=PORT)
