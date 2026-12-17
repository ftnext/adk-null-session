# `adk web --a2a` / `adk api_server --a2a` Example (`services.py`)

## Overview

This example demonstrates serving an A2A (Agent-to-Agent) endpoint with
`adk-null-session` using ADK's CLI servers (`adk web --a2a` and
`adk api_server --a2a`).

- [`services.py`](services.py) imports `adk_null_session` so ADK's startup
  loader registers the `null://` scheme before `--session_service_uri null://`
  is resolved.
- [`echo_agent/agent.json`](echo_agent/agent.json) provides the minimal
  required `AgentCard` fields because ADK's `--a2a` flag only mounts agent
  subdirectories that contain an `agent.json` file.
- [`echo_agent/agent.py`](echo_agent/agent.py) runs locally without LLM
  credentials and includes `len(ctx.session.events)` in each response.

## Prerequisites

`adk-null-session` does not install the A2A SDK by default. Install the A2A
extras appropriate to your ADK version before running with `--a2a`:

```sh
python -m pip install 'google-adk[a2a]'
```

## Run

From the repository root:

```sh
adk web --a2a --session_service_uri null:// examples/adk_web
```

Or without the Web UI:

```sh
adk api_server --a2a --session_service_uri null:// examples/adk_web
```

When running `adk web`, the Dev UI is at `http://127.0.0.1:8000/dev-ui/` and
the A2A endpoint is mounted at `/a2a/echo_agent`.

> [!NOTE]
> Do not combine `--no_use_local_storage` with `--session_service_uri null://`
> on the CLI; ADK rejects combining those flags.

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

With `--session_service_uri null://`:

- Turn 1 returns `Echo: first (events in session: 1)`
- Turn 2 returns `Echo: second (events in session: 1)`
- `GET .../sessions` returns `[]`

Compare with `--session_service_uri memory://`, where turn 2 returns
`Echo: second (events in session: 3)` because turn 1's user and model events
were retained.

## Caveats

- **A2A `TaskStore` retention is separate.** ADK's `--a2a` server still uses
  an in-memory A2A task store by default (unless `--task_store_uri` is
  configured on ADK versions that support it).
- **Single-turn / self-contained requests only.** If a `RemoteA2aAgent` calls
  this server with a reused `context_id`, earlier turns are not retained by
  `NullSessionService`.
- **Web UI features that rely on stored sessions** (history browsing,
  evaluation sets against stored sessions, resume, or rewind) are unavailable
  with `null://`.
