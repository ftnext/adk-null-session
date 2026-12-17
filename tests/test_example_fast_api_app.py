"""End-to-end offline checks for the ``get_fast_api_app(a2a=True)`` example."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
EXAMPLE_DIR = REPO_ROOT / "examples" / "fast_api_app"


def test_fast_api_app_example_runs_without_services_py() -> None:
    pytest.importorskip("a2a")
    assert not (EXAMPLE_DIR / "agents" / "services.py").exists()

    main_path = EXAMPLE_DIR / "main.py"
    script = f"""
import importlib.util
from a2a.utils.constants import AGENT_CARD_WELL_KNOWN_PATH
from fastapi.testclient import TestClient

spec = importlib.util.spec_from_file_location("fast_api_example", {str(main_path)!r})
assert spec is not None and spec.loader is not None
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

with TestClient(module.app) as client:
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
