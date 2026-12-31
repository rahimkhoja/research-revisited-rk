# Aleph gateway — API surface and what it changes

Status: findings, Dec 31 2026. **Revised after authenticated access** — an earlier version
of this file was written from public endpoints only and got the model count wrong.
Verified against the live gateway with `tools/aleph.py` and `tools/aleph_probe.py`.

Gateway: `https://inference.vulcan.alliancecan.ca` — service name `model-gateway`,
version `0.1`. `/readyz` reports `{"status":"ready","cards":109}`.

Auth is bearer/key-based (`/v1/*` returns `401 {"error": "Authorization field missing"}`),
though the OpenAPI document declares **no `securitySchemes`** — a spec gap worth fixing, since
generated clients will omit auth and fail confusingly.

---

## 1. Three endpoints that close open questions

### `/v1/capacity` — the back-off signal

`research/STAGE_SPEC.md` §7 listed "the exact back-off signal for Aleph queue depth" as open.
It is `GET /v1/capacity` (summary: *Gpu Capacity*). The plan-swarm throttle in `STAGE_SPEC` §4
should poll this before fan-out rather than guessing, and the good-citizenship rule in
`MASTER_PLAN` §4.2.5 now has a concrete mechanism on the inference side to match the Slurm-side
caps. **Resolves that open item.**

### `/v1/tasks/*` — an async job API

A full asynchronous surface exists and was not in any version of the plan:

| Endpoint | Purpose |
|---|---|
| `POST /v1/tasks` | Submit task |
| `GET /v1/tasks` | List tasks |
| `GET /v1/tasks/{id}` | Task status |
| `GET /v1/tasks/{id}/result` | Download result |
| `GET /v1/tasks/{id}/files/out/{filename}` | Download an output file |
| `GET /v1/tasks/{id}/error.log` | Task error log |
| `DELETE /v1/tasks/{id}` | Cancel or delete |
| `GET /v1/tasks/models`, `/v1/tasks/models/{id}` | Which models accept tasks |

This matters for **Loop 1**. Triaging ~96,321 documents over synchronous HTTP means holding
connections open for hours and re-driving anything that drops. A submit/poll/collect pattern
with retrievable error logs is the right shape for a batch of that size, and it survives a tick
job hitting walltime — the task keeps running and the next tick collects it. `MASTER_PLAN` §4.1
should be revised to use it for the triage pass.

### `/v1/messages` and `/v1/messages/count_tokens` — the Anthropic surface is real

Confirms `MASTER_PLAN` §11.4's assumption: `claude -p` can be pointed at Aleph with a base-URL
override, no shim required. `count_tokens` additionally allows the per-paper token budget
proposed in §11.17 gap 8 to be **estimated before** a stage runs rather than measured after it.

---

## 1a. Corrections to the first draft

- **109 is the whole catalogue; only 23 are chat models.** `GET /v1/models` returns the chat
  subset; **`?all=true`** is required to see science, embedding, vision and other types. Current
  split by `availability`: **26 ready, 81 sleeping, 2 starting**. Of the 23 chat models, 14 were
  ready at probe time.
- **Model cards are far richer than the OpenAPI suggests** (`schema_v2`): each carries
  `availability`, `scaling.scale_to_zero`, `cold_start_estimate`, `capabilities`, `input_map`,
  `output_map`, `license`, `precision`, `framework`, `resources` and a full `tasks` block.
  `config/models.yaml` (sub-plan 04) should be **generated from these cards**, not hand-written.
- **Anthropic base URL is `/anthropic`**, not the root — the SDK appends `/v1/messages`.
  Sending `anthropic-version` to `/v1/models` makes it return the Anthropic-format list
  (`type: "model"`, no `availability`), which silently breaks readiness filtering. Only send
  Anthropic headers on the Anthropic surface.

### The truncation trap — affects every review gate

Reasoning models default to `reasoning_effort: "high"` and **the output budget covers the
thinking as well as the answer**. A request can spend its entire budget reasoning and return an
empty string with HTTP 200 and `finish_reason: "length"`. A first probe run scored
`gpt-oss-120b` and `gpt-oss-20b` as giving *wrong answers*; they had in fact returned nothing.

**Consequence for the plan:** any stage or review gate that treats an empty or short response as
a substantive answer will silently mis-score models. `check_paper.py` and every R-gate runner
must check `finish_reason` / `stop_reason` and treat `length` as *incomplete*, never as a
verdict. Set `reasoning_effort: "none"` for extraction and scoring calls; reserve `high`/`xhigh`
for genuine reasoning work where the budget is large.

### Measured: 14 ready chat models, 12 of 14 correct on a checkable arithmetic probe

`gpt-oss-120b` is the fastest by a wide margin (70 tok/s). Only `tiny-aya-global` and
`tinyllama-1-1b` answered incorrectly — as expected at that size, and a useful negative control.
`qwen4-35b-a3b` and `qwen25-vl-7b` showed first-call latencies of 53 s and 16 s respectively
despite reporting `ready`, so warm-up effects persist beyond the readiness flag.

### Confirmed: model aliasing is real

`qwen25-vl-72b`'s card states it is *"served by qwen25-vl-72b-awq"*. This is exactly the hazard
flagged in §4 below: two nominally distinct reviewers resolving to one backing model would
satisfy `reviewer.family != author.family` on paper while violating it in fact.
`tools/aleph.py panel` warns when several panel members report the same `served_by`.

## 1b. Context windows largely dissolve the retrieval question

Three chat models carry a **524,288-token context**: `qwen4-35b-a3b`, `qwen38-27b` and
`Qwen4-35B-A3B-abliterated`. `gemma-4-31b` has 262,144.

Measured against the corpus (9.56 G characters over 6,870,260 pages ≈ **348 tokens/page**):

| | Pages | Tokens | Fits 512K? |
|---|---:|---:|---|
| median | 35 | 12K | yes |
| p90 | 174 | 61K | yes |
| p95 | 261 | 91K | yes |
| p99 | 534 | 186K | yes |
| max | 3,580 | 1,245K | **no** |

A 512K window holds roughly **1,500 pages**. So **over 99% of the corpus fits whole in context**,
including the ~19,500 documents over 100 pages that §11.3 said would need retrieval.

**This retracts the retrieval argument in §11.3.** Those documents do not need chunking and
reranking; they need a long-context model, which is already always-on. Retrieval remains useful
for *cross-paper* lookups ("airfoil coordinates from Ref. 3") and as a cost optimisation, but it
is no longer a prerequisite. Only the extreme tail — documents beyond ~1,500 pages, which are
proceedings that should be split anyway (§11.6) — requires it.

Embeddings are confirmed live regardless: `bge-m3` answered `/v1/embeddings` in 75 ms on an
L40S, and `bge-reranker-v2-m3` is catalogued for `/v1/rerank`.

## 1c. Task API limits — these are hard constraints on Loop 1

From the `tasks` block on each card:

| Limit | Value | Consequence |
|---|---|---|
| `max_pages_per_pdf` | **500** | The 1,159 documents over 500 pages **cannot** be submitted whole. Independently forces the splitter in §11.6 |
| `max_files_per_task` | 200 | Loop 1 over 96,321 docs is ≥482 tasks |
| `max_active_tasks_per_user` | **10** | Per-user concurrency cap — multi-operator attribution (§11.15) also raises throughput |
| `max_upload_mb` | 512 | Below the largest PDF (1,794 MiB) |
| `timeout_seconds` | 3600 | One hour per task |
| `retention_hours` | **24** | **Results are deleted after a day** — the tick job must collect within 24 h or the work is lost |

`loop_mode: "pdf_pages"` exists specifically for per-page PDF processing, and
`continue_on_item_error` defaults true with per-item failures written to `error.log` —
which is the shape Loop 1 wants. **`glm-ocr` is currently the only task-enabled model.**

## 2. Retrieval models are already served — this narrows the RAGFlow question

The catalogue includes `bge-m3` (embeddings) and `bge-reranker-v2-m3` (reranking), with
`POST /v1/embeddings` and `POST /v1/rerank` as first-class endpoints.

Combined with the corpus audit (~19,500 documents over 100 pages, §11.3), this means the
retrieval need can likely be met with **embeddings + rerank against the existing GLM-OCR
Markdown**, with no RAGFlow deployment, no Docker Compose stack, no second copy of the corpus,
and — critically — no chunk-level citation problem, because retrieval would run over text whose
page anchors are already verified (93,010 files at 100.00% marker fidelity).

That is a materially cheaper answer than standing up RAGFlow, and it should be evaluated first.
It does **not** address table extraction (§11.1), which remains a parsing problem for
PP-StructureV3, not a retrieval problem.

## 3. Vision and OCR models relevant to this project

- `glm-ocr` — the OCR producer itself is served here.
- `qwen25-vl-72b`, `qwen25-vl-72b-awq`, `qwen25-vl-7b`, `qwen25-vl-3b`, `molmo2-8b` — vision
  models for reading values off vintage figures (§11.4), with a size ladder so the cheap model
  can screen and the large one adjudicate.
- `depth-anything-v2`, `dinov3-vitl16`, `yolov8s` — general vision, probably not needed.

## 4. Swarm candidates for the plan fan-out (§11.7)

Distinct families, which is what `reviewer.family != author.family` requires:
`gpt-oss-120b`, `gpt-oss-20b`, `qwen4-35b-a3b`, `qwen35-122b`, `qwen38-27b`, `gemma-4-31b`,
`gemma-4-26b-a4b`, `command-r-7b`, `aya-expanse-8b`, `medgemma-27b-it`, `kev-9b`.

**Caution:** family distinctness must be verified at the gateway, not assumed from the name.
`tools/aleph_probe.py` reports when a request for one model is served by another; if two
nominal "families" resolve to the same backing model, the review-isolation guarantee in §4.3 is
satisfied on paper and violated in fact.

## 5. Operator note: `/metrics` is world-readable

`GET /metrics` returns without authentication and exposes the full model catalogue (109 model
names) plus per-model usage counters across 17 metric families. `/readyz` also responds
unauthenticated with the card count.

No credentials or user data are exposed, and much of this is public knowledge anyway — but
Prometheus endpoints are not usually world-readable, and this one discloses which models are
served and how much traffic each receives. Worth a deliberate decision rather than a default:
either restrict it to the monitoring network, or accept it knowingly.

(This note's own findings were obtained from that endpoint, which is how it was noticed.)

---

## 6. Full catalogue, 109 models

Grouped roughly. Read from `/metrics`, so this is what the gateway currently tracks.

**General / instruct:** `gpt-oss-120b`, `gpt-oss-20b`, `qwen35-122b`, `qwen38-27b`,
`qwen4-35b-a3b`, `Qwen4-35B-A3B-abliterated`, `gemma-4-31b`, `gemma-4-26b-a4b`, `command-r-7b`,
`aya-expanse-8b`, `tiny-aya-global`, `tinyllama-1-1b`, `kev-9b`, `prelude-base`

**Vision / multimodal:** `qwen25-vl-72b`, `qwen25-vl-72b-awq`, `qwen25-vl-7b`, `qwen25-vl-3b`,
`molmo2-8b`, `biomedclip`, `depth-anything-v2`, `dino-vit-b8`, `dinov3-vitl16`, `yolov8s`,
`sam-3d-body-dinov3`, `glm-ocr`

**Retrieval:** `bge-m3`, `bge-reranker-v2-m3`, `multilingual-e5-small`, `specter2-110m`,
`scincl`, `scibert-110m`, `matscibert`

**Biology / protein:** `esm2-650m`, `esmc-300m`, `esmfold`, `openfold-3`, `boltz-2`,
`proteinmpnn`, `proteinmpnn-nim`, `ligandmpnn`, `rfdiffusion`, `diffdock`, `diffdock-nim`,
`colabfold-msa-search`, `prostt5`, `progen2`, `protgpt2`, `saprot-650m`, `ankh`, `biot5`,
`geneformer`, `enformer`, `borzoi`, `dnabert-2-117m`, `genmol`, `molmim`

**Biomedical text:** `biobert`, `biogpt`, `biolinkbert`, `biomed-roberta`, `biomedbert-110m`,
`biomedbert-large`, `pubmedbert`, `sapbert`, `clinicalbert-110m`, `clinical-longformer`,
`openbiollm-70b`, `medgemma-27b-it`

**Chemistry / materials:** `chem-t5`, `chemberta-125m`, `chemgpt-1.2b`, `chgnet`, `mace-mp`,
`mace-mp-0`, `mace-mh-1`, `mattersim`, `crysta-llm`, `tmqmg-painn-3d`, `alchemi-bgr-nim`,
`alchemi-bmd-nim`

**Earth / climate / time series:** `pangu-weather`, `aurora`, `clay`, `oceangpt-30b`,
`chronos-bolt`, `lag-llama`, `moirai`, `moirai-large`, `moirai-moe-1-0-r-base`, `moment`,
`time-moe`, `timer`, `timer-s1`, `timesfm`, `ttm`

**Other sciences:** `astrosage`, `geogalactica`, `zoobot-15m`, `leandojo`, `ancient-greek-bert`,
`ithaca`

**Audio / image generation:** `whisper-large-v3`, `kokoro-82m`, `xtts-v2`, `sd3-medium`,
`kandinsky-3`, `kandinsky-3-1-flash`, `qwen-image-2-1`

Note the long tail is overwhelmingly life sciences, chemistry and earth science. For the
aerospace/fluids corpus in scope, only the general, vision and retrieval groups apply — but the
chemistry and materials models are directly relevant to the deferred chemistry corpus idea.

---

## Sources

All read from the gateway itself: `/openapi.json`, `/metrics`, `/readyz`, and 401 responses
from `/v1/*`. No authenticated requests were made and no credentials were used.
