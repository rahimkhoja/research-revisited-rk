# tools/

Operational scripts. Stdlib-only Python 3 — they run under the CVMFS stack with no venv.

## Getting a key

Aleph issues your key automatically on your **first SSH login to Vulcan** (requesting Vulcan
access in CCDB is not enough on its own). It lands in a hidden file in your Vulcan home
directory, and can take a few minutes to appear:

```bash
ls -la ~/.aleph_tyk.env
set -a; . ~/.aleph_tyk.env; set +a     # exports TYK_KEY
```

One key covers every model and both the OpenAI- and Anthropic-compatible surfaces. Treat it as
a password: **never commit it, never paste it into a chat, issue tracker, screenshot or support
request.** `.gitignore` excludes `*.env`, but that is a convenience, not a control — the CI gate
should reject any committed credential.

If the file never appears: email `support@tech.alliancecan.ca`, mention Aleph on Vulcan, give
your Alliance username and roughly when you first logged in. Do not send the key.

## Base URLs

| Surface | Base URL |
|---|---|
| OpenAI-compatible | `https://inference.vulcan.alliancecan.ca/v1` |
| Anthropic-compatible | `https://inference.vulcan.alliancecan.ca/anthropic` (SDK appends `/v1/messages`) |

The key is accepted as `Authorization: Bearer`, `x-api-key`, `api-key`, `x-goog-api-key`
or `?api_key=`.

---

## `aleph.py` — talk to models

```bash
python3 tools/aleph.py models                     # ready chat models
python3 tools/aleph.py models --all               # every type, incl. science/embedding
python3 tools/aleph.py models --include-sleeping  # also scaled-to-zero

python3 tools/aleph.py ask qwen38-27b "What is 17 times 19?"
python3 tools/aleph.py ask gpt-oss-120b "Review this card" --file card.md

python3 tools/aleph.py panel "Is this reasoning sound?" --file card.md
python3 tools/aleph.py panel "Review this" --file report.md \
    --models qwen35-122b gpt-oss-120b gemma-4-31b --json panel.json
```

`panel` asks every model **in parallel and in isolation** — no model sees another's answer.
That is deliberate: `MASTER_PLAN.md` §4.3 and `research/DESIGN_HISTORY.md` §6.3 (citing
AgentReview) require reviewer independence, because discussion rounds cause herding and
leniency. Use `panel` for review gates; never feed one model another's verdict.

It warns when two panel members report the same `served_by`, which means they are not
independent reviewers however different their names look.

## `aleph_probe.py` — measure the catalogue

```bash
python3 tools/aleph_probe.py                      # all ready chat models
python3 tools/aleph_probe.py --anthropic          # also test the /v1/messages surface
python3 tools/aleph_probe.py --models qwen38-27b gpt-oss-120b
```

Writes `aleph_probe_report.json` (no credentials in it) with per-model latency, tokens/sec,
token usage and whether each got a **checkable arithmetic question** right — the same
generator/verifier split the project uses, so no judge model is needed. Output seeds
`config/models.yaml`.

---

## Three gotchas that will bite

1. **Reasoning models eat their own output budget.** Most default to `reasoning_effort: "high"`,
   and the budget covers the thinking *and* the answer. A small `max_tokens` returns an empty
   string with HTTP **200** and `finish_reason: "length"`. Always check the finish reason;
   treat `length` as *incomplete*, never as a verdict. Pass `--effort none` for extraction and
   scoring calls.
2. **Sleeping models answer 503.** 83 of 109 models scale to zero. The first call returns
   `503 model_scaled_to_zero` with retry guidance; `503 insufficient_capacity` means no free GPU
   and no pod will start. Send one request at a time while a model is starting and follow the
   response's guidance — do not retry in a tight loop. Both tools default to ready models only,
   because waking one takes a GPU slot other Vulcan users may need.
3. **`anthropic-version` changes the model list.** Sending that header to `/v1/models` returns
   the Anthropic-format list (`type: "model"`, no `availability`), which silently breaks
   readiness filtering. Only send Anthropic headers on the Anthropic surface.

Also: `GET /v1/models` returns only the 23 chat models. **`?all=true`** is required for the full
109, and only that form includes `availability`, `scaling` and the `input_map`/`tasks` blocks.

See `research/ALEPH_API_SURFACE.md` for the full surface, task-API limits and context-window
analysis.

## Claude Code against Aleph

```json
{
  "env": {
    "ANTHROPIC_AUTH_TOKEN": "<your TYK_KEY>",
    "ANTHROPIC_BASE_URL": "https://inference.vulcan.alliancecan.ca/anthropic",
    "API_TIMEOUT_MS": "300000",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "qwen35-122b",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "qwen38-27b",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "gpt-oss-120b"
  }
}
```

In `~/.claude/settings.json`, merged with whatever is already there. `opus`/`sonnet`/`haiku` are
client-side aliases onto Aleph models — they do not select Anthropic's models. This is the
mechanism `MASTER_PLAN.md` §11.7 relies on for the per-stage `claude -p` runs.
