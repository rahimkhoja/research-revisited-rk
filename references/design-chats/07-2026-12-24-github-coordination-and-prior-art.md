# 07 — GitHub as the coordinator: prior art, plugins, and the github.io site

- **Date:** 2026-12-24 to 2026-12-25
- **Topic:** How others coordinate many workers through a git repo (Concourse pool resource, git-push mutexes, DataLad FAIRly big, signac/row), GitHub's repository limits, the seeder/worker state model, the GitHub Pages site, and a survey of similar systems and "GitHub plugins": GitHub Agentic Workflows (gh-aw) and its WorkQueueOps pattern, GitHub Next Autoloop, FireWorks, Balsam, Globus Compute, GitHub Actions self-hosted runners on Slurm, Jacamar CI, and AI-research repos.
- **Source:** claude.ai chat, exported and sanitized (tool calls summarized; inline citations converted to a source list at the end).

---

### User

what i want you to do is search for github + workers, like how i want to do it with a state file in the repo and working dirs, so many sites, of hpc cam us ethe repo as a source, you know we have the seeder task that adds potential papers to the repo , with what it things we can help with , repltation , revisit . , anourher will pick up the work ,, and do stuff, piut it back , with finshed, mark it as fixnshed, or working or what evrry.. be kewl to also think about a github.io thing that will eventually predent the work ..

### Assistant

> _[tools: WebSearch ×7 — DataLad FAIRly big / per-job branches; signac and row; git repo as distributed job queue; GitHub repository limits; GitHub Pages deploy from data files; MyST / Jupyter Book; Concourse pool resource]_

Your design matches several systems that already work. Here's what I found, then the design adjusted to fit them.

## Prior art

**State as directory location (Concourse's pool resource).** A plain git repo holds the locks: each pool has `claimed/` and `unclaimed/` folders, and a lock is just a file in one of them. Acquiring a lock moves a randomly chosen lock file from `unclaimed/` to `claimed/`, retrying until one is free; releasing moves it back. It needed a janitor too: "Pool Boy" watches the pools and resets any lock it decides is stale back to unclaimed. That's the same job as our lease-steal rule.

**Push as the lock.** Several GitHub Action mutexes rely on the same trick: git provides the test-and-set itself, because a push only succeeds as a fast-forward of what's already on the remote. That's claim-by-push, used in production.

**The HPC version: DataLad's FAIRly big workflow.** Tested on 42k datasets, supports both HTCondor and Slurm, sets up every dataset location independently. Each compute job gets its own ephemeral workspace, and results are consolidated afterwards. A 2025 Slurm extension goes further: `datalad slurm-finish --branches` commits each job's results to its own branch, and `--octopus` then merges all those branches at once.

**Directories as the job database (signac and row).** In signac, the workspace has one directory per job holding JSON files with its state point and job document. Its successor, row, runs actions over groups of workspace directories, submits them to the cluster scheduler, and ships configurations for many national and university HPC systems. It could serve as the worker's local engine at each site.

**GitHub's limits** shape the design: no more than about 6 pushes per minute to a repository is recommended; keep directories under ~3,000 entries; keep generated files in object storage rather than git; pushes are capped at 2 GB; files over 50 MiB trigger a warning (100 MiB is the hard limit).

## What that means for our design

1. **Keep main-only with one writer per file.** At 6 pushes per minute, 20 sites ticking hourly with about 3 pushes per tick averages roughly one push a minute. DataLad's per-job branches plus an octopus merge is the fallback if contention ever becomes real.
2. **Shard paper folders by year** (`papers/1952/NTRS-…/`). NTRS has 800–900 docs a year — under the 3,000-entries guidance — and the year is the seeder's claim unit.
3. **Keep state in `state.json`, not in which folder a paper sits in.** Moving a folder would change its Pages URL. A fixed path with a `status` field keeps links stable.
4. **Big outputs stay at the site that made them.** Git gets a pointer and a sha256. Anything over ~50MB goes to project storage, Hugging Face, or a GitHub Release.
5. **Run a janitor Action** (our Pool Boy): scheduled, read-only, flags expired leases and quiet sites by opening issues. It never takes work away itself; another site does that by following the lease rules.

## Repo layout

```
research-revisited/
  sites/<site>.yaml            profile: tick spacing, capacity, QOS, reachability
  sites/<site>.status.json     written only by that site: last_tick, active leases
  seed/<year>.json             seeder's claim on a year (lease)
  papers/<year>/<doc_id>/
    state.json                 status, kind, owner, lease, attempts, history
    seed.md                    why the seeder picked it + what we think we can do
    card.md  sim/  slurm/  results/  review/  report.md
  templates/                   card, report types, provenance header/footer
  site/                        Pages source (MyST/Jupyter Book config, theme)
  .github/workflows/           janitor, pages build, lint
```

## The two roles

**Seeder.** Claims a year, walks the OCR, and for each paper that looks doable writes `seed.md` and a `state.json` with:
- `status: candidate`
- `kind`: one of `replication`, `revisit` (extend or re-ask), `completion` (the deferred calculation), or `explore`
- a short "what we think we can help with", with quotes from the paper

Rejects go to `seed/<year>.rejects.jsonl` so they're never rescanned.

**Worker.** Claims a candidate by pushing a lease, then moves it along:

```
candidate → claimed → working → (review loops) → needs-human | finished
                         ↘ blocked (reason)       ↘ abandoned (reason)
```

`finished` always carries an outcome type: Re, ¬Re, completion, discrepancy, exploration, or assessment. `needs-human` is the gate for discrepancy, completion and exploration. Every transition appends to `history` in `state.json`: who, when, the commit, the job IDs.

## The github.io site

Build it with an Action on every push to `main`, using the official Pages deploy actions (no `gh-pages` branch needed).

**Generator: MyST / Jupyter Book 2.** Built for scientific communication — cross-references, citations, LaTeX, PDF export. Our `report.md` files would render nearly as-is.

**Pages:**
- **Front page:** counts by status, outcome type and site, plus the latest finished papers.
- **One page per paper:** the original's NTRS link, the seeder's reason, the card, figures next to the paper's own, the report, provenance (models, commits, job IDs).
- **Feeds** per outcome type. "Discrepancies" only shows papers past the human gate.
- **A site board:** which clusters are alive and what each is working on, from `sites/*.status.json`.

The site is generated from files that already exist, so the pipeline needs nothing extra to publish. In-progress papers show as status only.

---

### User

there must be others doing the same kinda thingm, or even a github plugin , researcj simmilar systems

### Assistant

> _[tools: WebSearch ×7 — Globus Compute; Balsam; GitHub Actions self-hosted runners on Slurm; IssueOps; FireWorks; AI research agents on GitHub; Jacamar CI. WebFetch ×4 — GitHub Next Autoloop; gh-aw IssueOps page; gh-aw WorkQueueOps page; alphaXiv OpenResearch]_

Nobody has published this exact combination — multi-site HPC, a git repo as the ledger, agents doing the science — but almost every piece exists, and one GitHub project comes very close to our queue model.

## Closest match: GitHub Agentic Workflows (gh-aw)

The nearest thing to a "GitHub plugin" for this. Each workflow is a Markdown file in `.github/workflows/`: frontmatter sets the trigger, permissions and safe-output rules; the body holds natural-language instructions for the AI. The AI job never gets write access itself; it requests specific actions (add a comment, create an issue), each with a cap. Two of its patterns overlap with ours: `ResearchPlanAssignOps` and `WorkQueueOps`.

**WorkQueueOps is almost exactly our seeder/worker split:**
- The native queue stores tasks as immutable entries in `work-queue.jsonl` on a dedicated git branch.
- A producer submits work; a dispatcher claims the highest-priority, oldest eligible item and starts one worker run per claim. Only a `completed` outcome records a completion. Failed or abandoned attempts go back to the pool until `max_attempts`; dependent items wait for their predecessors.
- It warns about our failure mode: concurrent updates to repo-memory can overwrite progress during conflict resolution.
- Other storage options it documents: an issue checklist, sub-issues (open = pending), cache-memory JSON (can be evicted after 7 days — not a sole record), repo-memory JSON persisted in git.

**Limits for us:** it runs on GitHub Actions runners, not inside Slurm, so it doesn't reach the corpus or the clusters itself. (Confirmed since: gh-aw reached general availability on 27–28 October 2026, on GitHub Free, Team and Enterprise; the GA release also added Actions Runner Controller and Docker-in-Docker support, which makes the "no self-hosted runners for site work" rule below a deliberate choice against something the tool now supports.) The semantics are worth copying even without the tool: claim records, completion only on success, attempt caps, dependencies, idempotent resubmission.

**GitHub Next's Autoloop** is from the same family: you give it a *program* (an issue or markdown file) with a goal, the files it may change, and an evaluation command that prints a metric; each run proposes a change and keeps it only if the metric improves. History and lessons learned live as markdown on a memory branch; each program gets its own long-running branch; you steer by commenting on the issue. Listed as an archived prototype (code open). Good reference for "issue as program", not something to depend on.

## The HPC side: proven multi-site job systems

- **FireWorks.** The same pull model we're building, with MongoDB where we have git. The LaunchPad is a central queue; on each resource an `rlaunch` script pulls a job, optionally makes a directory for it, runs the tasks, updates the job's state. It has run millions of workflows over tens of millions of CPU-hours. Its lost-run detection is the same idea as our lease steal.
- **Balsam (Argonne).** Distributed orchestration that lets workflows trigger tasks across a user-managed federation of HPC sites, including failover: jobs are re-routed to other sites when one fails.
- **Globus Compute.** The answer if compute nodes can't reach GitHub: the endpoint needs only outbound connectivity to fetch tasks and return results. Sites already run shared multi-user endpoints (e.g. NeSI on Mahuika).

## The "plugin" route: GitHub Actions runners on Slurm

Instead of tick jobs pulling from git, GitHub could push work to runners at each site:
- `slurmactiond` schedules ephemeral GitHub Actions runners through Slurm.
- Stanford's Sherlock documents a runner registered once, then run as a Slurm job.
- On the GitLab side, **Jacamar CI** integrates with batch schedulers (Slurm, Flux, PBS) and downscopes via setuid so each CI job runs as the user — the model DOE facilities (ALCF, NERSC, Sandia) standardized on.

**The catch:** GitHub warns that untrusted workflows on a self-hosted runner are a serious risk to the machine and its network, especially when the runner keeps state between jobs. A public repo with self-hosted runners on a national cluster is exactly that risk. Use runners only for the Pages build and the janitor; keep site work on the pull model.

## AI-research repos (single machine, not multi-site)

- **Karpathy's autoresearch:** an agent iterating on experiments in a repo on one GPU.
- **OpenResearch (alphaXiv):** a local-first research-agent workspace; records experiments in a local SQL database; lists Slurm as one compute option without details.
- **AI-Researcher, OpenAGS, AutoR:** end-to-end pipelines, but none uses many clusters with a shared git ledger.

## Verdict

Keep our design — the FireWorks pull model with git as the LaunchPad — and borrow:
1. **gh-aw's queue rules:** claim, completion only on success, `max_attempts`, dependencies, idempotent resubmission.
2. **FireWorks-style lost-run detection** in the janitor.
3. **Balsam-style failover:** a stale lease means another site picks up the paper.
4. **Globus Compute as a fallback transport** for sites whose compute nodes can't reach GitHub.
5. **gh-aw for the GitHub-side jobs only:** the Pages build, the janitor, summaries. Never self-hosted runners for site work.

---

## Follow-up: how this repo is written to (2026-12-30)

Claude's web sessions could not push to `ualberta-rcg/research-revisited` directly (the Claude GitHub App is not installed on the org). The working arrangement:

- Claude commits to the fork `rahimkhoja/research-revisited-rk`.
- `.github/workflows/mirror-to-upstream.yml` in the fork pushes fork `main` to upstream `main` using a deploy key stored as the `UPSTREAM_DEPLOY_KEY` secret. It runs only in the fork and only fast-forwards, so direct upstream commits are never overwritten.
- Cluster-side Claude Code sessions push with an SSH deploy key held on the cluster.

## Sources

- Concourse pool resource (fork with README): https://github.com/iomarcovalente/pool-resource
- Concourse Pool Boy: https://github.com/Pix4D/concourse-pool-boy
- gh-action-mutex: https://github.com/banhala/gh-action-mutex
- DataLad handbook, parallel computing chapter: https://handbook.datalad.org/en/latest/beyond_basics/101-170-dataladrun.html
- FAIRly big workflow preprint: https://www.biorxiv.org/content/10.1101/2021.10.12.464122v1
- Data Version Management and Machine-Actionable Reproducibility for HPC (datalad-slurm): https://arxiv.org/abs/2505.06558
- GitHub Agentic Workflows — IssueOps: https://github.github.io/gh-aw/patterns/issue-ops/
- GitHub Agentic Workflows — WorkQueueOps: https://github.github.io/gh-aw/patterns/workqueue-ops/
- GitHub Next — Autoloop: https://githubnext.com/projects/autoloop/
- alphaXiv OpenResearch: https://github.com/alphaXiv/OpenResearch
- Jacamar CI: https://ecp-ci.gitlab.io/docs/admin/jacamar/introduction.html
- ALCF GitLab CI: https://docs.alcf.anl.gov/services/ci/gitlab-ci/
- NERSC GitLab CI (Jacamar + Slurm): https://portal.nersc.gov/cfs/m1660/ksa/wrfsig/nersc.gitlab.io/public/services/gitlab/
- signac / row, FireWorks, Balsam, Globus Compute, GitHub repository limits, GitHub Pages deploy actions, MyST/Jupyter Book: project documentation as found by search on 2026-12-24/25 (pages not re-checked since).
