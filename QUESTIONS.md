# Research Revisited — Open Questions, Reconciled Contradictions & Suggestions

*Companion decision ledger to [`MASTER_PLAN.md`](./MASTER_PLAN.md) (December 2026). Every unresolved choice found across the design-chat archive ([`references/design-chats/`](./references/design-chats/README.md)), research notes ([`research/`](./research/RESEARCH.md), [`research/SLURM_AGENTIC_PRIOR_ART.md`](./research/SLURM_AGENTIC_PRIOR_ART.md)), review findings ([`research/REVIEW_FINDINGS.md`](./research/REVIEW_FINDINGS.md)), and dataset audit is collected here by priority with concrete options and recommended defaults.*

---

## Tier 1 — Blocking Decisions (Settle Before Phase 0/1 Code)

### Q1. Canonical Coordination Branch vs. Fork-and-Mirror Workflow
- **Context:** `.github/workflows/mirror-to-upstream.yml` currently fast-forward-mirrors a personal fork's `main` branch onto upstream `main` so web sessions can propagate edits. However, multi-site atomic claim-by-push leases (`state.json` + UUID `lease_token`) break if two writers push to *both* a fork and upstream `main` simultaneously.
- **Options:**
  - **A.** Keep a **staging coordination branch or private coordination repo** during Phases 0–2 where workers claim/push freely, and promote human-approved bundles to public `main` via PR (keeping fork mirroring only for manual doc edits).
  - **B.** Retire fork mirroring for operational commits and have all workers push leases directly to canonical upstream `main` using repo-scoped fine-grained PATs / deploy keys.
- **Recommended Default:** **Option A for Pilot Phases 0–2** (protects public `main` from messy trial runs and enforces the human gate naturally via PRs), transitioning to **Option B** in Phase 3 once the lease protocol is battle-tested.

### Q2. Source PDFs in Git (`pointer.json` + Page Crops vs. Full PDFs)
- **Context:** Earlier chat notes (`references/design-chats/05`) suggested storing `paper.pdf` inside `papers/<year>/<doc_id>/source/`, whereas GitHub caps files at 50 MiB warn / 100 MiB hard / 2 GB push, and copying thousands of scanned PDFs into Git will bloat clone sizes for every site.
- **Options:**
  - **A.** **Pointer + crops only:** Commit `source/pointer.json` (`doc_id`, `pdf_sha256`, public NTRS URL, `corpus_index_version`) plus rendered PNG crops of load-bearing equations/tables/figures. Sites fetch the full PDF on demand from a local mirror, Hugging Face archive, or NTRS and verify `pdf_sha256`.
  - **B.** Commit small PDFs (<5 MiB) directly and use pointers above 5 MiB.
- **Recommended Default:** **Option A.** Keeps the coordination repo tiny and fast for every site, avoids copyright/redistribution ambiguity for full scans, and stays fully hash-verified.

### Q3. AI Provider Terms of Service & Credential Policy for Unattended Loops
- **Context:** The pipeline uses multi-provider tokens (Claude, GLM, OpenAI, Google, donated pools) alongside local gateways like Aleph. Consumer coding subscriptions frequently restrict unattended headless/scheduled automation in their Terms of Service.
- **Options:**
  - **A.** Verify ToS per provider up front; allow subscription-backed CLI sessions strictly for **supervised interactive runs** (Phases 1–2), and require **API-billed / donated API keys or local gateways (Aleph / self-hosted vLLM)** for unattended scheduled ticks (Phase 3+).
  - **B.** Restrict unattended ticks strictly to local institutional gateways (Aleph) and self-hosted open models, reserving commercial APIs for manual escalation only.
- **Recommended Default:** **Option A.** Keeps the multi-provider cross-family guarantee (`reviewer.family != author.family`) clean, legal, and auditable.

### Q4. Institutional Attribution, Governance & Human-Gate Capacity
- **Context:** Outputs referencing university/institute/national-computing infrastructure carry reputational responsibility, and if Loop 2 produces `needs-human` PRs faster than reviewers can audit them, the human gate becomes a stalled backlog.
- **Options:**
  - **A.** Clarify formally whether this is an institutional Research Computing / institute project or an open-source research initiative acknowledging compute infrastructure; define a small named human-review roster and a max open `needs-human` queue cap (backpressure: pause new Loop 2 claims if >N PRs await human review).
  - **B.** Run purely as an open-source community repo with individual contributor sign-off on each PR.
- **Recommended Default:** **Option A** (explicit governance + `needs-human` queue backpressure cap, e.g., pause new claims when ≥10 PRs are pending review).

### Q5. Status of Earlier Planning Drafts Under `research/`
- **Context:** `research/MASTER_PLAN.md`, `research/NOTES.md`, `research/DESIGN_HISTORY.md`, `research/RESEARCH.md`, and `research/REVIEW_FINDINGS.md` remain in `research/`. Root [`MASTER_PLAN.md`](./MASTER_PLAN.md) now synthesizes and supersedes the earlier draft.
- **Options:**
  - **A.** Keep all five files in `research/` untouched as historical/appendix material (adding no breaking moves).
  - **B.** Add a brief 2-line "Superseded by root `MASTER_PLAN.md`" note at the top of `research/MASTER_PLAN.md` and `research/NOTES.md` while keeping `research/RESEARCH.md`, `research/REVIEW_FINDINGS.md`, and `research/SLURM_AGENTIC_PRIOR_ART.md` as active appendices.
- **Recommended Default:** **Option B** (zero broken links, clear reader navigation).

---

## Tier 2 — Near-Term Engineering Decisions (Settle During Phase 1–2 Pilot)

### Q6. Ephemeral RAGFlow Hosting, Network Reachability & Trigger Threshold
- **Context:** `MASTER_PLAN.md` adopts RAGFlow as an **optional, abstracted, ephemeral Loop 2 workbench** for long Contractor Reports (100–400 pp) and cross-paper citation chasing. Because RAGFlow requires a Docker Compose stack (Elasticsearch/Infinity, MySQL, MinIO, Redis), it cannot run on HPC login/compute nodes.
- **Options:**
  - **A.** Host RAGFlow on a persistent institutional/cloud VM reachable over HTTPS (via proxy allowlist where needed), triggered automatically only for papers >100 pages or explicit cross-paper citation lookups, and deleted on paper retirement.
  - **B.** Defer standing up the RAGFlow VM until a specific Phase 2 pilot paper demonstrably fails lightweight `pdftoppm` + Docling / PaddleOCR PP-StructureV3 grounding.
- **Recommended Default:** Build the `DocumentService` interface in Phase 1 with lightweight local grounding as default, and test **Option A** on ≥1 long Contractor Report (>100 pp) in Phase 2 to measure whether RAGFlow earns its operational footprint.

### Q7. Repair Strategy for the 55 Deferred OCR Docs & Legacy Unanchored Docs
- **Context:** Direct audit of the v1 OCR campaign found 55 documents with ≥3 logged shard failures despite `COMPLETE` markers, plus early `ocr_run.py` files (including `NTRS-19930092073`) with **zero** `<!-- p=N -->` physical page markers.
- **Options:**
  - **A.** Upstream-only repair: send structured repair requests (`doc_id`, physical pages, reason) to the OCR producer project and wait for `corpus_index.v2.jsonl`.
  - **B.** Upstream repair for systematic corpus health **plus** a local Loop 2 Intake fallback that runs page-level alignment or targeted re-OCR on a shortlisted unanchored paper (recording exact provenance in `env.json`).
- **Recommended Default:** **Option B.** Unblocks `NTRS-19930092073` and other high-value 1950–1953 NACA papers immediately without touching the upstream OCR campaign.

### Q8. Air-Gapped National HPC Compute Nodes (No Outbound Internet)
- **Context:** Some HPC clusters allow HTTPS from compute nodes through a site proxy (blocking SSH/raw TCP), while most national clusters block outbound internet from compute nodes entirely.
- **Options:**
  - **A.** Follow the **DataLad Slurm** pattern (`arXiv:2505.06558`): keep Git completely out of compute jobs so solvers only write to shared scratch/project storage, and run a lightweight outbound push-relay on an allowed edge/login/VM host.
  - **B.** Adopt **Academy / Globus Compute** as the standardized outbound-only site transport adapter for air-gapped national clusters.
- **Recommended Default:** **Option A immediately** (zero extra infrastructure, prevents Lustre Git races on *all* clusters) and add **Option B (Globus Compute)** in Phase 3 for fully air-gapped national sites.

### Q9. Self-Chaining `sbatch --begin` Policy on External Clusters
- **Context:** Cron and `scrontab` are disabled on several target clusters, so self-chaining `sbatch --begin=now+<spacing>` tick jobs provide the heartbeat — but shared cluster admins may require explicit approval before running indefinite self-chaining loops.
- **Options:**
  - **A.** Require an explicit `self_chaining_approved: true|false` flag in `sites/<site>.yaml`; where `false`, trigger ticks manually or from an external controller (cloud VM / workstation timer).
  - **B.** Use an external cloud scheduler to dispatch jobs everywhere.
- **Recommended Default:** **Option A.** Respects site policies cleanly while keeping self-chaining available on clusters you control.

### Q10. Structural FEA Container Strategy (CVMFS Gap)
- **Context:** `module spider` confirmed CVMFS provides `su2/8.4.0`, `openfoam/v2406`, `gmsh/4.13.1`, `paraview/5.13.1`, and `scipy-stack`, but **no native FEniCS, CalculiX, or Elmer**.
- **Options:**
  - **A.** Pure Python FEM (`scikit-fem`) for 1D/2D structural cases first, plus a small curated set of immutable, digest-pinned **Apptainer `.sif` images** (FEniCSx, CalculiX) mirrored via GHCR/Globus for 3D structural mechanics (e.g., Skylab `NTRS-19720017272`).
  - **B.** Build custom native modules on each cluster.
- **Recommended Default:** **Option A.** Portable across every Slurm cluster, cloud VM, and workstation with exact reproducibility via container digest in `env.json`.

### Q11. Automated `p=1` Declassification & Redistribution-Rights Gate
- **Context:** Sampled NACA Research Memoranda carry historical classification/declassification stamps (e.g., `NTRS-19630002632`), and some Contractor Reports may carry third-party copyright or distribution notices.
- **Options:**
  - **A.** Strict allowlist on `p=1` metadata/text: unambiguous public/unclassified/cleanly-declassified US government works proceed; any ambiguous marking gets tagged `sensitivity: review-required`, blocked from external commercial AI APIs and public repo pushes until human sign-off.
  - **B.** Treat everything returned by the public NTRS API as public by default.
- **Recommended Default:** **Option A.** Low engineering cost and avoids preventable institutional/policy mistakes.

### Q12. Adopting Open-Source Agent/Git Tooling (`gh-aw`, `clio-kit`, `rcac-mcp`, DataLad SQLite)
- **Context:** Our 2025–2026 prior-art sweep ([`research/SLURM_AGENTIC_PRIOR_ART.md`](./research/SLURM_AGENTIC_PRIOR_ART.md)) found four mature open-source tools solving pieces we would otherwise build from scratch:
  - **`gh-aw` (GA Oct 2026, MIT):** Read-only sandboxed Markdown GitHub Actions with `safe-outputs` and `gh aw forecast`.
  - **DataLad Slurm (`arXiv:2505.06558`):** SQLite `schedule` → pure compute job → `finish` Git commit pattern.
  - **IOWarp `clio-kit` & Purdue `rcac-mcp`:** Open-source MCP servers for Slurm, Lmod, HDF5, ParaView.
  - **KalarisLabs `hpc-slurm` (MIT):** `make_sbatch.py` + `parse_sacct.py` OOM/timeout diagnostics.
- **Options:**
  - **A.** Adopt `gh-aw` for Pool Boy / weekly Digests; reuse `hpc-slurm` / `clio-kit` / `rcac-mcp` selectively in Phase 1–2 interactive supervision; implement the minimal DataLad `schedule`/`finish` SQLite pattern cleanly in our own ~200-line Python worker shell without pulling heavy dependencies.
  - **B.** Build everything custom from scratch in Python with zero external tool adoption.
- **Recommended Default:** **Option A.** Steals the battle-tested patterns while keeping our core worker shell small and dependency-light.

---

## Tier 3 — Scientific & Verification Calibration Decisions (Before Unattended Scaling)

### Q13. Vintage Numeric Gold Set (~200 Cells + ~30 Curves) Ownership & Pass Threshold
- **Context:** No published benchmark evaluates numeric exact-match on 1950s typewriter technical tables and hand-drawn wind-tunnel plots.
- **Recommended Default:** Sample across the 10 curated example papers + 13 NACA queue, hand-label ~200 cells and ~30 curves during Phase 2, require **≥98% numeric exact-match** on auto-accepted high-confidence fields (routing lower-confidence or disagreeing fields to visual/human adjudication), and publish the gold set itself as a citable open benchmark.

### Q14. 2-Grid vs. 3-Grid Convergence Policy for Expensive 3D CFD/FEA
- **Context:** Observed-order GCI mathematically requires **≥3 systematically refined meshes** (`research/REVIEW_FINDINGS.md`), which increases 3D mesh compute cost sharply (~8–16× per halving).
- **Recommended Default:** Mandate ≥3 levels for all 1D/2D/analytic/moderate-cost solves; allow 2-level grid sensitivity **only** when `card.md` pre-registers the compute-budget rationale, R3 approves it, and the report explicitly labels formal convergence order as *assumed*.

### Q15. Figure-Only Papers & Human Plot-Digitization Policy
- **Context:** Many 1950s–1970s reports (such as Lessen 1950 Fig. 3) publish key results only as hand-drawn curves without tables; fully automated digitization of vintage log-axis plots is unreliable.
- **Recommended Default:** Support two explicit paths declared in `card.md`: (1) **human-calibrated WebPlotDigitizer** (DePlot first pass) when numeric curve values are load-bearing baselines, or (2) an explicitly scoped **qualitative / topological replication** when no digitized target exists (never silently reported as a numeric baseline pass).

### Q16. R2–R6 Retry Caps & Rubber-Stamp Detection Thresholds
- **Context:** Unchecked LLM reviewers tend toward leniency and rubber-stamping; unbounded debug loops burn cluster allocation and API tokens.
- **Recommended Default:** Cap at `max_attempts = 3` solver build/run cycles per paper, max **1 bounce-back** per review gate (second failure escalates to `needs-human`), and trigger an automatic prompt/model audit in R7 if any reviewer stage exceeds a **95% unconditional pass rate** over ≥15 papers.

### Q17. Extending `templates/` and `templates/check_paper.py` to the 6+1 Taxonomy
- **Context:** `templates/` currently contains two full manuscript templates (`AEROSPACE_PAPER_TEMPLATE.md`, `COMPUTE_PAPER_TEMPLATE.md`) and `check_paper.py` (which detects kind by filename prefix), but does not yet include templates for `Failed replication [¬Re]`, `Assessment record`, `card.md`, `seed.md`, or `Digest`, nor standardized provenance YAML frontmatter.
- **Recommended Default:** Keep both existing templates backward-compatible with optional provenance YAML frontmatter, add lightweight templates (`CARD_TEMPLATE.md`, `SEED_TEMPLATE.md`, `FAILED_REPLICATION_TEMPLATE.md`, `ASSESSMENT_RECORD_TEMPLATE.md`, `DIGEST_TEMPLATE.md`), and extend `check_paper.py` to validate all of them in `ci-gate.yml`.

---

## Tier 4 — Future-Horizon / Deferred Decisions (Phase 4+)

### Q18. Post-1980 Era Cutoff & Additional Federal Corpora (OSTI / NIST / DTIC)
- **Context:** Current harvest is 100% NASA NTRS 1950–1980 (96,321 docs); `harvest_osti.py` exists but has 0 rows harvested, and extending NTRS to 2000 was previously floated.
- **Recommended Default:** Freeze at **NTRS 1950–1980** until ≥25 papers complete end-to-end and cost-per-defensible-claim metrics prove the pipeline; revisit post-1980 and OSTI/NIST/DTIC only in Phase 4.

### Q19. External Archival & Journal Publishing (Zenodo, ReScience C, MLRC, arXiv)
- **Recommended Default:** GitHub + `github.io` during Phases 1–3; human-triggered Zenodo DOIs and selective submissions to ReScience C / NeurIPS MLRC / domain venues in Phase 4; **never** automate arXiv submission (strict ban risk for unchecked LLM errors).

### Q20. Push-Contention Scaling Threshold (DataLad Branches + Octopus Merge)
- **Recommended Default:** Keep simple main-branch one-writer-per-file until sustained push rate approaches ~3 pushes/min across participating sites; adopt DataLad per-job branches + octopus merge only when measured contention warrants it.

### Q21. Cross-Paper Citation Index Without RAGFlow
- **Context:** Modern reference parsers like GROBID assume DOIs, whereas 1950–1980 reports cite NACA/NASA report numbers (`NACA TN 1234`, `NASA CR-2578`).
- **Recommended Default:** Build a tiny deterministic regex lookup table mapping `(agency_series, report_number) -> doc_id` from the 96k corpus index titles/headers during Phase 1 so basic cross-paper lookup works even on sites without RAGFlow.

### Q22. Naming Consistency (`research-revisited` vs. `reanalyse` / `Re:`)
- **Recommended Default:** Repository and public site = **Research Revisited**; Python worker package/CLI = `reanalyse`; report titles = `Re: <Agency Series ID> — <Short Title>`.

---

## 5. Contradictions Found Across Existing Docs (Reconciled in `MASTER_PLAN.md`)

These conflicts existed across `references/design-chats/`, `research/`, `PROCESS.md`, and `examples/README.md`. All have been resolved in [`MASTER_PLAN.md`](./MASTER_PLAN.md) — flag any resolution you want changed:

| # | Conflict Found | Earlier Sources | Resolution in `MASTER_PLAN.md` |
|---|---|---|---|
| C1 | **RAGFlow required vs. deferred** | `research/NOTES.md` required RAGFlow in the pilot; `research/RESEARCH.md` deferred it; `design-chats/03–05` made it an ephemeral per-paper workbench | **Hybrid ephemeral workbench** behind `DocumentService` (skipped in Loop 1, optional for >100 pp reports in Loop 2, never numeric authority) |
| C2 | **"Peer Review" vs. "Reanalysis"** | `research/MASTER_PLAN.md` framed the project as "AI Computational Peer Review"; `design-chats/06` rejected that framing externally | **Computational Reanalysis / Replication** externally; internal multi-model review gates (`R1`–`R7`) apply to our own outputs |
| C3 | **Novelty filter vs. computability-first** | Early `README.md` / notes emphasized novel "diamonds"; `design-chats/05` dropped novelty as a filter | **Computability-first** — replicating valid "boring" hypotheses (`[Re]`) is first-class science |
| C4 | **OCR Markdown as sole authority vs. scan authority** | `research/MASTER_PLAN.md` called GLM-OCR Markdown the sole textual authority; `research/REVIEW_FINDINGS.md` showed OCR silently corrupts signs/exponents | **Two-track split:** GLM-OCR MD is the search transcript (never overwritten by DeepDoc); rendered PDF crops + extraction gate are numeric authority |
| C5 | **SSH git vs. HTTPS-only git** | `PROCESS.md` pushed via SSH alias (login node); `research/RESEARCH.md` showed compute nodes block SSH/raw TCP | **Per-site transport adapter** (`direct-https`, `https-proxy`, `push-relay`, `globus-compute`) + no Git inside Slurm compute jobs |
| C6 | **Native FEniCS assumed vs. absent on CVMFS** | `PROCESS.md` listed FEniCS as an available solver; `module spider` showed no native FEniCS/CalculiX/Elmer | **Pure Python FEM (`scikit-fem`) + digest-pinned Apptainer `.sif`** for 3D structural FEA |
| C7 | **2-level GCI vs. ≥3-level observed-order GCI** | `research/MASTER_PLAN.md` called for "2-level refinement with reported GCI"; `research/REVIEW_FINDINGS.md` noted 2 grids cannot measure observed order | **≥3 grids for observed-order GCI**; 2-grid sensitivity permitted only when pre-registered and labeled *assumed order* |
| C8 | **Paper-level vs. claim-level verdicts** | `research/MASTER_PLAN.md` used one 4-way verdict per paper; `design-chats/06` used 6+1 output types; `REVIEW_FINDINGS.md` noted mixed verdicts per paper | **Two-level model:** per-claim 4-way verdicts array + deterministic paper-level 6+1 output type |
| C9 | **Directory layout & queue numbering drift** | `PROCESS.md` (`sbatch/`, `logs/`), `design-chats/07` (`slurm/`), `research/MASTER_PLAN.md` (`work/` + `claims/`), and `examples/README.md` numbering mismatches (e.g., `NTRS-19930092073` duplicated and misnumbered) | Standardized on year-sharded `papers/<year>/<doc_id>/` with portable `jobs/` folder and single `state.json` + UUID `lease_token` |

---

## 6. Top Concrete Build-Next Suggestions

1. **Build `corpus_index.v1.jsonl` first (read-only).** A single clean audit pass over the 96,321 manifest rows and OCR files immediately quantifies the 55 ≥3-failure docs, legacy markerless `ocr_run.py` files, and actual page-level coverage — turning assumptions into pinned facts.
2. **Stand up `schemas/` + `ci-gate.yml` before writing any autonomous agent code.** Defining JSON Schemas (`state.json`, `env.json`, `inputs.json`, `site.yaml`, `models.yaml`) and wiring `templates/check_paper.py` + PII/size guards into GitHub Actions makes every site's worker honest from day one.
3. **Turn three real papers into automated Phase 1 regression fixtures immediately:**
   - `NTRS-19930092073` (0 page markers) → **negative test** proving unanchored numeric citations are rejected.
   - `NTRS-19930092040` (Lessen 1950) & `NTRS-19930082992` (Pekeris 1951) → **regression fixtures** preserving topological-only Fig. 3 and Eq. 9 discrepancy.
   - `NTRS-19680027714` (Hansen 1968 radiative transfer, 24 pages, 24 clean `<!-- p=N -->` markers) → **first positive end-to-end physics pilot**.
4. **Ship a single `bin/bootstrap-workspace.sh` for the Two-Zone Workspace.** Lets any collaborator spin up Zone 1 (`secrets/`, `config/site.local.yaml`, `orphans/`, `scratch/`) + Zone 2 (`repo/research-revisited/`) identically on Slurm clusters, cloud VMs, or laptops in two minutes.
5. **Keep an `Unverifiable` reason-code leaderboard from Paper #1.** Tracking *why* papers fail (`ocr-illegible`, `missing-geometry`, `no-baseline-target`, `missing-BC`, `environment-failure`) tells you with hard data whether investing next in OCR repair, plot digitization, RAGFlow, or FEA containers unlocks the highest scientific yield.
6. **Publish early meta-science artifacts.** The ~200-cell + 30-curve vintage numeric gold set and the first 1950s Loop 1 funnel/audit digest are independently valuable, citable outputs even before scaling to thousands of papers.
