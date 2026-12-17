"""Serve an ADK FastAPI + A2A app configured with ``session_service_uri='null://'``."""

from __future__ import annotations

from pathlib import Path

import uvicorn
from fastapi import FastAPI
from google.adk.cli.fast_api import get_fast_api_app

import adk_null_session  # noqa: F401

AGENTS_DIR = Path(__file__).resolve().parent / "agents"


def create_app(*, web: bool = False, a2a: bool = True) -> FastAPI:
    """Build a FastAPI application using ``NullSessionService`` via ``null://``."""
    return get_fast_api_app(
        agents_dir=str(AGENTS_DIR),
        session_service_uri="null://",
        use_local_storage=False,
        web=web,
        a2a=a2a,
    )


app = create_app()

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
