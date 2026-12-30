# 00 — Where the Autonomous Researcher began: the Aleph catalog and the concept brief

- **Date:** 2026-06-15
- **Topic:** The earliest conversation in this series. A walk through the Aleph model catalog (169 models, ~148 of them scientific), the realization that the catalog *is* the action space for an agentic science loop, the generator/verifier split, "persist research state, not context", in-silico verifiers and validity tiers, five example loops across disciplines, and the writing of the concept brief — first as "GOLEM" (rejected) and then as **The Autonomous Researcher**.
- **Why it matters here:** the loop design, the safeguards and the DOE Genesis Mission framing that later chats build on all start in this conversation. The PDF produced at the end is the "concept brief" referenced in later chats and posts.
- **Source:** claude.ai chat, exported and sanitized (personal details and colleague emails removed; tool calls and long generated HTML summarized; the generated PDF/HTML artifacts are not included).

---

### User

https://github.com/ualberta-rcg/aleph

are you able to look around on this .. ?

### Assistant

> _[tool: web_fetch of the repo]_

Yes. This is the Aleph repo — the RKE2 + Warewulf + HAMi + KServe/Knative inference platform for Vulcan, with a FastAPI gateway exposing OpenAI- and Anthropic-compatible endpoints.

Top-level layout: docs and planning (`README.md`, `CLAUDE.md`, `RUNBOOK.md`, `CHANGELOG.md`, gateway architecture/design docs, plus the split `models.md` / `model-usage.md`); code and manifests (`gateway/`, `models/` with per-model `InferenceService` + PVC + `details.yaml` cards, `install-kubeflow/`, `storage/`, `scripts/`, `scratch/`, `demo/`). 179 commits, Python 91% / Shell 9%, MIT.

The web fetch only renders the README — to look inside, I can pull raw files or clone it.

_[Several turns followed on what identifying details the public README exposes. The user clarified: the machine in question is a throwaway POC box, the repos are public on purpose and actively promoted, so none of it is a finding. Those turns are omitted here.]_

---

### User

look att the models

### Assistant

> _[tools: cloned the repo and aggregated every `details.yaml` by type/domain/subdomain]_

That's a serious catalog. **169 models, and only ~21 of them are chat/reasoning/VLM LLMs. The other ~148 are scientific inference models.** That's the unusual and genuinely valuable thing here.

- **Chat / reasoning / multimodal (~21):** Qwen3 (235B, 32B), Qwen3.5/3.6 variants, GLM-4-32B + GLM-Z1, gpt-oss-120b/20b, DeepSeek-V2-Lite, R1-distills, QwQ-32B, Phi-4-reasoning, Gemma 3/4, MedGemma-27B, OpenBioLLM-70B, OceanGPT-30B, Command-R-7B, Qwen2.5-VL family, Qwen2.5-Coder-32B, TinyLlama.
- **Embeddings + rerank (~50):** BGE (m3/small/reranker), E5, SPECTER2, SciNCL, SciBert, MedCPT, plus domain embedders.
- **Proteins/structure:** AlphaFold2, OpenFold-3, ESMFold, Boltz-2, ESM1b/ESM2, ESMC, ProteinMPNN, LigandMPNN, ProtGPT2, ProGen2, Ankh, SaProt, ProstT5, DiffDock.
- **Genomics/RNA:** DNABERT-2/S, Nucleotide-Transformer, HyenaDNA, Caduceus, GENA-LM, Enformer, Borzoi, RNABert/RNA-FM/RNA-MSM, SpliceBERT, Geneformer, scGPT.
- **Weather/climate/earth (~18):** GraphCast, Pangu-Weather, FourCastNet3, FengWu, Aurora, NeuralGCM, Prithvi-WxC/EO, ClimaX, Clay, Galileo, SatMAE, TerraMind, Surya.
- **Materials/chemistry:** MACE (mp/mh), MatterSim, CHGNet, MatterGen, UMA, ChemBERTa, MolFormer, ChemGPT, BioT5, Chem-T5.
- **Time-series:** Chronos-Bolt, Moirai, TimesFM, Lag-Llama, TimeMoE, Moment, Sundial, TTM, Timer.
- **Medical imaging/CV:** TotalSegmentator, MedSAM, MaskRCNN, RetinaNet, YOLOv8, Depth-Anything, ArcFace, DINO, Dust3r/Mast3r.
- **Astro:** AstroCLIP, AstroPT, AstroSage, AION.
- **Misc:** Aeneas + Ithaca (ancient text restoration), Ancient-Greek-BERT, BirdNET + MegaDetector + Zoobot, SeisBench, LeanDojo, Kandinsky-3 + XTTS-v2 + CLAP.

The card schema is clean — schema_version 2, with `routing`/`scaling`/`behavior`/`limits`/`input_map`/`output_map`/`catalog`/`server_config`, scale-to-zero defaults, per-model vLLM notes.

_[Two turns followed on `TEST-STATUS.md` (161 healthy of ~169; 5 failures each with a clear root cause; three of them the same gated-Meta-token cause) and the LLM scorecard (failures cluster by model family — GLM, Gemma, R1-distill — suggesting a handful of family-specific parser fixes rather than many independent bugs). Omitted here as operational detail.]_

---

### User

focus on the science thing

so you are the scientist.. 

you want to look for protiens that are good at x thing ( or however it works ) 

so you get your agent to generate a folded protien, then use that and run slurm jobs against it to see how it compares, when done commit to a repo. next time the loop starts , a new protien is folded. 

i suspect there are better example loops where its not quite a scientist, but a loop , thats at least aprtially agentic, tho can be triggered via cron

_[The user's framing turn before this one asked: imagine you are an agentic loop on a cron job, waking every 4 hours on an HPC cluster, with RAGFlow and the model catalog available via jobs, saving state between runs — a scientist could enable this as an AI scientist that runs and watches jobs and does repetitive complex science tasks.]_

### Assistant _(to the framing turn)_

The key reframe: **your science catalog *is* the action space.** Every AI-scientist project out there bolts 3–5 tools onto an LLM. You have 148 typed scientific endpoints with machine-readable I/O contracts already written — the `input_map`/`output_map` in the schema_v2 cards are exactly what an orchestrator needs to *compose* them into pipelines without a human wiring each step. "Find candidate binders for target X" decomposes into fold (AlphaFold2/ESMFold) → generate (RFdiffusion/ProteinMPNN) → dock (DiffDock) → score → rank, and the agent can plan that chain because each card says what goes in and what comes out.

Second reframe: **the loop is a reconciler.** Desired state = "hypothesis answered." Observed state = whatever `sacct` plus the results dirs say. Every wake: load state → poll the cluster → ingest completed results → decide → act → checkpoint. The agent isn't "an LLM doing science," it's a reconciler whose action space happens to be a national HPC allocation.

On state: **persist research state, not context.** Don't try to save the agent's context window between runs; it's lossy, expensive, and drifts. Persist a structured research object — goal/hypothesis tree, an experiment ledger (what's been tried and what failed, so it doesn't loop), a job table (job_id → what it gates → expected completion), and findings with full provenance (model version, params, input hash). Each wake-up rehydrates a *fresh* context from that store. Two-tier memory: a structured store for current state, RAGFlow for unstructured long-term memory — with findings written *back* into RAGFlow so future runs, or another scientist's agent, retrieve them.

The honest parts, because this is where these systems die:

- **Hallucinated success is the dangerous failure mode.** An LLM will cheerfully report a great docking score on a fold that silently failed. Results that gate decisions must be checked by code.
- **Cost guardrails are non-optional.** Per-goal node-hour budget, max concurrent jobs, and a human-approval gate for anything expensive. The orchestrator runs as a tiny CPU process, never as a GPU job competing with its own work.
- **Two versions of this exist.** *Orchestration* (runs known pipelines, watches jobs, retries, summarizes, flags anomalies) is achievable now and enormously valuable. *Discovery* (proposes genuinely novel hypotheses) is what the papers oversell. Build the reconciler that's bulletproof; let discovery be an emergent bonus, not the spec.

---

### User

since it can run hpc jobs cant . or arent the results testsed'

### Assistant

Yes — and that's the lever the whole design turns on. But split "the job ran" from "the result is tested."

The computational result is real: when AlphaFold2 folds a sequence, the PDB and the pLDDT are real artifacts produced by real software. That's a genuine edge over systems that only reason in text. But three failure modes survive a successful job:

1. **The agent misreads a real result** — file says pLDDT 42 (garbage fold), summary says "high-confidence structure obtained." The artifact is real; the *interpretation* is the hallucination. Fix: the LLM never eyeballs the number. `pLDDT > 70` is an `if` statement, not a judgment the model is allowed to make. **Generator proposes; verifier decides.**
2. **Silent success** — job exits 0, writes a plausible file, but the input was truncated or NaNs got zero-filled. Needs schema and sanity validation of the *output*, not just job state.
3. **Method-correct but scientifically weak** — a real docking pose with a real confidence is thin evidence for "this binds in a cell." More compute doesn't fix this.

**The degree to which this agent can run autonomously is exactly the degree to which its tasks have an in-silico verifier.** Where a cheap deterministic verifier exists, let it iterate hard: a Lean proof checks or it doesn't; a predicted structure can be scored by RMSD/TM-score against a known PDB, cross-checked ESMFold-vs-AlphaFold, or run through MD for stability; retrosynthesis is self-checking in the catalog, since chem-t5 runs both directions. In these regimes the agent can spawn *validation jobs*, and "testing the result" becomes more Slurm jobs in the action space.

Where no in-silico verifier exists, the cluster gives you better-prioritized hypotheses, not confirmed results — the agent is a triage engine that maximizes the hit-rate of the expensive real-world test.

So tag every finding by how well-verified it is — **computed / cross-validated / method-limited / needs-wet-lab** — and forbid the agent from promoting a lower tier to a higher one.

One caveat so you don't over-trust the verifiers: cross-model agreement reduces variance, not shared bias. Two protein LMs trained on the same PDB can agree and both be wrong on a novel fold. Ensembling is evidence, not proof.

---

### Assistant _(on the protein-loop framing)_

What you've sketched is a **generate-evaluate-record loop with an agentic decision at one hinge.** The protein folding is incidental; the *shape* is the point: propose a candidate → run expensive evaluation jobs → commit the scored result → next wake, propose the next one, informed by what's accumulated in the repo. The repo *is* the state — git history is the experiment ledger, which gives you provenance, diffing and rollback for free without designing a state store.

**Most of that loop is deterministic, and only one step needs to be agentic.** Fold-job-score-commit is a pipeline a bash script runs. The only place intelligence earns its keep is "given everything in the repo so far, what's the next candidate worth the GPU-hours?" That's the hinge. This is the trap the AI-scientist papers fall into — they make the LLM drive every step, which is where the hallucinations and cost blowups come from.

So the cleaner mental model isn't "scientist." It's an **optimization loop with an LLM-guided proposer.** Better-fitting examples, all the same skeleton with the domain swapped:

- **Closed-loop optimization** (strongest fit): active-learning / Bayesian-optimization loops — propose, evaluate, update the model of the space, propose better. MACE/CHGNet/MatterSim are exactly the evaluator for materials the way folding is for proteins. Real and deployed (self-driving labs, A-Lab at Berkeley).
- **Continuous benchmarking / eval harness:** every few hours, a new model lands or a new test drops → fire the eval jobs → commit scores → open an issue if something regressed. Mechanically identical, with zero hallucination risk because nothing is interpreted, only measured. Good first build to prove the harness.
- **Monitor-triage-act:** wake → poll cluster or data source → if something interesting, spawn analysis jobs → summarize → escalate or file. Lowest-risk, highest-reliability member of the family.

The unifying skeleton:

```
cron → load state (git/db) → sense (poll jobs, ingest finished results)
     → [AGENTIC STEP: decide next action given history]
     → act (submit slurm jobs) → checkpoint (commit) → sleep
```

Three swappable slots: what's the search space, what's the evaluator job, and how agentic the decide step needs to be (random → bandit → BO → full LLM planner).

Build order: stand up the skeleton with the *eval-harness* fill first (no hallucination risk, proves state + cron + commit works), then swap the fill to the protein or materials loop once the loop itself is boring and trustworthy.

---

### User

ist true, tho , when its running jobs , having agentic ai run even generated scripts , give it the operatunity to fix errorsm and write notes for next loop.

what other good example loops should i use.  could you make 5 . each fron a different disiplin

### Assistant

You're right, and it's the real argument for the LLM being in the loop at all: a deterministic pipeline halts on the first unhandled error and waits for a human; an agentic loop can read the stderr, recognize "OOM → resubmit with more memory" or "missing module → load it," patch the script, and keep going — then leave a note so the next wake doesn't re-learn the lesson. The notes file *is* learned operational knowledge accumulating across runs. That's the difference between a cron job and something that gets better at its own plumbing. The guardrail: let it fix *operational* failures freely; don't let it edit away a *validity* check because the result was inconvenient. Fixing "the job crashed" is good; "fixing" a bad score is fraud.

**1. Computational chemistry — reaction-condition optimizer.** Propose a condition set (solvent, temperature, catalyst loading), run the predictor jobs, score, update a Bayesian-optimization surrogate, commit the point. Agentic value: when a sim diverges or a geometry won't converge, read the log, adjust the input, resubmit. Verifier: physical sanity, deterministic. Catalog: ChemBERTa/MolFormer, chem-t5 for forward-synthesis sanity checks.

**2. Materials science — stable-compound discovery.** Propose compositions biased by what's already on the convex hull → relax with a force-field job → compute formation energy and distance-to-hull → commit; promising ones queue for higher-fidelity DFT. Agentic value: relaxations fail constantly, so the agent diagnoses, retries, and notes "compositions near X family keep failing to relax." Verifier: force-field energy then DFT — two-tier in-silico. Catalog: MACE-mp, CHGNet, MatterSim, UMA, MatterGen. **A layup given the catalog; mirrors Berkeley's A-Lab. Build this or #1 first.**

**3. Astronomy — anomaly triage on streaming surveys.** Pull the new batch → embed → flag objects far from the known distribution → run follow-up classification on the flagged set → commit a ranked candidate list, escalate the top few. Agentic value is routing, not script-fixing: which follow-up model to run, and tuning the flag threshold from feedback notes. Verifier: cross-model agreement plus known-object catalog cross-match. Catalog: AstroCLIP/AstroPT/AION, AstroSage.

**4. Genomics — variant-to-function annotation.** Ingest new variants → run effect-prediction jobs (Enformer/Borzoi for regulatory, SpliceBERT for splicing, the DNA LMs for conservation) → reconcile → commit annotations, escalate high-impact hits. Agentic value: orchestrating a multi-model consensus and recording which model combinations conflict on which variant classes. Verifier: agreement plus known-variant ground truth. Honest caveat: triage, not confirmation.

**5. Climate — forecast-skill backtesting harness.** Pull the latest verified observations → score every standing forecast against what actually happened → update the skill table → propose a new ensemble weighting or model to trial → commit. Agentic value: a *real, honest reward signal* (yesterday's forecast vs today's truth), plus fixing the constant data-plumbing breakage that kills these pipelines. Verifier: the future arrives — the cleanest verifier in the list. Catalog: GraphCast, Pangu-Weather, FourCastNet3, FengWu, Aurora, ClimaX, NeuralGCM, plus the time-series stack.

Two patterns across the five: **search loops** (1, 2 — propose-and-score against a computable objective, agent as smart optimizer) and **monitor loops** (3, 4, 5 — react to incoming data, agent as smart triage/router). They rank by verifier honesty: #5 has the realest signal, #1/#2 have solid deterministic checks, #3/#4 are triage that hands off to humans.

---

### User

can you sorta output a  doc / pdf with a diagram and explanation of the loop .. AI Scientist. ( or wharever is a kewl name.. ) but perhpas also think about genisis mission .. they are doing some thing simmilar

we woudl need to make a dioagram of the loop, then in a marketing like way, explain why someone (each disiplin) would use this, then the flow exapmple for each displin.

The tools it will get to use are

Agenrtic AI , say claude code, but it can be differnt
Slurm HPC Cluster and CVMFS for common system . will also need to deal with fairshare
GitHub/GitLab - for project and data storage, potentially globus storage too, if data is big.. but github , should be state, or at least home dir.
LLM/Inference Endpoint ( like Aleph with many scince models )
Somethink like RagFlow where we an use enbeddings and rag to search things

a login node with corn

### Assistant

> _[tools: web_search on the DOE Genesis Mission; then built a designed HTML document with an embedded SVG loop diagram and rendered it to PDF via Playwright/Chromium, with page-image QA]_

Genesis context: DOE's Genesis Mission (Nov 2025 executive order) is the top-down, classified-capable, heavily funded version — "AI agents to explore design spaces, evaluate experimental outcomes, and automate workflows," which ORNL describes as "a continuous loop between data, simulation, and experimentation." This idea is the *same loop*, bottom-up, open, and runnable today on existing Alliance infrastructure. Strong positioning hook.

_[Claude then produced a 4-page PDF concept brief codenamed **GOLEM** (Generative Orchestration Loop for Experimental Method) — a five-node ring diagram (SENSE → REASON → ACT → VERIFY → RECORD) around a persistent STATE core, a toolbelt section, five discipline cards, a guardrails page, and a Genesis positioning page. The full generated HTML is omitted here.]_

---

### User

golem is a terrible word. lets not call it that

its called AI Scientists, or something like this, 

we need better more understandable 

the loop may wake up every hour or whatever, but it can continue to run agentically each time. and also these are too specific , and they need to be able to bne understood by opthers easily

### Assistant

> _[Rebuilt the document and re-rendered the PDF.]_

Fair — "golem" was me being too clever. Dropped. And you're right on both counts: the rigid "every 4 hours, 5 fixed steps" undersells it (each wake is a full agentic session that can loop and work on its own), and the discipline examples were written for insiders.

Name options, all plain and self-explanatory:

- **The Autonomous Researcher** *(the one used)* — clear, says exactly what it is
- **AI Research Agent** — most literal, closest to "AI scientist"
- **Self-Driving Science** — borrows the understood "self-driving lab" idea
- **The Standing Scientist** — "standing" as in always-on

**The key reframe in the diagram:** a **scheduled heartbeat** wakes a **session**, and each session is itself an agentic loop that works on its own — observe → decide → run → check → go again, many rounds, until it makes progress or spends its budget. Memory spans sessions so it always picks up where it left off, and the timeline strip shows session 1 → 2 → 3 → … → the goal.

### The brief's contents, as rebuilt

**Hero:** "The Autonomous Researcher — an AI scientist for HPC clusters. It wakes on a schedule, works on its own, and remembers."

**Section I — the idea:** most "AI scientist" tools only *talk* about experiments; this one lives on the cluster, so it can run them. It does the patient, repetitive part — propose, run, check, record, repeat — without a human babysitting every step. The clever thinking happens at one point each round: given everything learned so far, what is the next job worth running? Same approach as the DOE Genesis Mission, built from open tools and deployable on a single allocation.

**Section II — how it works:** the heartbeat/session diagram described above. Only *decide* is the AI; *check* is plain code.

**Section III — what it's made of** (plain-language toolbelt):
- **The brain** — an AI agent: decides what to do next, reads error messages, fixes a broken job and tries again, writes notes for its future self (e.g. Claude Code, interchangeable).
- **The hands** — the HPC cluster: submits and watches jobs like any other user, and waits its turn fairly.
- **The instruments** — a library of science models: hundreds behind one interface, for folding proteins, simulating materials, forecasting weather.
- **The memory** — a shared repository: every result, note and dead end saved with full history.
- **The recall** — a searchable knowledge base: past findings indexed so the agent, or a colleague's agent, can look up what was already learned.
- **The heartbeat** — a simple scheduler: wakes the agent on whatever rhythm you choose; each wake rebuilds a fresh picture from memory rather than carrying stale context.

**Section IV — where it helps** (five plain-language examples): searching for better materials; designing new molecules; making sense of DNA data; forecasts that improve themselves; finding the rare discovery in the flood. Each card leads with the human problem, gives a one-line "each session" flow, and a light "how it's checked / uses" footer. The closing line: *the agent proposes, the cluster tests, plain code checks the result, and the memory grows* — swap the field and the science models; the machinery doesn't change.

**Section V — why you can trust it to run on its own** (the safeguards):
- The AI suggests; the computer checks.
- Every finding is labelled by how sure we are, from "computed" to "needs a real-world lab test", and the agent can't quietly upgrade a weak result into a strong claim.
- It can fix its plumbing, not its answers.
- It stays within budget and waits its turn: hard compute limits, a sign-off step before anything expensive, fair queuing.
- Agreement is evidence, not proof — several models can share the same blind spot.
- Everything is written down: which model, which settings, which exact inputs.

**Section VI — the bigger picture:** the same idea at a scale you control. Genesis is top-down and national (17 labs, new flagship supercomputers, a secure government cloud, frontier-lab partnerships, a decade-long multi-billion-dollar build). The Autonomous Researcher is bottom-up and open: the same wake–work–check–remember loop, assembled from tools you already run, deployable on one allocation, transparent and owned by you. The autonomous research loop is no longer speculative — it's national policy. The open question is whether everyone else gets a version they can see inside and run themselves.

**Artifacts produced:** `The-Autonomous-Researcher.pdf` (3 pages) and its HTML source. Neither is included in this folder; the PDF is the "concept brief" attached to later posts and referenced in chats 01–06.
