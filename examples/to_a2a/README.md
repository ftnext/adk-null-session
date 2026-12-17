# `to_a2a()` Example

## Overview

This example demonstrates exposing an ADK agent as an A2A (Agent-to-Agent)
HTTP service with `google.adk.a2a.utils.agent_to_a2a.to_a2a()` backed by
`NullSessionService`.

Unlike `adk web` and `get_fast_api_app()`, `to_a2a()` does not resolve a
`session_service_uri`. Instead, [`agent.py`](agent.py) constructs a `Runner`
with `session_service=NullSessionService()` and passes it directly via
`to_a2a(..., runner=runner)`.

## Prerequisites

`adk-null-session` does not install the A2A SDK by default. Install the A2A
extras appropriate to your ADK version before running this example:

```sh
python -m pip install 'google-adk[a2a]'
```

(In this repository's dev environment, `python -m pip install -e '.[dev]'` also
installs `a2a-sdk[http-server]>=0.3.25,<1`.)

## Run

From the repository root:

```sh
uvicorn agent:a2a_app --app-dir examples/to_a2a --host 127.0.0.1 --port 8001
```

Or run directly:

```sh
python examples/to_a2a/agent.py
```

## Sample Inputs

Fetch the generated Agent Card and send two A2A JSON-RPC `message/send`
requests sharing the same `contextId`:

```sh
curl -s http://127.0.0.1:8001/.well-known/agent-card.json

curl -s -X POST http://127.0.0.1:8001/ \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":"req-1","method":"message/send","params":{"message":{"messageId":"m1","contextId":"shared-context","role":"user","parts":[{"kind":"text","text":"first"}]}}}'

curl -s -X POST http://127.0.0.1:8001/ \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":"req-2","method":"message/send","params":{"message":{"messageId":"m2","contextId":"shared-context","role":"user","parts":[{"kind":"text","text":"second"}]}}}'
```

Even with the same `contextId`, both responses have `status.state` equal to
`"completed"` and artifact text showing `(events in session: 1)`, because ADK's
session service discards invocation history between requests.

## Caveats

- **A2A `TaskStore` retention is separate.** By default `to_a2a()` still uses
  an in-memory A2A task store. Configure `task_store=` separately if you also
  need custom task retention or eviction.
- **Single-turn / self-contained requests only.** If a `RemoteA2aAgent` calls
  this server with a reused `context_id`, earlier turns are not retained by
  `NullSessionService`. See the root [README](../../README.md) for details.
