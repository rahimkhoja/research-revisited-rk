# Slurm & Multi-Cluster Autonomous Research — Prior Art & Patterns to Steal (2025–2026)

*Background research note compiled December 2026 to inform the unified [`MASTER_PLAN.md`](../MASTER_PLAN.md) and [`QUESTIONS.md`](../QUESTIONS.md). Complements [`RESEARCH.md`](./RESEARCH.md) (autonomous science agents, document intelligence, V&V) and [`07-2026-12-24-github-coordination-and-prior-art.md`](../references/design-chats/07-2026-12-24-github-coordination-and-prior-art.md) (GitHub coordination patterns).*

---

## 1. Slurm-Native & Multi-Cluster Agent Execution Frameworks

| System | Source / Year | Core Architecture | What to Steal | What to Avoid / Caveats |
|---|---|---|---|---|
| **RASER** | arXiv, Sep 2026 | User-space framework for long-horizon LLM agent workflows on production Slurm without modifying cluster software. Uses *agentic job arrays* with work stealing over shared filesystem queues, application-level state checkpointing paired with Slurm `--requeue`, and Apptainer container sandboxing (~39% makespan reduction vs. static partitioning). | **Checkpoint + Slurm `--requeue`** for long CFD/solver jobs so walltime limits and preemptions never lose work; Apptainer sandboxing for non-CVMFS solvers. | Avoid shared-filesystem queue polling across multiple sites; our cross-site bus is GitHub, not a single Lustre filesystem. |
| **ParslBox** | Argonne National Laboratory (SC26, Nov 2026) | Lightweight execution layer for AI agents orchestrating adaptive multi-stage scientific workflows across heterogeneous HPC systems. Maintains a local job DB with fine-grained CPU/GPU resource management and CLI, Python, and **MCP** interfaces (tested up to 2,000 nodes / 24,000 workers on LAMMPS/MACE and VASP). | **Local job DB + typed MCP/CLI execution layer** separating agent reasoning from fine-grained scheduler mechanics. | Overkill for Phase 1 single-paper runs; keep our site scheduler adapter thin enough to plug in ParslBox later if ensemble sweeps grow large. |
| **Academy** | Argonne / Univ. of Chicago / NVIDIA (SC25–2026) | Python middleware for deploying stateful, cooperative multi-agent systems across heterogeneous scientific cyberinfrastructure (HPC clusters, cloud, experimental facilities, federated data). Integrates **Globus Compute** for remote HPC endpoints and **Parsl** (`ParslPoolExecutor` + Slurm executors) for cluster jobs. | **Globus Compute + Parsl federation pattern** as the clean outbound-only transport adapter for national HPC clusters whose compute nodes lack internet access. | Do not require Academy/Globus as a baseline dependency for sites that already have HTTPS egress; adopt it as a pluggable site transport adapter. |
| **HPC-AutoResearch** | CEUR-WS, Aug 2026 | Autonomous compiled-code HPC research system introducing a **5-stage Split-Phase execution model** (planning, environment setup, coding, compilation, execution) with iterative repair inside rootless Singularity/Apptainer containers and **compressed cross-phase memory**. Benchmarked with Claude Code, Codex CLI, and Gemini CLI. | **Split-phase compressed handoffs** (`intake.md` → `card.md` → `RESULTS.md` → `env.json`) so agent context does not bloat across compile/Slurm debugging iterations. | Single-cluster scope; does not solve cross-site claim coordination or independent multi-family review. |
| **ASCEND** | arXiv, Sep 2026 | *Autonomous Scientific Computing Engine and Novel Discovery*: agent-runtime-agnostic controller (Claude Code, OpenAI Codex) running on a researcher's machine and connecting to Slurm clusters and GPU workstations over multiplexed authenticated connections. Validates site-specific execution policies locally and performs closed-loop submit/diagnose/repair/resubmit. | **Pre-submission site-policy validator** checking partition/QOS/time/memory/module rules before `sbatch`, and runtime-agnostic agent adapters. | Relies on a researcher's local machine staying online; for unattended multi-site loops, pair with self-chaining cluster ticks or cloud dispatchers. |
| **VibeCodeHPC** | Nagoya University (arXiv, Feb 2026) | Multi-agent LLM framework on Claude Code for autonomous HPC performance tuning, splitting responsibilities into Project Manager, System Engineer, Programmer, and Continuous Deliverer roles. | Clean **role separation** between environment/system plumbing (`env.json`, `jobs/`) and numerical solver programming (`sim/`). | Avoid proliferation of chatty sub-agents sharing one context; keep deterministic shell transitions between isolated agent calls. |
| **Anthropic Long-Running Claude for Scientific Computing** | Anthropic engineering guide, Mar 2026 | Pattern for running Claude Code on a Slurm cluster to build a differentiable cosmological Boltzmann solver using a **progress file**, **automated test oracle**, Git coordination, and iterative execution loops. | **Progress-file + test-oracle loop** — every build/run iteration verifies against a fixed executable oracle rather than trusting prose summaries. | Needs explicit walltime/submission caps and independent cross-family review to prevent self-confirming drift. |
| **Toward Agentic HPC** | Junqi Yin & Jesse Hines, Jun 2026 | LangGraph-based LLM agents automating scientific loops (high-entropy alloys, AI weather modeling) on Frontier using persistent Kubernetes LLM serving, scheduler-aware Slurm submission, failure recovery, and MCP. | **Decoupled persistent LLM serving + scheduler-aware Slurm execution** (mirrors our Aleph + multi-provider model routing split). | Frontier-scale K8s stack is facility-specific; our site adapter keeps inference completely decoupled from Slurm execution. |
| **Parsl + LangGraph Tool/Ensemble Nodes** | Heng Ma et al., ANL/UChicago (`arXiv:2502.12280`, 2025) | Bridges agent tool calls to HPC via two patterns: a *Parsl Tool Node* (concurrent single calls) and *Parsl Ensemble Functions* (bundling parameter sweeps into supercomputer jobs). | **Ensemble bundling** — pack parameter sweeps (e.g., sweptback wing Mach × angle arrays) into bounded Slurm arrays rather than flooding the scheduler with one job per point. | Keep ensemble sizing explicitly capped per paper ticket. |
| **AutoDev** | Preprint, Apr 2026 | Proposed discover → claim → validate → submit → collect → verify Slurm lifecycle with 4-stage pre-submission smoke testing and single-ownership locking. | **4-stage pre-submission smoke test** idea (syntax, env/modules, tiny 1-step test, resource check). | **Do not copy locking:** peer-review critiques flagged node-local `/tmp/` locking (broken on multi-login-node HPC) and citation reliability issues. Always lock in shared durable state (GitHub atomic push + UUID `lease_token`). |

---

## 2. HPC Citizenship & Operational Warnings (Critical)

- **Harvard FASRC Empirical Cluster Study (`arXiv:2609.38723`, Sep 2026):**
  - Monitoring of Harvard's FASRC cluster showed that the **19.5%** of users running coding agents (Claude Code, Codex, Cursor, Copilot) generated **55.8% of all Slurm job submissions**, **29.1% of CPU core-hours**, and **42.7% of GPU-hours**, issuing cluster commands at **20.8× the human rate**.
  - Several national/regional facilities (e.g., UK's Isambard) explicitly **ban running coding agents directly on login nodes**, requiring local/off-login execution or compute-node offload.
- **Concrete rules to steal for `MASTER_PLAN.md`:**
  1. **Zero heavy agent/Python loops on login nodes.** Heavy work always runs inside Slurm jobs or off-cluster controllers.
  2. **Hard per-tick and per-paper submission rate limits** (e.g., max N `sbatch` submissions per tick, max M retries per paper, mandatory pre-submission `py_compile` + policy lint so broken scripts never hit the scheduler).
  3. **Bundle parameter sweeps into Slurm job arrays** (with `%concurrency` throttles) instead of submitting dozens of tiny individual jobs.
  4. **Record site admin approval** (`self_chaining_approved: true|false`) in `sites/<site>.yaml` before enabling unattended `sbatch --begin` ticks on shared clusters.

---

## 3. Git-Backed Execution, Provenance & GitHub Automation

### DataLad Slurm Extension (`arXiv:2505.06558`, Knüpfer et al., 2025)
- **Problem solved:** Running Git or DataLad commands *inside* Slurm compute jobs causes concurrent Git lock races, packfile corruption, and severe parallel-filesystem I/O contention.
- **Mechanism:** Splits lifecycle into three cleanly separated commands:
  1. `datalad slurm-schedule`: tracks submitted jobs and protects declared output paths in a local SQLite database.
  2. **Unmodified Slurm compute jobs** execute pure scientific code writing to declared output directories — **zero Git commands inside compute jobs**.
  3. `datalad slurm-finish`: polls completed jobs, validates outputs, and commits results with structured provenance records (`[DATALAD SLURM RUN]`) to Git.
- **Why this is huge for `research-revisited`:**
  - Eliminates concurrent Git contention on Lustre/GPFS.
  - **Directly mitigates air-gapped compute nodes:** compute jobs only need to write outputs to shared scratch/project storage; only the lightweight coordinator/finish step needs GitHub network access!
  - If main-branch push contention ever exceeds GitHub's ~6 pushes/min ceiling across many sites, DataLad's `--branches` + `--octopus` merge pattern provides a proven scale-out path.

### GitHub Agentic Workflows (`gh-aw`, GA Oct 28, 2026 — MIT, `github/gh-aw`)
- **What it is:** Developed by GitHub Next, Microsoft Research, and Azure Core Upstream. Workflows are authored as Markdown files with YAML frontmatter in `.github/workflows/` and compiled via `gh aw compile` into deterministic `.lock.yml` GitHub Actions workflows. Supports Claude Code, Codex, Copilot CLI, and Gemini.
- **Security & control model:**
  - Runs **read-only and sandboxed by default**.
  - Repository mutations (opening issues, commenting on PRs, updating dashboards) happen *only* through validated, scoped **`safe-outputs`** jobs — the agent cannot arbitrarily rewrite `main`.
  - Includes built-in cost forecasting (`gh aw forecast`).
- **What to steal:**
  - Use `gh-aw` (or its exact read-only + `safe-outputs` pattern) strictly for **GitHub-side repo maintenance**: the scheduled **"Pool Boy" janitor** (flagging expired leases and silent sites via Issues), weekly **meta-science Digest** drafting, and PR triage summaries.
  - **Never** use GitHub Actions self-hosted runners on national/shared HPC clusters attached to a public repo; keep cluster work strictly on the outbound pull model.

---

## 4. Reusable Slurm / HPC Agent Tooling (MCP Servers & Skills)

Rather than building every Slurm wrapper from scratch, three open-source toolkits directly match our needs:

| Tool / Project | License / Scope | Capabilities Worth Reusing |
|---|---|---|
| **IOWarp CLIO Kit (`clio-kit`)** | Open-source MCP server marketplace | Modular scientific MCP servers for **Slurm**, **Lmod**, **Spack**, **HDF5**, **ADIOS**, **Parquet**, and **ParaView** — works with Claude Code, Codex, Cursor, and VS Code. Directly relevant to our CVMFS/Lmod discovery and ParaView post-processing stages. |
| **Purdue RCAC MCP (`PurdueRCAC/rcac-mcp`)** | Open-source local stdio MCP | Connects over a user's existing SSH config (no extra credentials) to expose `sbatch`, `squeue`, `scancel`, `sacct`, `sinfo`, `scontrol`, disk quota checks, and file operations. Clean pattern for remote workstation-to-HPC supervision during Phase 1–2. |
| **KalarisLabs `hpc-slurm` skill** | MIT (Dec 2026) | Lightweight helper scripts (`make_sbatch.py`, `parse_sacct.py`) that validate generated Slurm/array scripts against cluster partition limits and automatically parse `sacct` logs to diagnose `TIMEOUT` and `OUT_OF_MEMORY` failures. |

---

## 5. Empirical Replication Realism (2025–2026)

- **PNAS Randomized Replication Experiment (288 researchers, 103 teams):** Compared human-only, AI-assisted, and autonomous AI-led teams reproducing quantitative social science papers:
  - **Human-only:** 94% reproduction rate (and caught significantly more major coding errors).
  - **AI-assisted:** 91% reproduction rate.
  - **Autonomous AI-led:** **37%** reproduction rate.
  - *Implication:* Autonomous agents excel at cheap, scalable **first-pass screening and candidate execution**, but **deterministic programmatic physics gates + independent cross-family verification + human review gates** are essential to reach publication-grade reliability.
- **ReScience C (Vol. 10 in 2025, Vol. 11 in 2026) & NeurIPS MLRC 2026:**
  - ReScience C remains the gold-standard GitHub-hosted open-access venue for `[Re]` / `[¬Re]` computational replications.
  - The ML Reproducibility Challenge became an official **NeurIPS 2026 track** explicitly inviting work on *"AI-assisted reproducibility, including studies that use or critically evaluate automated approaches to replicating research papers"* — validating that our **funnel metrics, negative results, and gold-set evaluations** are themselves publishable meta-science.

---

## 6. Consolidated "Steal vs. Avoid" Decision Matrix

| Pattern | Source | Disposition in `MASTER_PLAN.md` |
|---|---|---|
| Keep Git **out** of Slurm compute jobs (`schedule` → run → `finish` commit) | DataLad Slurm (`arXiv:2505.06558`) | **STEAL (Core)** — avoids Lustre Git races and simplifies air-gapped compute nodes |
| Checkpoint solver state + Slurm `--requeue` for long jobs | RASER (Sep 2026) | **STEAL (Core)** — protects multi-hour CFD/FEA runs from preemption/walltime |
| Split-phase compressed context handoffs (`intake.md` → `card.md` → `RESULTS.md`) | HPC-AutoResearch (Aug 2026) | **STEAL (Core)** — prevents context bloat and drift across Loop 2 stages |
| Pre-submission policy/syntax/resource validator + `sacct` auto-diagnostics | ASCEND, `hpc-slurm`, AutoDev | **STEAL (Core)** — prevents broken scripts from hammering Slurm queues |
| Hard submission rate caps + no agent compute on login nodes | Harvard FASRC (`arXiv:2609.38723`) | **STEAL (Core)** — required for responsible multi-site HPC citizenship |
| Read-only + `safe-outputs` GitHub Actions for janitor & Digests | `gh-aw` (GA Oct 2026) | **STEAL (Phase 2–3)** — clean security model for Pool Boy and reporting |
| Globus Compute / Academy outbound transport adapter | Academy / Globus Labs | **STEAL (Phase 3 Fallback)** — clean bridge for air-gapped national HPC clusters |
| Modular MCP wrappers for Slurm/Lmod/ParaView | `clio-kit`, `rcac-mcp` | **EVALUATE (Phase 1–2)** — reuse for interactive/supervised pilot tooling |
| Human gate + programmatic verifier (never trust autonomous prose alone) | PNAS RCT (37% vs. 91–94%) | **STEAL (Core Invariant)** — validates Physics-Before-Prose + human PR gate |
| Node-local `/tmp/` lockfiles | AutoDev critique | **AVOID** — breaks across multi-login-node clusters; use Git atomic push + UUID `lease_token` |
| Self-hosted GitHub Actions runners on shared HPC attached to public repo | Facility security consensus | **AVOID** — severe supply-chain/execution risk; use pull-based workers only |
