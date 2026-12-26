# chat-bridge

An OpenAI-compatible chat API in front of the homelab's agents, so Open WebUI can talk to them as models without the agents changing.

- [Using chat-bridge](#using-chat-bridge): run it, call it, configure it, what to expect.
- [Working on chat-bridge](#working-on-chat-bridge): how it is built, where things live, how to extend, test and release it.

## Using chat-bridge

### What it does

```text
 Open WebUI ──POST /v1/chat/completions──► chat-bridge ──POST /api/agents/<name>/v1/api2a──► agent-<name>
            model = <agent>                 last user message,      SSE: status · progress · token · final
            Authorization: Bearer <you>     same Bearer, chat id    (unchanged agent runtime)
            X-OpenWebUI-Chat-Id: <chat>
            ◄── chunks: reasoning_content (status, plan step, tool, peer agent) then content (the answer),
                the last one with agent_answered_by: the models that answered
```

- **Models are agents.** `GET /v1/models` lists every configured agent whose card answers, with the card's description.
- **You pick the model and the thinking.** `agent_model` and `agent_thinking` in the request (Open WebUI's Model and Thinking menus) go to the agent with the turn; left out, the agent uses its defaults.
- **You can let a plan run.** `agent_auto_approve: true` (Open WebUI's Auto-approve toggle) runs a plan as soon as it is written instead of waiting for your yes.
- **You see who answered.** The last chunk of a streamed answer, and a whole answer, carry `agent_answered_by`: the models that answered, from the agent's `final` event. Open WebUI's Answered by filter shows them as the message's status.
- **You stay you.** The bridge checks no token itself: it forwards `Authorization` as it came, and each agent checks the audience `homelab-api` and its role `agent:<name>`.
- **The agent keeps the conversation.** Open WebUI's chat id becomes the agent's conversation id, and only the latest user message is sent; a plan waiting for approval is answered in the chat.

### Run it

Requirements: Python 3.14, [uv](https://docs.astral.sh/uv/) and a reachable agent.

1. Install:

   ```bash
   make install
   ```

   ```bash
   uv sync --group dev
   ```

2. Configure: copy `.env.example` to `.env`. To use an agent of the homelab, forward it first:

   ```bash
   kubectl --context homelab -n apps port-forward svc/agent-supervisor 8000:80
   ```

3. Start the API on `127.0.0.1:8006`:

   ```bash
   make run
   ```

   ```bash
   uv run granian --interface asgi --factory --host 127.0.0.1 --port 8006 bootstrap.application.chat_application:create_chat_application
   ```

### Call it

| Route | Does |
|---|---|
| `GET /v1/models` | the agents as OpenAI models: `id` is the agent's name |
| `POST /v1/chat/completions` | one turn: `model` (the agent), `messages`, `stream`, and optionally `agent_model` (a model the LLM gateway serves), `agent_thinking` (`none`, `low`, `medium` or `high`) and `agent_auto_approve` (`true` or `false`, default `false`); needs `Authorization: Bearer <token>`; reads `X-OpenWebUI-Chat-Id` as the conversation, or starts a new one |
| `GET /actuator/health`, `GET /actuator/info` | health, name and version |

```bash
curl -N http://127.0.0.1:8006/v1/chat/completions \
  -H "Authorization: Bearer <token>" -H "X-OpenWebUI-Chat-Id: <chat-id>" -H "Content-Type: application/json" \
  -d '{"model": "supervisor", "agent_model": "groq/gpt-oss-20b", "agent_thinking": "low", "stream": true, "messages": [{"role": "user", "content": "How are the pods?"}]}'
```

### Configure

| Setting | Means |
|---|---|
| `APP_ENV` | the folder of `config/` to read: `debug` locally, `deploy` in the homelab, where the image copies `config/debug` to `config/deploy` |
| `AGENT_URL` | where an agent lives, with `{name}` for its name: `http://agent-{name}.apps.svc/api/agents/{name}` in the homelab |
| `AGENTS` | the agents to offer, comma-separated |
| `CARD_TTL_SECONDS` | how long an agent's card is kept before it is read again (default 300) |
| `CONNECT_TIMEOUT`, `READ_TIMEOUT` | seconds to reach an agent, and to wait between two of its events (defaults 5 and 120) |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | where traces go; empty sends none |

### What to expect

- **Thinking, then the answer.** Status lines, the current plan step, each tool call and each peer agent arrive as `reasoning_content`, which Open WebUI folds into "Thinking". The answer streams as `content`.
- **Errors in OpenAI's shape**, `{"error": {"message", "type", "code"}}`: no token `401`, an agent that refuses you keeps its `401` or `403`, an unknown model `404`, no user message `400`, an unknown thinking level `422`, an agent that is down or full `502`. An error during the answer ends it with "**The agent stopped**" and its reason.
- **A missing agent** is left out of `/v1/models` and logged as a warning.

## Working on chat-bridge

### How it is built

```text
 src/bootstrap/  configuration · di · container · FastAPI (chat router, OpenAI schemas, completion presenter, errors)
        │ wires
        ▼
 src/chat/       domain       Agent · ChatTurn · BearerToken · AgentEvent · Progress · Reply · ReplyPart
                 application  ListAgents · StreamReply · ports AgentDirectory, AgentGateway
                 adapter      AgentCardDirectory (cards, cached) · Api2aGateway (SSE) · AgentUrls
```

`Reply` turns the agent's events into reply parts: notes become thinking once each, tokens are said, the final answer adds only what the tokens did not say and the models that answered, and an error or `complete` ends it. The completion presenter puts those models on the last chunk, so they reach the client once. The import-linter contracts in `.importlinter` keep the domain free of frameworks, run by `make imports`, `make check`, pre-commit and CI.

### Layout

```text
src/bootstrap/             configuration/ di/ container/ constant/ application/fastapi/
src/chat/                  domain/ application/ adapter/outbound/http/
config/                    root.yml and debug/
devops/docker/Dockerfile   the image
devops/helm/values.yml     the app's values for the app chart: port, env
tests/                     mirrors src/, plus shared support/
```

### Extend it

**Offer another agent:** add its name to `AGENTS`; nothing else changes as long as it follows `AGENT_URL`.

**Show another kind of progress:** add the kind to `ProgressKind` and its line to `Progress.line` in `src/chat/domain/model/progress.py`, decode it in `agent_event_codec.py`, and test both.

### Test

```bash
make check
```

```bash
uv run ruff format --check . && uv run ruff check . && uv run lint-imports .importlinter && uv run ty check && uv run pytest -n auto --disable-warnings
```

### Release

1. Bump `version` in `pyproject.toml`, then `make lock`.
2. Merge develop into main, then tag main:

   ```bash
   git fetch origin && git tag vX.Y.Z origin/main && git push origin vX.Y.Z
   ```

3. CI builds, scans and signs the image and the chart on GHCR, then starts homelab-infra's promote workflow, which deploys the version.

A `vX.Y.Z-snapshot.N` tag on develop publishes a snapshot without deploying it.
