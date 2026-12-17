"""End-to-end offline checks for the ``to_a2a()`` example."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest
from starlette.testclient import TestClient

from adk_null_session import NullSessionService

REPO_ROOT = Path(__file__).resolve().parent.parent
AGENT_PATH = REPO_ROOT / "examples" / "to_a2a" / "agent.py"


async def test_to_a2a_example_uses_null_session_service() -> None:
    pytest.importorskip("a2a")
    from a2a.utils.constants import AGENT_CARD_WELL_KNOWN_PATH

    spec = importlib.util.spec_from_file_location("to_a2a_example", AGENT_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    assert isinstance(module.runner.session_service, NullSessionService)

    with TestClient(module.a2a_app) as client:
        card_resp = client.get(AGENT_CARD_WELL_KNOWN_PATH)
        assert card_resp.status_code == 200, card_resp.text
        assert card_resp.json()["name"] == "echo_agent"

        for idx, text in enumerate(("first", "second"), start=1):
            rpc_resp = client.post(
                "/",
                json={
                    "jsonrpc": "2.0",
                    "id": f"req-{idx}",
                    "method": "message/send",
                    "params": {
                        "message": {
                            "messageId": f"m{idx}",
                            "contextId": "shared-context",
                            "role": "user",
                            "parts": [{"kind": "text", "text": text}],
                        }
                    },
                },
            )
            assert rpc_resp.status_code == 200, rpc_resp.text
            body = rpc_resp.json()
            assert body["id"] == f"req-{idx}"
            assert "error" not in body, body
            task = body["result"]
            assert task["status"]["state"] == "completed"
            artifact_texts = [
                part["text"]
                for artifact in task.get("artifacts", [])
                for part in artifact.get("parts", [])
                if part.get("kind") == "text"
            ]
            assert artifact_texts == [f"Echo: {text} (events in session: 1)"]

    listed = await module.runner.session_service.list_sessions(
        app_name=module.root_agent.name
    )
    assert listed.sessions == []
