# Design Discussion History — AI Computational Peer Review Loop

*Curated chronological summary of the design conversations, pivots, and decisions that produced [`MASTER_PLAN.md`](./MASTER_PLAN.md) and [`RESEARCH.md`](./RESEARCH.md). Excludes unrelated OCR/harvest operations.*

---

## 1. Starting Point: "Discovery Finder" & Two-Loop Concept

The initial framing was **computational archaeology / discovery hunting**: scan 1950–1980 NASA/NACA reports (~96k papers) to find ideas or analyses that authors could not compute in their era, re-run them on modern HPC, and surface "diamonds."

**User's core two-loop intuition:**
- **Loop 1 (Scan 1):** Go through all OCR'd papers and flag ones that can be tested/proved with Slurm, CVMFS solvers, compute, and agentic calls — plus papers that explicitly hit compute limits or proposed untestable ideas.
- **Loop 2 (Per-Paper Agentic Verification):** Process shortlisted papers one by one, agentically running tests on Slurm, saving thoughts/code/logs/results to a repo, and generating an **AI Peer Review** report pushed to the repo.

**Key user reminder:** Use **real CVMFS physics solvers** (`SU2`, `OpenFOAM`, `Gmsh`, `ParaView`, plus `scipy-stack`), not just toy hand-rolled Python scripts.

**Prior proof-of-process already built (`example-using-agenticai/naca-papers/`):**
- `PROCESS.md` defines a proven per-paper layout (`pdf/`, `ocr/`, `sim/`, `sbatch/`, `results/`, `logs/`, `ai-report/`) and hard engineering lessons (*"a green exit code is not a result"*).
- 13 short 1950s NACA papers staged; **2 completed end-to-end**:
  - `NTRS-19930092040` (Lessen 1950) — Orr–Sommerfeld stability; recovered the lower neutral-curve branch missed in 1950.
  - `NTRS-19930082992` (Pekeris 1951) — found an arithmetic inconsistency in eq. (9) and showed the energy argument is regime-specific.

---

## 2. Pilot Sizing & First Reality Checks

A 600-doc sample across 5 years (1956–1979, excluding `REPRINT`s) showed:
- **12.2% (73/600)** strong explicit compute-infeasibility hits (~10–11k across ~90k non-reprints).
- **5.0% (30/600)** strong + method-locked analysis candidates (~4–5k docs).
- Richest pools: `CONTRACTOR_REPORT` and `OTHER` (which holds NACA Research Memoranda & Technical Notes).
- Roughly half of raw `"not feasible"` hits were hardware/manufacturing noise → confirmed Scan 1 needs an LLM triage pass over abstract+intro.
- Poster-child hit found: `NTRS-19930084674` (1956, flexible 35° swept-wing airplane dynamics: *"a prohibitively large number of degrees of freedom would be needed"*).

---

## 3. Strategic Pivot: "AI Computational Peer Review" (Audit First, Diamonds Emerge)

**User's key reframing:**
> *"I guess we would just simulate the things they mention, or do the simulation of what we can and best on things they can't… so it's like an AI peer review rather than discovery finder — though there could be diamonds in the pile."*

This solved the biggest flaw of a pure "discovery finder" (burning 90% of compute waiting for rare eureka moments, and risking hype/overclaiming). Every reviewed paper produces one of **four honest verdicts**:
1. **Confirmed** — modern simulation matches original analytic/experimental results.
2. **Refined / Discrepancy** — original simplification broke down at the edges; quantified delta reported.
3. **Extended** — simulated the regime the authors explicitly couldn't compute *(where true "diamonds" emerge naturally)*.
4. **Unverifiable** — missing geometry/BCs/assumptions; documented cleanly with reason codes in a **Parking Lot** for future re-scans as new solvers arrive.

**Two mandatory guardrails locked in:**
- **Mandatory Baseline-Match Gate:** Reproduce at least one computed or experimental point from the paper within an uncertainty band *before* running extensions — prevents silent OCR transcription or BC setup bugs from masquerading as discoveries.
- **Physics-Gated Review Before Prose Review:** Programmatic checks (known-answer verification, baseline-match, residual convergence, 2-level refinement / GCI, conservation laws) run on raw solver outputs and are immutable *before* any LLM reviewer sees the write-up.

---

## 4. Document Grounding & RAGFlow Discussion

**User's initial idea:** Use **RAGFlow** *after* Scan 1 to ingest shortlisted papers for better table/document reading before heavy simulation work.

**What the deep dive confirmed and refined:**
- **Confirmed:** Running document grounding *only* on Scan 1 survivors (~50× smaller than the full 96k corpus) is the right place in the pipeline.
- **Important correction from research:** RAGFlow's DeepDoc runs CPU-only in 1.0, has no peer-reviewed accuracy benchmark on historical scans, and its citations are **chunk-level (`positions`)**, not cell-level — so a cited crop does *not* prove a numeric parameter matches the scan.
- **Refined architecture:** Strict **two-track division** — PDF is used for **geometry only** (page/cell/figure bounding boxes via **Docling** or **PaddleOCR PP-StructureV3**, with MinerU-style stable locators), while **GLM-OCR markdown remains the sole text/LaTeX authority**, joined by `page + bbox`. Numeric extraction gets its own structured gate (verbatim substring check, confidence, dual-engine agreement, physics sanity). **Defer standing up an off-cluster RAGFlow Docker stack** until a 5–10 paper pilot proves simple page-level grounding (`<!-- p=N -->` + PDF page crops) isn't enough.
- **Plot digitization:** First-pass **DePlot** + human-calibrated **WebPlotDigitizer** for load-bearing vintage curves; do not expect full automation on hand-drawn log plots.
- **Gold set gap:** No published benchmark evaluates numeric exact-match on typewriter-era technical tables → building a small hand-labeled gold set (~200 cells + 30 curves) scored with numeric exact-match + TEDS/CDM/CER (following olmOCR-Bench / OmniDocBench) calibrates our gate and is a citable contribution itself.

---

## 5. Multi-Cluster Processing via Git

**User's architectural addition:**
> *"I would like the main processing to be done on many clusters using git to centralize — I assume we could get them to load and checkout work, and commit to check in work. As long as different dirs, it's cool. May not work for initial pass, but work passes maybe."*

**Design locked in (confirmed the user's caveat):**
- **Initial pass (Scan 1):** Runs once on one cluster over the ~6 GB of OCR markdown.
- **Work passes (Loop 2 & Review):** Distributed cleanly across multiple clusters with git as the shared work queue and provenance layer — no central scheduler needed:
  - Scan 1 writes immutable `work/<doc_id>.json` tickets.
  - Cluster workers claim work via `claims/<doc_id>.claim` leases (`cluster`, `jobid`, `lease_until`; stale leases reclaimable).
  - Each worker writes *only* to its own `papers/<doc_id>/` directory and checks in via `git pull --rebase && git push` with bounded retries — unique paths prevent merge conflicts.
  - **HTTPS git only** (SSH/raw TCP git is blocked on Vulcan compute nodes; `github.com` is allowlisted via squid proxy); shallow/sparse clones.
  - **Corpus never enters git:** ~6 GB OCR text staged once per participating cluster via **Globus** (or HF dataset once a write token exists); 1 TB raw PDFs stay on Vulcan project space.
  - **Cross-cluster reproducibility:** Every bundle records `env.json` (cluster, pinned CVMFS module versions / Apptainer digests, Slurm job ID, source PDF `sha256`, Aleph model + prompt version) and logs *all* attempts including failures.
  - **CI as the physics gate:** Repo-side validator verifies bundle completeness, convergence checks, and no secrets/large binaries before independent LLM reviewers grade the bundle.

---

## 6. Key Research Findings That Sharpened the Plan

1. **Two-channel Loop 1 is mandatory (measured on the full corpus):** Strict compute-limit keywords hit ~6,430 docs overall (6.7%), peaking in 1965–1975 (`"digital computer"` appears in 14.5% of 1965 docs vs only **2.6% of 1955 docs**). A keyword-only filter would erase the pre-1958 NACA diamond slice → pair Channel A (compute-limit keywords) with Channel B (equation/table-dense analytic work lacking experimental-apparatus language).
2. **Prior art validates "audit first":** PaperBench (21% agent vs 41.4% human), CORE-Bench (~20% Hard, environment setup is the #1 failure mode), AI Scientist reviewer drift, and A-Lab self-validation all show generation is cheap while independent executable verification is the real bottleneck. PaperQA2's contradiction-finder is the closest published precedent to finding "diamonds."
3. **Independent parallel reviewers, no shared discussion:** AgentReview showed discussion rounds cause herding and leniency. Use **Aleph** (Vulcan's Alliance-hosted OpenAI/Anthropic-compatible gateway, `https://inference.vulcan.alliancecan.ca/v1`) for Loop 1 triage and parallel adversarial review — zero commercial API cost, data stays inside the Alliance — with full LLM disclosure metadata and entailment checks on every cited number.
4. **Sensitivity & human gates:** Some NACA Research Memoranda carry declassified cover stamps (e.g., `NTRS-19630002632`); parse p=1 classification status in Scan 1, route ambiguous items to human review, and keep a **human gate** on all external pushes/publications.
5. **Prove on 5–10 papers first:** Re-run the 2 already-solved papers (`NTRS-19930092040`, `NTRS-19930082992`) as automated-gate regression tests, then run 3–8 new papers (starting with `NTRS-19930092073`) plus fail-closed negative tests (injected bad BC / non-converged run) before scaling or harvesting additional agencies (OSTI/NIST/DTIC).
