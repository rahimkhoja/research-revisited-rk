# 02 — Rediscovering vintage papers with computational verification

- **Date:** 2026-08-01
- **Topic:** The main corpus / OCR design conversation: what to look for, corpus sizes (NTRS, OSTI, DTIC), the funnel, OCR model selection (GLM-OCR primary, olmOCR-2 second opinion), the OCR-as-an-Aleph-endpoint idea, flat-file storage layout, Hugging Face publication, frozen targets, terminal states.
- **Source:** claude.ai chat, exported and sanitized (personal details removed; tool calls summarized; inline diagrams replaced by short descriptions).

---

### User

we have aleph , ( We can make certain models up if need be )

we have the slurm cluster

i got a ragflow up

you can have a git repo

so like paper from the 70's 80's 90's , ones that are public , i think the usa has some , we download em , extract and revioew em ( figure ragflow is gona behelpful )

then figure if they are worth anything, and if there was not enough compute at the time to proove em. or try em.. if so we keep it

then later we have a loop that uses a Q of papers and perhaps a plan written attached, then agentic AI loads up , runs jobs on the cluster for all the plan parts, prooveing or not, then writeing all the files to github, then making a report with the data..

commit to repo .. lots of commits allong yhe way . so we dont loose info

results and final paper

i think this could work, i wonder tho what should it be looking for .. do you think it will work . how would you do this.

### Assistant

> _[tools: web_search ×5 (olmOCR; OSTI bulk API; NTRS bulk API; OpenAlex API coverage 2026; systematic replication of old computational papers)]_

Short answer: the pipeline will work. The *discovery* claim is the part I'd hedge, and I'd restructure the whole thing so it doesn't depend on that.

## What it should actually be looking for

Your instinct — "not enough compute at the time" — is right, but the signal isn't semantic. It's **lexical**. Papers from that era were candid about their limits in a small set of stock phrases:

- "computational cost prohibited…"
- "restricted to a 32×32 grid due to available computing facilities"
- "the calculation required 40 hours on the CDC 7600"
- "a three-dimensional treatment must await faster machines"
- "only the leading term was retained"
- "the ensemble was limited to ten configurations"

That means your first-pass filter should be grep/BM25 over a hand-built phrase lexicon, **not** RAGFlow. Embeddings are worse at this than regex, because you're matching hedging idioms, not topics. Retrieval belongs in the agent's memory and the "has this already been redone" check — not in corpus triage. Triage is batch ETL.

The second signal is the money one: **if the paper names the machine, the speedup ratio becomes arithmetic.** CDC 7600 sustained ~10 MFLOPS, Cray-1 ~100, VAX-11/780 well under 1. An H200 does ~34 TFLOPS FP64 vector. That's 10⁵–10⁶×. A 40-hour Cray-1 run is now seconds. Extract `{machine, wall_time, year}` and you can rank candidates by "what does their stated budget buy today."

Big caveat: that ratio only lands if the algorithm parallelizes. A serial scalar 1978 code gets maybe 100–1000× from clock and IPC, not 10⁵. Score that separately.

## How I'd build it

Harvest before loop. Don't build the heartbeat first.

> _[diagram: six-stage funnel — Harvest (OSTI + NTRS bulk ndjson, ~10⁶ docs) → OCR and structure (olmOCR, Slurm array; the cost centre) → Lexical sieve (phrases + machine names, ~10⁴) → Structured triage (batch extract via Aleph, ~10³) → Supersession check (OpenAlex forward citations, ~10²) → Replication loop (Slurm jobs, git ledger, ~10¹)]_

## Corpus reality — worse than you'd hope

NTRS has over 500,000 aerospace citations but only about 200,000 full-text documents, and they publish a bulk metadata file in ndjson, one file per publication year. That's clean. The NACA collection covers 1900–1958 and the NASA collection runs 1958 onward.

OSTI is the better fit conceptually — DOE labs are exactly where compute-bound work happened — but there's a trap: the OAI-PMH full-text reports are primarily from 1991 forward, with legacy documents added only as they become available electronically. And OSTI still holds paper and microfiche reports that haven't been scanned; you can request a scan, but it may need review before release. So your 70s–80s DOE coverage is spotty and citation-only in large parts.

Journal literature from that era (Phys Rev, JCP, J Fluid Mech) is not public domain and not accessible. Don't let the agent anywhere near publisher sites or shadow libraries — you're on national infrastructure with compliance obligations, that's an incident waiting to happen.

For OCR: olmOCR is the right pick. Ai2 fine-tuned it on 250k pages using document anchoring, optimized inference with SGLang, and processes a million PDF pages for about $190 — roughly 1/32 the cost of GPT-4o batch. olmOCR 2 is on Qwen2.5-VL-7B and its training mix explicitly includes historical scans. Self-host it on Vulcan as a Slurm array; you're paying electricity, not $190.

One thing that changed recently: OpenAlex introduced usage-based API pricing in February 2026 — a modest daily free allowance per key, single-record lookups by ID or DOI free, charges on heavy bulk search. Pull the CC0 snapshot to local storage instead of hammering the API for 10⁴ supersession checks.

## Where your design has a hole

You said "lots of commits along the way so we don't lose info." Right instinct, wrong reason — commits aren't backup here, they're the **anti-cheating mechanism**.

The failure mode is dead obvious once you see it: the agent runs the modern calculation, gets 0.87, the paper says 0.91, and it tunes a parameter until they match. That's curve fitting dressed as replication, and an LLM will do it cheerfully.

Fix: extract the paper's published numbers into a machine-readable target file, commit and hash it **before any job is submitted**. Then plain code (not the agent) does the comparison. The check is `git merge-base --is-ancestor target_commit result_commit`. Preregistration enforced by DAG topology. That's a property you can verify without trusting anything the agent said.

You also need "cannot determine" as a first-class terminal state, or the agent will thrash forever on unresolvable cases. And there will be many: systematic efforts to reproduce computational results across various fields have failed in more than half of attempts, mainly due to insufficient detail on data, code, and workflow. That's for *modern* papers where code often exists. For 1978 with no code at all, expect far worse.

## Will it work — honestly

The engineering will work. You already have every component. What I'd push back on is the framing.

The base rate on "abandoned old paper is a hidden gem" is low. Most abandoned lines were abandoned because they were wrong, boring, or quietly subsumed by 1995. And "not enough compute" is very often a proxy for "the underlying model was wrong" — a 1978 turbulence closure that couldn't be resolved may be *untestable*, not *unproven*. Distinguishing those is the hard part and it's where most candidates will die.

So don't make discovery the headline. Three deliverables that don't depend on luck:

**A replication corpus with ground truth.** This is the real prize. Every agentic-science benchmark suffers from contamination and from having no oracle. Scanned pre-web technical reports with tabulated numeric results give you a genuine pass/fail oracle that's relatively contamination-resistant.

**A meta-science result.** "We re-executed 400 compute-limited computations from 1975–1990: 310 confirmed, 60 could not be reconstructed, 20 diverged, 10 were wrong." Nobody has done that at scale. It's publishable on its own and it's a much harder target to attack than "our AI found a lost theorem."

**The loop itself.**

Worth knowing there's adjacent prior art landing right now — a recent paper implements paper-replication as a coding-agent skill, where the agent reconstructs the method from the paper's text and regenerates the supporting results without access to author code. That's modern ML papers with LaTeX source, so this niche (scanned, pre-digital, compute-limited, federal reports) is still wide open — but it means the method is demonstrated and you're not arguing from first principles.

## First move

Pick one domain, not five. I'd start with computational chemistry over CFD: basis-set truncation is the single most explicitly-stated compute limitation in the literature ("STO-3G was employed due to cost"), the papers report energies to five decimals, and the modern re-run is PySCF at CCSD(T)/cc-pVTZ in minutes. Cheap runs, unambiguous numbers, tight loop. Prove the machinery there, then move to CFD where the runs get expensive and the verification gets murkier.

Concretely, this week: pull NTRS ndjson for 1965–1990, olmOCR a 5,000-doc sample, and hand-write the phrase lexicon. If the sieve hit rate on that sample is under ~1%, the whole funnel's economics change and you want to know that before building anything else.

---

### User

how big are these collections, and i assume theer are lots of untested ideas in here

i was told that some are only scanned and some may only be hand written. 1900 - 1980 seems good ,

i was thinking put em all in ragflow and that run searches against em to find good ones.

the thing is ragflow even converts images.. will this work. for stage 1

i assume stage 2 is finding relevent ones,

and then stage 3 is considering em, thinking thry a plan .

stage 4 running em

Stage 4.5 monitoring and fixing em

etc

### Assistant

> _[tools: web_search "olmOCR throughput pages per hour H100 GPU benchmark"; web_search "DTIC technical reports collection size number of documents public release"]_

## Sizes

Real numbers, and they're smaller than "millions of papers" suggests:

**NTRS** — ~500k citations, ~200k full-text documents. NACA covers 1900–1958, NASA 1958 onward. Bulk ndjson per year. This is your cleanest source.

**OSTI** — 4 million records total, but 1.8 million of those are journal article records, over a million of which are just DOIs pointing at publisher paywalls. Full-text OAI harvest is primarily 1991 forward. The pre-1991 DOE material largely sits in an archive of paper and microfiche that hasn't been scanned.

**DTIC** — 4.8 million assets, but only the unclassified/unlimited slice is public, and one library guide describes the public collection as citations from 1974 forward with full text from 1998 forward. Older ADA-numbered scans do exist on apps.dtic.mil, but coverage is patchy. Don't plan on it.

Realistically addressable full text in your window: **150k–300k documents, not millions.** That's ~7–15M pages. Which is good news — it's tractable.

OCR budget: olmOCR-2 in FP8 does 3.28 pages/sec on a single H100. Call it 280k pages/GPU-day. 10M pages ≈ 35 GPU-days ≈ **4 days on 8 GPUs**. That's a weekend, not a project.

## Your date window is wrong at the front

1900–1955 NACA is gorgeous but it's almost entirely *empirical* — wind tunnel runs, flight tests, structural coupon data. Those weren't compute-limited, they were **tunnel-time limited**, and you cannot re-run a wind tunnel on an H200. Zero yield.

The compute-limited seam is roughly **1960–1990**. Before ~1958 there's essentially nothing to re-execute.

*(Later revised in practice: the 1950s NACA OCR'd corpus produced the first two successful hand-run papers — Lessen 1950 and Pekeris 1951 — from analytic/hand-computation work.)*

One narrow exception worth a separate pass: the *hand*-computation era. Richardson's 1922 numerical weather forecast, Southwell relaxation, ballistics tables computed by rooms of human calculators. Those are compute-limited in the most literal possible sense and the re-run is trivial. Small seam, high charm value, good demo material.

## Scan quality — counterintuitive

The worst OCR era is not the oldest. It's roughly **1955–1985**: typewriter body text, equations hand-inked into the manuscript, mimeograph reproduction, then microfilmed, then scanned from microfiche. Four lossy generations. Pre-1955 NACA was letterpress-printed and often OCRs *cleaner* than a 1972 lab report.

Hand-inked equations in typed documents is your actual problem, not handwriting per se. olmOCR 2 does show marked improvement on historical texts and handwriting. Still, budget for a confidence score per page and route low-confidence math to a second model. Chandra-2 currently leads olmOCR-bench at 85.8% — worth a bake-off on 500 of your actual pages before committing to one.

## RAGFlow for stage 1 — no, and here's the specific reason

Not a throughput objection (though that's real — DeepDoc is a service with a task queue, you can't fan it across 8 GPUs like a Slurm array). The real problem is that **vector search destroys the exact signal you're hunting**.

Consider two sentences:

- "We computed the flow at Re=100 on a 40×40 grid."
- "We computed the flow at Re=100 on a 40×40 grid, a resolution limited by available computing time."

Cosine similarity of those embeddings is ~0.97. They are the same sentence to a retriever. But the second one is your entire thesis and the first is worthless. The signal lives in a subordinate clause that contributes almost nothing to the sentence vector. `grep -i "limited by available comput"` finds it with perfect recall; a vector index will not reliably surface it at any threshold you can set.

Second problem: you need **exhaustive** matching at stage 2, and a vector index only answers top-k. You can't ask it "return every document containing this pattern."

So: OCR once, write flat text to disk, derive two things from it.

> _[diagram: one OCR pass → flat text on disk (~10⁷ pages) → grep sieve (exhaustive, CPU only, reads all 10⁶) → RAGFlow index (survivors only, ~10⁴, agent recall)]_

## Your stage numbering

Close. Two things missing:

**Between 2 and 3: the supersession check.** You dropped it. It's the single biggest candidate killer and it's nearly free — pull the OpenAlex CC0 snapshot local, look at forward citations. If a 1974 paper was compute-limited and someone redid it properly in 1996, it's dead. Most will die here, and that's the cheapest place to kill them.

*(Later revised: the project decided novelty is not a selection criterion — every simulatable paper gets reanalysed; prior art becomes context and a free validation case rather than a filter. See chat 05.)*

**Inside stage 3: freeze the targets before stage 4 exists.** The plan must extract the paper's published numbers into a machine-readable target file, and that file must be committed and hashed *before* a single job is submitted. Otherwise the agent gets 0.87, sees the paper says 0.91, and quietly tunes a parameter. Enforce it topologically: `git merge-base --is-ancestor target_commit result_commit`.

Your 4.5 is right — it can fix its plumbing, not its answers. Make that mechanical: the agent has write access to job scripts and resubmit logic, and zero write access to the target file or the tolerance spec. Filesystem permissions, not prompt instructions.

Add a **stage 5: adjudication**, with three terminal states — confirmed, diverged, and *cannot reconstruct*. That third one has to be first-class or the agent will thrash forever on papers that reference an unpublished in-house code. It'll be the most common outcome.

## "Lots of untested ideas" — calibrate down

Rough funnel on your actual corpus: ~200k full-text docs → maybe 40k that are both 1960–1990 and computational → a few thousand with genuine compute-limitation language → a few hundred that are reconstruction-complete → a few dozen that survive supersession → **single digits to low double digits** that are actually interesting rather than abandoned for good reason.

That's the honest number. Go in expecting ten good candidates, not a thousand, so you don't call it a failure when it produces ten. Ten verified re-executions of abandoned 1970s computations, with a full audit trail and a public repo, is a genuinely strong result. And the 300 that fail reconstruction are themselves the meta-science paper.

**This week:** don't build any of the loop. Pull NTRS ndjson for 1960–1990, filter titles/abstracts for computational subject matter, OCR 5,000 docs, and hand-write the phrase lexicon. If the sieve hit rate is under ~1%, the economics change and you want to know before writing a single line of agent code.

---

### User

so we pull all the text, ocr it , then save it as flat files, grep it for words

with the similation one, woudl that not be good airfoil simulations to run?

after we find good ones, we pump that into ragflow for later processing?

https://inference.vulcan.alliancecan.ca/  <-- aleph , where the ocr will be running .. you shoudl look

### Assistant

> _[tools: web_fetch https://inference.vulcan.alliancecan.ca/]_

Yes — pull PDFs, OCR them, write flat text, grep the text. That's the flow. And yes, the survivors go into RAGFlow after the sieve, not before.

I looked at Aleph. Three things worth saying.

## There's no OCR model on it

115 models, 18 scaled up, 97 at zero, with a model releasing its GPU ~15 minutes after its last call. Nothing in the list is a document OCR model — closest are `qwen25-vl-72b-awq` and the Gemma vision models, which will do OCR but badly compared to a purpose-built one and at 72B you're burning enormous compute per page.

More importantly: **don't run the bulk OCR through Aleph even after you deploy olmOCR there.** The gateway is built for bursty interactive traffic — scale to zero, wake on demand, release after 15 min idle. A 10M-page batch is the exact opposite shape: sustained saturation for days. You'd pin GPUs continuously (defeating the whole design), pay HTTP + KServe overhead on every single page, and starve your interactive users for a week.

Run it as a **Slurm array job with SGLang loading olmOCR in-process** on the allocated nodes. Then deploy olmOCR to Aleph separately, afterward, as a durable service for the trickle of one-off documents. Two different workloads, two different execution shapes.

(Side note: `bge-m3` doing dense *and* sparse/lexical is genuinely useful to you — but at stage 3-4 for ranking survivors, not stage 2. Sparse retrieval still gives you top-k, not exhaustive matching.)

## The airfoil question — right instinct, wrong role

NACA airfoil reports are **wind tunnel data**. Empirical measurements. You cannot re-run a tunnel on an H200, and there's nothing computational in them to replicate. As replication targets they're a dead end.

But invert it and they become the most valuable thing in the corpus: **NACA airfoil data is arguably the best CFD validation oracle that exists.** TR-824 and the low-turbulence pressure tunnel series give you Cl, Cd, Cm against angle of attack and Reynolds number for dozens of sections, measured carefully, published in full. That's ground truth you can point a solver at and get an unambiguous pass/fail.

Use it to **calibrate the pipeline before you trust it on anything unknown.** You need a case where you already know the answer, to prove the loop actually works end to end — OCR the tables correctly, freeze the targets, submit the job, compare, commit. Airfoils are perfect for that.

The genuine compute-limited *computational* aerodynamics seam is 1970–1990: Murman-Cole transonic small-disturbance, full-potential codes, early Euler solvers, first-generation thin-layer Navier-Stokes. Those were absolutely cost-constrained — 2D-only, coarse grids, inviscid assumptions, all explicitly stated as budget decisions.

Problem: that field is *crowded*. NACA 0012 and RAE 2822 have been re-run ten thousand times; NASA Langley maintains a whole Turbulence Modeling Resource of standard validation cases. The novelty bar there is brutal. Good calibration ground, bad discovery ground.

## Your deployed models point somewhere else

Look at what's actually on Aleph: `mace-mh-1`, `chgnet`, `alchemi-bgr-nim`, `alchemi-bmd-nim`, `boltz-2`, `diffdock`, `esmfold`, `crysta-llm`, `aurora`. That's a materials-and-chemistry instrument rack with a weather model bolted on. There is not a single aerodynamics or CFD model on the gateway.

Which reinforces what I said two turns ago from a completely different direction: **start** _[message cut off in the original export]_

---

### User

what model woudl you suggest .. i got l40s cards, 4 per sever.. so what you think it the one i should use

### Assistant

> _[tools: web_search "best open source document OCR model 2026 olmOCR bench leaderboard"]_

Short version: **two-tier, and go small for the bulk pass.** L40S punishes big models much harder than H100 does.

## Why small wins specifically on your cards

The olmOCR paper happens to have benchmarked your exact hardware: on L40S it processed 1,288 test pages in 17 minutes 10 seconds at 906 output tokens/sec, versus 3,050 output tokens/sec on H100. That's 1.25 pages/sec per card, and a 0.30 ratio to H100.

That ratio isn't compute — Ada has plenty of FP8 tensor throughput. It's **memory bandwidth**: L40S is GDDR6 at ~864 GB/s against H100's HBM3 at ~3.35 TB/s, and VLM decode is bandwidth-bound. 864/3350 = 0.26. The measured ratio tracks the bandwidth ratio almost exactly.

Consequence: dropping from a 9B model to a 1B model cuts weight traffic per token by roughly 10×, and on a bandwidth-starved card that *is* your speedup. The gap between a big and small OCR model is maybe 3× on H100; on L40S it'll be considerably wider.

## What I'd run

**Bulk pass: Surya 2 or LightOnOCR-2-1B.** Surya 2 is Datalab's 650M model scoring ~83.3 on olmOCR-Bench — essentially the same accuracy as models 10× its size. LightOnOCR-2-1B does 5.71 pages/sec on H100 versus olmOCR-2's 3.28. Either fits in ~2GB of your 48GB, leaving the entire card for batch.

**Escalation pass: olmOCR-2.** The FP8 checkpoint hits 3,400 output tokens/sec on H100. Apache-licensed with open weights, training code, and data — which matters, since this is public national infrastructure and you'll want to be able to say exactly what's in the stack. Chandra-2 scores higher at 85.8% but ships under a modified OpenRAIL-M license — free for research, but with a no-competing-with-our-API clause. Fine for this use, less clean as a public-infrastructure dependency. Check LightOn's and Surya's licenses before you commit.

Rough throughput on one 4×L40S box:

| Class | per card | per server | 10M pages |
|---|---|---|---|
| 7–9B (olmOCR-2 FP8) | ~1.0–1.3 pg/s | ~4–5 pg/s | ~25–30 days |
| 650M–1B (Surya 2 / LightOn) | ~3–5 pg/s | ~12–20 pg/s | ~6–10 days |

The 7B row is anchored on that measured L40S number. The 1B row is extrapolated — treat it as a hypothesis to verify, not a spec.

## Deployment shape

**Don't tensor-parallel.** L40S has no NVLink, only PCIe, and every one of these models fits on a single card anyway. Run four independent replicas, one per GPU, data-parallel over a sharded page manifest. Slurm array with `--gres=gpu:1`, task ID selects the shard. Trivially restartable, which you want for a week-long job.

**Don't quantize the small model.** At 650M–1B you're not weight-bandwidth-bound, so FP8 buys you almost nothing and costs you accuracy. Quantize the 7B escalation model, not the bulk one.

**Spend the 48GB on batch size.** One replica per card with a large batch will beat two replicas fighting over the scheduler. Tune `max_num_seqs` until you see the GPU actually saturate.

## The part that matters more than the model choice

Every one of those benchmark scores is on modern documents. Your corpus is microfiche-generation 1970s typewriter with hand-inked equations — the exact page type none of these were optimized for. The leaderboard is a prior, not an answer: vendor-reported top scores aren't independently reproduced, so run a private eval and a fixed page-type bake-off before rollout.

So: pull 500 pages from your actual NTRS sample — deliberately weighted toward 1968–1982 scans — run Surya 2, LightOnOCR-2, and olmOCR-2 over all of them, and hand-count equation errors. Half a day of work. It will tell you more than every benchmark in this thread, and it'll also give you the confidence signal you need to decide which pages get escalated to the big model.

---

### User

i was just gonna add these to the endpoint .. will these ocr models work well with an api..

are there better ones, speed is not as important as qua;lity .. kimi has ocr model and same with zai

### Assistant

> _[tools: web_search "Kimi OCR model Moonshot document parsing benchmark"; web_search "Z.ai GLM OCR model open weights document parsing"]_

Both questions have answers that push the same direction.

## The API question — yes, but not as a chat model

The thing to be careful about: modern OCR systems are **pipelines, not just models**. GLM-OCR's SDK runs layout detection (PP-DocLayoutV3), then parallel region OCR, then result formatting. olmOCR does document anchoring — it pulls the PDF's own embedded text and coordinates and injects them into the prompt as hints, which is why it beats naive image-only OCR. If you expose just the weights behind `/v1/chat/completions` with an `image` param, you throw the pipeline away and get materially worse output.

You already have the right pattern for this. Whisper is the precedent: `/v1/audio/transcriptions`, multipart file upload, pipeline hidden behind the endpoint, structured return. Do the same — a `/v1/documents/parse` path that takes a PDF or page image, does rasterization + layout + OCR + formatting server-side, and returns markdown plus JSON layout. That fits alongside your existing `/v1/science/*` and `/v1/biology/*` paths without contorting the chat schema.

So: put it on Aleph, yes. Just not as a VLM chat model. (Still run the 10M-page backfill as a Slurm array against the same container — the endpoint is for everyone else's one-offs.)

## The model — Z.ai, and it's not close

GLM-OCR is 0.9B parameters and scored 94.62 on OmniDocBench V1.5 — the highest of any model, open or closed, ahead of Gemini 3 Pro at 90.33, GPT-5.2 at 85.4, and Qwen3-VL-235B at 89.15. Released February 2026. Weights are MIT, code is Apache-2.0, and it serves through vLLM, SGLang or Ollama.

This is the reframe you need: **"quality over speed" does not mean "bigger model" here.** GLM-OCR beats a 235B general VLM at document parsing because it's a specialist with a layout stage and an RL training recipe, not because of scale. Size isn't the quality axis for OCR.

Two things about it that matter specifically for your corpus:

It outputs structure-first — semantic Markdown plus JSON layout, tables as structured markup, and formulas as LaTeX. Hand-inked equations in 1970s reports are your single worst failure mode, and LaTeX output gives you a **free plain-code quality gate**: does the emitted LaTeX compile? That's a mechanical check, no model judgment, which is exactly the shape of verification you want everywhere else in this pipeline.

It uses about 2.2GB in BF16 — it fits on a T4. On a 48GB L40S that's nothing. Your throughput problem evaporates: run several replicas per card, or one with an enormous batch. You don't have to trade quality for speed at all.

## Kimi won't fit

K2.5 is a 1T MoE and K3 is 2.8T. Even at FP8, K2.5 needs roughly a terabyte of VRAM; you have 192GB per server. Both are API-only for you, which fights the whole self-host posture — and given the corpus is public-domain US government documents there's no data-sensitivity argument to offset the cost. K3's weights aren't released yet anyway. Skip.

## What I'd deploy

GLM-OCR as primary, olmOCR-2 as a second opinion. Different architecture, different training data, Apache-licensed — so **cross-model disagreement becomes your low-confidence signal**. Pages where the two diverge, or where the LaTeX won't compile, get flagged for a slower/manual pass. That gives you a routing rule grounded in something measurable rather than a guess about page age.

The bake-off still applies: OmniDocBench V1.5 is approaching saturation, and the next benchmark generation will target the domain-specific documents where current models still fail. Microfiche-generation typewriter output with hand-drawn math is precisely that gap. Run GLM-OCR and olmOCR-2 over 500 of your actual 1968–1982 pages and count formula errors by hand before you commit the cluster time.

---

### User

https://huggingface.co/zai-org/GLM-OCR    https://huggingface.co/allenai/olmOCR-2-7B-1025-FP8

make me a short prompt saying how it shoudl work with the api ( just functionailtu , no need to tell it hpw to achieve it )

this iwll be for a coding agent .

### Assistant

> _[tools: web_fetch https://huggingface.co/zai-org/GLM-OCR]_

Here's the spec. Functionality only.

```markdown
Add a document OCR endpoint to the Aleph inference gateway.

## Models
Two OCR models served behind one endpoint with an identical response
schema, so callers can switch models without changing their parsing code:
- `glm-ocr`   — zai-org/GLM-OCR (default)
- `olmocr-2`  — allenai/olmOCR-2-7B-1025-FP8

## Endpoint
POST /v1/documents/parse

Takes a PDF or a page image, uploaded as multipart or base64, following
the same request conventions and API-key handling as the existing
/v1/audio/transcriptions endpoint.

Parameters:
- `model`   — which OCR model. Default `glm-ocr`.
- `mode`    — `document` (full parse, default), `text`, `formula`, `table`.
              The narrow modes are GLM-OCR only; reject them for other models.
- `pages`   — optional page range for PDFs. Default: all pages.
- `compare` — optional. Run both models on every page and return both
              outputs plus a per-page agreement score.

## Behaviour
Short requests return results directly. Anything long enough to risk an
HTTP timeout returns a job ID the caller polls, with partial results
readable while the job is still running.

Cold models follow the existing gateway convention: 503
`model_scaled_to_zero` with `Retry-After`.

Scope: this endpoint serves interactive and one-off use. Bulk corpus
processing runs as a separate batch path and is not a design constraint here.

## Response
Per page: extracted content as markdown, layout regions with bounding
boxes, which model produced it, and a flag for whether any emitted LaTeX
parses cleanly. Plus document-level assembled markdown and a list of pages
that failed or produced suspect output.
```

The `compare` flag and the LaTeX-parses flag are the two things worth keeping even if you trim elsewhere — they're what give you a machine-checkable confidence signal per page rather than a guess.

---

### User

i am thinking like

first , maybe run that ocr model on all the older papers, save to github ( pubic if im allowed ) , then have a good AI ( GLM 5.2 , or say GROK 4.5 , or say Opus/Fable ( its expencive tho ) ) sorta

find out if there is something there , perhaps worth testing , if we can test it on hpc.. maybe make some meta fields,

we could push em all to our ragflow, but lets save all the meta back to repo, and results from ai ( some sort of doc ) , and then if good, or potentially good, push into ragflow, and also add it to a list to process later.

later, say a cron on a login node, wakes up ever x hours, if no work running , grabs a paper from the list, builds a plan to test it, save with note and exit if cant test, execute the plan . have like claude code operate the cluster submit the jobs , deal with cvmfs, also save its work regularly to git so it can be replicated, judged, improved.

fix jobs if issues along the way.. go to sleep if its all working good and you are just waiting

then submit the results , all of em rto repo, and review them with a ai with xhigh, output a paper. or results paper..

if working on something, wait x hours and look again.

### Assistant

This is close to right. Five things will break as drawn.

## GitHub can't hold the corpus

200k docs × ~40 pages of markdown is tens of GB across millions of small files. Git will die — not a size limit exactly, it's that packfile operations and clone times degrade catastrophically with object count, and your agent clones this repo every heartbeat.

Split it:

- **OCR text + page images** → HuggingFace Datasets. Public domain US federal docs, so redistribution is clean, it's citeable, and it's storage designed for exactly this shape.
- **Metadata** → parquet in the repo, or a sidecar dataset. One row per document, not one file per document.
- **Git holds** → code, plans, frozen targets, job scripts, results, ledger. Small text, high commit frequency. What git is actually good at.

Rule of thumb: if the agent doesn't need to diff it, it doesn't go in git.

*(Later revised in this chat: parquet was rejected in favour of flat `.md` files; metadata travels with the text to Hugging Face.)*

## The login-node cron is the one that'll bite you

A cron on a shared login node spawning Claude Code — which compiles things, retries jobs, and eats RAM unpredictably — is an agentic-access compliance risk in a smaller costume. First time it runs away, it degrades the login node for every user, and you own that.

Use **`scrontab`**. Slurm's built-in cron replacement — recurring entries submitted as real batch jobs. As site admin you can enable it. What it buys you:

- The agent runs in its own allocation, cgroup-limited, can't touch the login node
- Its compute is accounted and fairshare-visible — "waits its turn" becomes true instead of aspirational
- Matches the design: unprivileged Slurm job

Give it a dedicated `--account` so agent usage is separable in the accounting DB. That's your budget cap and your audit trail in one.

Note: the agent submits child jobs via `sbatch` from inside its own job. Those survive the parent exiting — fine, but track them by job ID in the ledger, never by process tree.

*(Later revised: scrontab/cron turned out to be disabled on the target clusters; the heartbeat became a self-chaining `sbatch --begin` tick job. See chat 06.)*

## "If no work running" serializes everything

Global lock means the whole system idles while one paper sits `PENDING` in the queue. Most of your wall clock *is* queue wait. You'd get through single-digit papers a year.

Per-paper state, N in flight, heartbeat as scheduler rather than worker:

> _[diagram: per-paper state machine — QUEUED (survived triage) → PLANNING (plan + freeze targets; side exit → CANNOT RECONSTRUCT, terminal, most common) → RUNNING (submit, watch, repair; fix loop; side exit → BUDGET HALT, terminal, hard cap) → CHECKING (plain code, no agent) → CONFIRMED or DIVERGED (terminal, the interesting one). Heartbeat advances every paper that has new state; no global lock. Agent writes only in planning/running; checking and terminal states are code.]_

## Wrong model tier for triage

You named Opus/Fable/Grok for the "find out if there's something there" step. That's 10⁴ documents — the expensive tier at that volume will hurt.

Split by cardinality:

| Stage | Volume | Model |
|---|---|---|
| Triage extraction | 10⁴ | qwen3-235b on Aleph, batched, free |
| Planning + adjudication | 10¹–10² | Opus/Fable, worth every token |

And change what you ask the cheap model to do. Not *"is this interesting?"* — that's unauditable and it'll say yes to everything. Ask it to **extract into a fixed schema**: machine named, wall time stated, grid/basis/ensemble size, the verbatim limitation sentence, reported numeric results with units. Scoring happens in plain code over those fields afterward. The AI suggests, the computer checks — applied one stage earlier.

Bonus: extracted fields are greppable and diffable. Model judgment isn't.

## Two smaller things

**Freeze targets before submitting.** Still missing from your flow. The plan must extract the paper's published numbers to a file, committed and hashed, *before* the first `sbatch`. Otherwise the agent gets 0.87, sees 0.91 in the paper, and tunes. Enforce it topologically — `git merge-base --is-ancestor targets_commit results_commit` is a one-line check that can't be argued with.

**Exit, don't sleep.** "Go to sleep if you're just waiting" burns an allocation to do nothing. Exit the job. Next heartbeat rebuilds state from git — it rebuilds a fresh picture from memory rather than carrying stale context along. Sleeping keeps stale context alive, which is the failure mode this design is built against.

## On the public repo

Public domain source docs, so redistribution is fine. But scrub before pushing: job scripts will contain partition names, account codes, node names, filesystem paths, usernames, module versions. That's a free reconnaissance packet for anyone interested in the cluster. Template the submission scripts with placeholders and keep the resolved values in a gitignored local config. Add a pre-commit hook that greps for hostname patterns — the agent will not remember to do this and you will not catch it by eye at commit 400.

## What I'd actually cut

Everything before the state machine. Build stages 1–4 as ordinary batch ETL you run by hand — harvest, OCR, sieve, triage. No agent, no heartbeat, no cron. You'll have the candidate list in a couple of weeks and you'll know the real hit rate.

Then build the loop against that list. If you build the loop first you'll be debugging agent orchestration against a queue of zero papers, which is the worst possible way to find out your phrase lexicon was too narrow.

---

### User

so wait you want me to use hugging face for the text i extract ..

### Assistant

Yes — but only the bulk OCR text, and it's a storage argument, not an ideological one.

The problem is git specifically. 200k documents of extracted markdown is millions of small files and tens of GB. Git stores every version of every object forever, and your agent clones or pulls that repo on every heartbeat. Packfile operations degrade badly at that object count. You'd be waiting minutes per wake-up to fetch data the agent doesn't diff.

So the split is:

**HF Datasets** — OCR text, page-level records, layout JSON. Immutable bulk output. Parquet shards, not one file per doc. Versioned, streamable, and you can pull a subset without cloning the whole thing.

**Git** — code, phrase lexicon, plans, frozen targets, job scripts, results, the ledger. Small text you actually diff and commit 400 times.

If HF bothers you — and there's a reasonable sovereignty argument for not putting a Canadian-built corpus of US federal documents on American infrastructure as the primary copy — the same split works with any object store. Local S3-compatible on Vulcan, or Alliance object storage, or just a versioned dataset directory on Lustre with checksums. The point is that bulk immutable output doesn't belong in version control; where it lives instead is your call.

HF is the *publishing* target, not necessarily the working store. Primary copy on Vulcan, mirror to HF for citation and reach.

---

### User

so then my git is only the ones we are actualy working on, or testing

### Assistant

Not quite. The axis is size and diffability, not active vs. inactive.

**All candidate metadata stays in git** — one row per paper, every paper that made it past the sieve, including the ones you'll never test. 10⁴ rows of extracted fields is a few MB. That's nothing, and it's the thing you want to review, diff, and argue about.

That matters for a reason beyond storage: the rejected candidates are your denominator. "We screened 4,200 compute-limited papers, 380 were reconstruction-complete, 40 survived supersession, we ran 12" — that sentence *is* the meta-science result. If git only holds the twelve, you've thrown away the paper and kept the appendix.

Also: terminal outcomes never leave. A paper that hits `CANNOT_RECONSTRUCT` keeps its directory forever — the plan, the note explaining what was missing, the ledger entry. That's a finding, not a failure.

```
repo/
  code/                    harvest, sieve, triage, checker
  lexicon/                 phrase patterns, machine specs
  candidates.parquet       every survivor, one row, all states
  papers/
    NTRS-19720012345/
      plan.md
      targets.json         frozen, committed pre-submission
      job/                 templated scripts
      results.json         extracted scalars only
      ledger.jsonl
      OUTCOME              confirmed | diverged | cannot_reconstruct
```

One thing you haven't hit yet that belongs in this rule: **job output is also bulk.** A DFT or CFD run produces gigabytes — checkpoints, field data, trajectories, plus Slurm stdout that can hit hundreds of MB on a chatty code. None of that goes in git.

Pattern: raw output stays on scratch or object storage, and `results.json` holds the extracted scalars plus a content hash and path pointer. The hash is what makes the claim reproducible; the 4GB of field data is what makes it re-derivable, and you only need to keep that for the runs that actually mattered.

Set a hard size guard in the pre-commit hook — reject anything over a few MB. The agent will absolutely try to commit a Slurm log at some point, and once it's in history it's in history.

---

### User

thats silly to split the meta and the sata into two spots like this

its better tyo put the meta and the data in huggingface

and only save the ones we will work on in the git

### Assistant

Fair — you're right, and my diffability argument was wrong. Parquet doesn't diff in git; every commit is a full binary blob. So the main thing I claimed you'd gain, you wouldn't.

And the coupling point is the stronger one: the metadata *is* columns of the same table the text lives in. Splitting a table across two systems with independent versioning is how you get silent drift when you re-OCR a batch and only one side updates. HF Datasets is parquet-native and queryable in place — you can filter on `machine_named IS NOT NULL` via DuckDB or the datasets server without pulling the corpus. Better than anything parquet-in-git gives you.

So:

- **HF** — corpus. One row per document: text, layout, extracted fields, sieve hits, triage output. Versioned, citeable, that's the published artifact.
- **Git** — code, lexicon, and the working directories for papers under test.

Two things to wire up so the split stays honest:

**Provenance pointer.** The sieve and triage code live in git, the output lives in HF. Write the git SHA into the dataset card for each revision. Otherwise in six months you can't tell which lexicon version produced which hit set, and the screening numbers become unreproducible.

**Outcomes flow git → HF.** A paper reaching `CONFIRMED` or `CANNOT_RECONSTRUCT` gets that written in git, where the work happened. Publish it back as a companion table or an added column on a later revision. Git is the write path, HF is the read path. Keeps the denominator intact — you can still say "4,200 screened, 12 run" from a single query — without git needing to hold the 4,200.

---

### User

lets only focus on hf

so we are gonna have 200k docs, convert to text ( if not text ) perhaps even explain pics

add some meta per doc..

so how are we saving this..

### Assistant

Three tables, and one rule that determines the whole layout.

## The rule

**Immutable and expensive separate from mutable and cheap.**

OCR costs GPU-days and you compute it once. Triage extraction costs hours and you will re-run it fifteen times as you tune the schema. If they live in the same table, every triage iteration rewrites 24GB of parquet where 99% of the bytes are unchanged text.

So the text table never changes after OCR. Everything derived lives in a small table joined on `doc_id`.

## Layout

```
vulcan-rcg/compute-limited-corpus/
  README.md                          configs declared in YAML frontmatter
  data/
    documents/year=1974/*.parquet    200k rows, immutable
    pages/year=1974/*.parquet        ~8M rows, immutable
    figures/year=1974/*.parquet      ~2M rows, immutable
  analysis/
    triage/*.parquet                 200k rows, bumped freely
```

Partition by year because the harvest is per-year NTRS ndjson and every query you'll write is year-scoped. Target ~500MB parquet shards.

## documents

| field | notes |
|---|---|
| `doc_id` | `NTRS-19740012345`, stable join key |
| `title`, `authors`, `date`, `report_number` | from source metadata |
| `source_url`, `source_sha256` | NTRS PDFs are public and stable — link, don't store |
| `text` | assembled markdown, full doc |
| `n_pages`, `ocr_model`, `ocr_date`, `pipeline_sha` | provenance |

## pages

| field | notes |
|---|---|
| `doc_id`, `page_no` | composite key |
| `text` | markdown for this page |
| `layout` | region JSON with bboxes |
| `latex_ok` | did emitted LaTeX parse — your free quality gate |
| `alt_text`, `agreement` | second-model output, **null unless they disagreed** |

That last one matters: storing both models for all 8M pages doubles the corpus for almost no information. Run `compare` on a sample plus low-confidence pages, store the alternate only where it differs.

## figures — this is where your instinct is better than you know

"Explain pics" undersells it. Figures in 1970s aero and physics reports are overwhelmingly **plots**, and a VLM caption — *"a graph showing lift coefficient versus angle of attack"* — is worthless here.

What you want is **digitization**: recover the actual data series from the curve. In that era, results were frequently published *only* as graphs, with no accompanying table. If the paper's stated result is a curve, the digitized curve **is** the target you freeze before submitting jobs. Without it, half your otherwise-viable candidates die at planning with nothing to compare against.

| field | notes |
|---|---|
| `doc_id`, `page_no`, `bbox` | location |
| `kind` | plot / photo / schematic / table |
| `caption` | OCR'd caption text |
| `description` | VLM output — useful for photos and schematics |
| `series` | digitized x/y arrays, null for non-plots |
| `crop_png` | the cropped figure, worth storing at ~2M rows |

Digitization is unreliable enough that it needs its own confidence field and a human spot-check before anything gets frozen as a target. But it's the difference between 40 usable candidates and 15.

## Don't store

Page rasters. 8M pages at ~200KB is 1.6TB and it's fully re-derivable from public PDFs you've already hashed. Keep figure crops only.

## Two practical things

Write `pipeline_sha` into every row and the dataset card — the code lives in git, the output lives here, and in six months you need to know which lexicon version produced which hit set.

License the derived OCR CC0 and say plainly in the card that sources are US federal public domain. Removes any ambiguity for downstream users, and it's the thing that makes the corpus actually citeable.

---

### User

wheret are the docs, you seem to only talk about rows. a doc coule be like 40 pages

### Assistant

_[empty reply in the original export]_

---

### User

siimoly sjow me the hf repoi , whart dir the docs go in.. what other files we need

### Assistant

```
vulcan-rcg/compute-limited-corpus/
│
├── README.md              ← dataset card. YAML frontmatter declares the
│                            configs below + license (cc0-1.0), then prose:
│                            what this is, sources, OCR models, pipeline_sha,
│                            known limitations, citation.
│
├── data/
│   │
│   ├── documents/         ← THE DOCS. One row = one whole report.
│   │   ├── year=1962/0000.parquet
│   │   ├── year=1963/0000.parquet
│   │   ├── ...
│   │   └── year=1990/0000.parquet
│   │        row: doc_id, title, authors, date, report_number,
│   │             source_url, source_sha256,
│   │             text        ← all 40 pages, concatenated markdown
│   │             n_pages, ocr_model, ocr_date, pipeline_sha
│   │
│   ├── pages/             ← same docs, split. One row = one page.
│   │   └── year=1974/0000.parquet
│   │        row: doc_id, page_no, text, layout,
│   │             latex_ok, alt_text, agreement
│   │
│   └── figures/           ← one row = one figure
│       └── year=1974/0000.parquet
│            row: doc_id, page_no, bbox, kind, caption,
│                 description, series, crop_png
│
└── analysis/
    └── triage/            ← derived, rewritten freely. joins on doc_id.
        └── 0000.parquet
             row: doc_id, machine_named, wall_time_hours,
                  grid_size, limitation_quote, reported_values,
                  triage_model, triage_date, pipeline_sha
```

A 40-page report is **one row in `documents/`** (whole `text` field) and **40 rows in `pages/`**. Same document, two granularities — you don't pick, you write both. `documents` is what you grep. `pages` is what you cite and re-check.

No per-document directories, no loose files. Parquet only, ~500MB shards, partitioned by year.

Files you need beyond the data:

- **`README.md`** — required. The YAML frontmatter is what makes `load_dataset(..., "pages")` work.
- **`.gitattributes`** — HF usually auto-generates, but confirm `*.parquet filter=lfs` is there before the first big push.

Optional, worth having:

- **`scripts/`** — a stub loader if you want non-parquet-native consumers, plus a `verify.py` that re-hashes source PDFs against `source_sha256`.
- **`LICENSE`** — CC0 text for the derived OCR, with a note that sources are US federal public domain.

---

### User

why am i useing parquet

so all we need to do is , convert to text, then save .. thats it maybe some meta but thats costly as we dont need ai to read it .. save the text

### Assistant

You're right, I over-specified. Parquet's advantage is reading columns without reading the text — but your stage 2 is grep, which reads all the text anyway. It buys you nothing on the main path and costs you a pyarrow dependency and the ability to just look at the file.

The one thing that doesn't work is 200k loose `.txt` files. **HF repos are git+LFS underneath** — same wall that pushed you off GitHub. HF's own guidance is to avoid large file counts, and you'd feel it on every clone and push.

So: don't shard for cleverness, shard because the backend is git. Use JSONL, gzipped, one file per year:

```
data/
  1962.jsonl.gz
  1963.jsonl.gz
  ...
  1990.jsonl.gz
```

One line per document:

```json
{"doc_id":"NTRS-19740012345","title":"...","date":"1974-03","report_number":"NASA-TN-D-7614","source_url":"...","n_pages":42,"ocr_model":"glm-ocr","text":"...full 42 pages..."}
```

~30 files total. `zgrep` works directly, which *is* your sieve. `zcat 1974.jsonl.gz | head -1 | jq .text` to eyeball it. `load_dataset` reads jsonl natively. No pyarrow.

On metadata — you're conflating two kinds:

**Free.** Title, date, report number come from the NTRS ndjson you already downloaded. `n_pages`, `ocr_model` come from the OCR run itself. Zero AI cost, zero extra passes. Keep these — re-joining NTRS later is annoying and you'd regret dropping them.

**Costly.** Triage extraction — machine named, wall time, limitation quote. You're right that this doesn't belong here. Separate pass, separate file, after the sieve has cut 10⁶ down to 10⁴. Write it as `triage.jsonl` keyed on `doc_id` and join when you need it.

So the OCR job writes text plus the metadata it already has in hand, and nothing else. That's it.

---

### User

but why are we doing this .. why do we care about this dat a..

we are savinfg the files in the repo as txt

### Assistant

Fair. You're right on the metadata — the filename *is* the doc_id, and the NTRS ndjson already sitting on your disk has title, date, report number for every ID. Join when you need it. Inlining it into the text files buys nothing.

And I think I answered the wrong question two turns ago. You don't need HF yet at all.

**Stage 1 output is just files on Lustre:**

```
/scratch/<user>/corpus/text/
  NTRS-19740012345.txt
  NTRS-19740012346.txt
  ...
```

One per doc, 200k files, flat or split by year if you like. That's what a filesystem is for. `rg -l "limited by available comput" /scratch/<user>/corpus/text/` is your entire stage 2. No parquet, no jsonl, no schema.

HF only becomes a question when you go to *publish*, and at that point the constraint is just that HF is git+LFS underneath — 200k loose files is the same wall that pushed you off GitHub. Solution then is one tar per year, ~30 files. Archive format, not working format. The working copy stays extracted on Lustre.

But that's a decision for after the OCR run, not before. If the sieve hit rate comes back at 0.2% the corpus isn't worth publishing anyway.

So: OCR writes `.txt`, one per doc, done.

---

### User

yes

it should be a repo .. perhaps with a dir for source

then a dir for each year in that source

and the file, since we have the item , can be like you said. thast all we neeed at this stage.. we may have 200  - 1000k docs, they can be all sorts of different sizes.. also we sholud proibvably save the source

i was gonna  use ragflow as it disassembles the doc, but this will work.

### Assistant

Layout's right. Source-then-year is the correct nesting — different ID schemes, different coverage windows, and you'll re-OCR one source without touching the others.

```
corpus/
  manifest.jsonl              doc_id, source, year, url, sha256, status, pages
  ntrs/
    1974/NTRS-19740012345.md
    1975/...
  osti/
    1982/OSTI-4567890.md
  dtic/
    1979/ADA0712345.md
```

Call them `.md` — GLM-OCR emits markdown with LaTeX formulas and structured tables. Grep doesn't care, but the extension should tell the truth about what's in the file.

**Source PDFs stay on Lustre, not in the repo.** 200k × ~3MB is 600GB; at 1M docs you're at 3TB. Keep them under `corpus/pdf/` on scratch, out of version control, and record `sha256` + `url` in the manifest instead. That gives you verifiable provenance without carrying the bytes.

If you want a preservation copy — material does disappear from federal sites — that's a real argument. Just make it an archival decision with its own storage, not a git decision. Tape or object store, not a repo.

**The manifest is the one thing you're missing.** With 200k–1M docs you need a single file answering "what happened to this doc." Otherwise a missing `.md` is ambiguous between never-harvested, harvest-failed, OCR-failed, and OCR-produced-nothing. One JSONL line per doc, appended by the harvest and updated by the OCR job:

```json
{"doc_id":"NTRS-19740012345","source":"ntrs","year":1974,"url":"...","sha256":"...","pages":42,"status":"ok"}
```

Status values you'll actually hit: `ok`, `pdf_404`, `pdf_corrupt`, `ocr_timeout`, `ocr_empty`. That last one matters — a scanned page that produced zero text is a *finding* about your OCR coverage, not an absence.

**On the size variance** — this bites you at OCR time. Docs range from 8-page NACA notes to 400-page NASA technical reports. If you shard the array job by document count you'll get tasks finishing in minutes and tasks running for hours, and your array will be held hostage by a handful of stragglers. Get page counts during harvest (`pdfinfo`, cheap) and shard by **total pages per task**, not docs per task. Same trick you'd use for any ragged workload.

On RAGFlow: you're not losing the disassembly — GLM-OCR ships PP-DocLayoutV3, so you get layout regions and structured tables directly. RAGFlow comes back in at stage 3 over the few thousand survivors, which is where retrieval actually earns its keep.

---

### User

what sources will i need to get this data , just give me the links of the papers

### Assistant

**NTRS (NASA)** — your best source. ~200k full-text docs, NACA 1900–1958 + NASA 1958–.
- Search/UI: https://ntrs.nasa.gov
- API: https://ntrs.nasa.gov/api/citations/search
- Bulk metadata (ndjson, one file per year): https://ntrs.nasa.gov/api/openapi — the bulk export links are listed there

**OSTI (DOE)** — best conceptual fit, patchy pre-1991 full text.
- Search: https://www.osti.gov
- API v1: https://www.osti.gov/api/v1/records
- OAI-PMH: https://www.osti.gov/oai
- Legacy scanned reports: https://www.osti.gov/servlets/purl/ (by report ID)

**DTIC (DoD)** — public/unlimited slice only, coverage thins fast before ~1998.
- https://apps.dtic.mil/sti/
- Search API: https://discover.dtic.mil

**NIST** — smaller but clean, good 1960s–80s computational work.
- https://nvlpubs.nist.gov/

**Secondary / gap-fillers:**
- Internet Archive (has scanned NACA + lab report collections): https://archive.org/details/nasa_techdocs
- HathiTrust full-text search (pre-1929 fully open, later govt docs often open): https://babel.hathitrust.org
- USGS Publications Warehouse: https://pubs.usgs.gov
- NIH/NLM (if you want biomedical compute-limited work): https://www.ncbi.nlm.nih.gov/pmc/tools/openftlist/

**For supersession checking (stage 2.5):**
- OpenAlex CC0 snapshot: https://docs.openalex.org/download-all-data/openalex-snapshot

Start with NTRS bulk ndjson — it's the only one that gives you clean per-year metadata plus direct PDF links in one pass.
