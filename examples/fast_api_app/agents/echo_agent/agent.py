"""Minimal credential-free echo agent for the ``get_fast_api_app()`` example."""

from __future__ import annotations

from collections.abc import AsyncGenerator

from google.adk.agents.base_agent import BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events.event import Event
from google.genai import types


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
    description="Stateless echo agent that reports the session event count.",
)
