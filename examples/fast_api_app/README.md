# `get_fast_api_app(a2a=True)` Custom Script Example

## Overview

This example demonstrates wiring `adk-null-session` into a custom FastAPI + A2A
server script via `google.adk.cli.fast_api.get_fast_api_app(..., a2a=True)`.

- [`main.py`](main.py) imports `adk_null_session` directly before calling
  `get_fast_api_app(session_service_uri="null://", a2a=True, ...)`, so `null://`
  is registered in ADK's global `ServiceRegistry` without needing `services.py`
  inside [`agents/`](agents/).
- [`agents/echo_agent/agent.json`](agents/echo_agent/agent.json) provides the
  minimal required `AgentCard` fields because `get_fast_api_app(a2a=True)`
  only mounts A2A routes for agent directories containing `agent.json`.

## Prerequisites

`adk-null-session` does not install the A2A SDK by default. Install the A2A
extras appropriate to your ADK version before running with `a2a=True`:

```sh
python -m pip install 'google-adk[a2a]'
```

## Run

From the repository root:

```sh
python examples/fast_api_app/main.py
```

Or launch via Uvicorn directly:

```sh
uvicorn main:app --app-dir examples/fast_api_app --host 127.0.0.1 --port 8000
```

`create_app()` defaults to `web=False` and `a2a=True` so it mounts the A2A
endpoint at `/a2a/echo_agent` without requiring Web UI static assets. Pass
`create_app(web=True)` if you also want `/dev-ui/`.

## Sample Inputs

Fetch the Agent Card, send two A2A JSON-RPC `message/send` requests sharing the
same `contextId`, and verify ADK holds no sessions:

```sh
curl -s http://127.0.0.1:8000/a2a/echo_agent/.well-known/agent-card.json

curl -s -X POST http://127.0.0.1:8000/a2a/echo_agent \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":"req-1","method":"message/send","params":{"message":{"messageId":"m1","contextId":"shared-context","role":"user","parts":[{"kind":"text","text":"first"}]}}}'

curl -s -X POST http://127.0.0.1:8000/a2a/echo_agent \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":"req-2","method":"message/send","params":{"message":{"messageId":"m2","contextId":"shared-context","role":"user","parts":[{"kind":"text","text":"second"}]}}}'

curl -s http://127.0.0.1:8000/apps/echo_agent/users/u1/sessions
```

Both `message/send` calls return `Echo: ... (events in session: 1)`, and
`GET .../sessions` returns `[]`.

## Caveats

- **A2A `TaskStore` retention is separate.** By default `get_fast_api_app(a2a=True)`
  still uses an in-memory A2A task store. Configure `task_store_uri` separately
  if supported and needed.
- **Single-turn / self-contained requests only.** Earlier turns are not retained
  by `NullSessionService` even when `contextId` is reused.
