"""End-to-end offline checks for the ``adk web --a2a`` example."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
AGENTS_DIR = REPO_ROOT / "examples" / "adk_web"


def test_adk_web_example_registers_null_uri_via_services_py() -> None:
    script = f"""
from fastapi.testclient import TestClient
from google.adk.cli.fast_api import get_fast_api_app
from google.adk.cli.service_registry import get_service_registry

registry = get_service_registry()
assert registry.create_session_service("null://") is None

app = get_fast_api_app(
    agents_dir={str(AGENTS_DIR)!r},
    session_service_uri="null://",
    use_local_storage=False,
    web=False,
)
assert type(registry.create_session_service("null://")).__name__ == "NullSessionService"

with TestClient(app) as client:
    apps_resp = client.get("/list-apps")
    assert apps_resp.status_code == 200, apps_resp.text
    assert "echo_agent" in apps_resp.json()

    sess_resp = client.post("/apps/echo_agent/users/u1/sessions", json={{}})
    assert sess_resp.status_code == 200, sess_resp.text
    session_id = sess_resp.json()["id"]

    for text in ("first", "second"):
        run_resp = client.post(
            "/run",
            json={{
                "app_name": "echo_agent",
                "user_id": "u1",
                "session_id": session_id,
                "new_message": {{"role": "user", "parts": [{{"text": text}}]}},
            }},
        )
        assert run_resp.status_code == 200, run_resp.text
        events = run_resp.json()
        texts = [
            part["text"]
            for event in events
            for part in (event.get("content") or {{}}).get("parts", [])
            if part.get("text")
        ]
        assert texts == [f"Echo: {{text}} (events in session: 1)"]

    list_resp = client.get("/apps/echo_agent/users/u1/sessions")
    assert list_resp.status_code == 200, list_resp.text
    assert list_resp.json() == []
"""
    subprocess.run([sys.executable, "-c", script], check=True)


def test_adk_web_example_a2a_endpoint() -> None:
    pytest.importorskip("a2a")
    script = f"""
from a2a.utils.constants import AGENT_CARD_WELL_KNOWN_PATH
from fastapi.testclient import TestClient
from google.adk.cli.fast_api import get_fast_api_app

app = get_fast_api_app(
    agents_dir={str(AGENTS_DIR)!r},
    session_service_uri="null://",
    use_local_storage=False,
    web=False,
    a2a=True,
)

with TestClient(app) as client:
    card_resp = client.get(f"/a2a/echo_agent{{AGENT_CARD_WELL_KNOWN_PATH}}")
    assert card_resp.status_code == 200, card_resp.text
    assert card_resp.json()["name"] == "echo_agent"

    for idx, text in enumerate(("first", "second"), start=1):
        rpc_resp = client.post(
            "/a2a/echo_agent",
            json={{
                "jsonrpc": "2.0",
                "id": f"req-{{idx}}",
                "method": "message/send",
                "params": {{
                    "message": {{
                        "messageId": f"m{{idx}}",
                        "contextId": "shared-context",
                        "role": "user",
                        "parts": [{{"kind": "text", "text": text}}],
                    }}
                }},
            }},
        )
        assert rpc_resp.status_code == 200, rpc_resp.text
        body = rpc_resp.json()
        assert body["id"] == f"req-{{idx}}"
        assert "error" not in body, body
        task = body["result"]
        assert task["status"]["state"] == "completed"
        artifact_texts = [
            part["text"]
            for artifact in task.get("artifacts", [])
            for part in artifact.get("parts", [])
            if part.get("kind") == "text"
        ]
        assert artifact_texts == [f"Echo: {{text}} (events in session: 1)"]

    list_resp = client.get("/apps/echo_agent/users/u1/sessions")
    assert list_resp.status_code == 200, list_resp.text
    assert list_resp.json() == []
"""
    subprocess.run([sys.executable, "-c", script], check=True)
