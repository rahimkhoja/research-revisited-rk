# Coordination layer: evaluation and recommendation

Status: recommendation, Dec 30 2026. Supersedes the open question in
`references/design-chats/07`, which surveyed the options but did not pick one.

Revised constraints (confirmed Dec 30):

- **Every participating site has internet access and can reach GitHub.** This removes
  the entire reason Globus Compute was held in reserve.
- Users at each site have their own SSH keys; the worker runs as a real user.
- CVMFS is available across Alliance sites, so the software stack can be pinned and
  identical everywhere.
- Explicit goal: **minimise the agentic surface.** Coordination should be deterministic
  code, not something a model reasons about.

---

## 1. Verdict first

**Build the coordination layer. Adopt none of the eight as a dependency.**

It is roughly 200–300 lines of deterministic code. Every candidate either needs a
central service we have no reason to run, or is a local workflow engine that does not
coordinate across sites at all. The valuable part of each is its *design*, and those are
cheap to copy.

Three specific exceptions, where adopting rather than building is right:

| Slot | Adopt | Why |
|---|---|---|
| The lock primitive | **git refs**, per `dnd-it/action-lock` | Strictly better than claim-by-push |
| Git inside Slurm jobs | **datalad-slurm**, or its pattern | Solves a problem we have not hit yet but will |
| Per-site job engine (optional) | **row** | Live, fast, ships HPC cluster configs |

---

## 2. Why each candidate is in or out

### Out — needs a central service we don't need

**FireWorks.** The pull model is right and it is battle-tested — over 50 million
CPU-hours, millions of workflows, and its lost-run detection is exactly our lease steal.
But the LaunchPad is MongoDB. Running a database that all ten sites must reach, and
keeping it up, is strictly more operational work than git, which they already have and
which gives us an audit trail for free. Maintenance is also thin: v2.x is current, but
the past year shows roughly 35 commits from 3 committers. Not dead, not thriving.
**Steal:** lost-run detection. **Don't adopt.**

**Balsam.** Does genuinely do the multi-site part — clients create Job resources at a
named execution site through a REST API, and the service keeps durable per-site task
storage. But the current PyPI release is `balsam-flow 0.7.0a17`, an alpha, and the
project is oriented around DOE facility deployments. Betting the coordination layer of
a public project on an alpha at another lab is not a good trade.
**Steal:** site failover semantics. **Don't adopt.**

**Globus Compute.** Out entirely now. Its whole advantage was working where compute nodes
cannot reach the outside; every site here can reach GitHub.

### Out — not a coordinator

**signac-flow.** Dead. Upstream says plainly that it is no longer maintained and to
switch to row. Remove it from consideration and from the design chat's option list.

**row.** The live successor, from the Glotzer Group. Genuinely good: Rust (so a single
static binary, which matters across ten clusters), tracks the job IDs it submits,
auto-selects partitions, has `--dry-run`, works over arbitrary directories or signac
workspaces, and ships built-in configurations for many national and university HPC
systems. But it manages *one workspace on one cluster*. It is not a multi-site
coordinator and does not claim to be.
**Possible adopt, one slot only:** the per-site engine that turns "this paper is claimed"
into submitted Slurm jobs. Not the coordination layer. Treat as optional — our per-paper
job count is small enough that plain `sbatch` may be enough.

### In — the lock primitive

**Concourse pool resource + Pool Boy.** Right shape, wrong platform. Locks are files
moved between `claimed/` and `unclaimed/` directories in a git repo; acquiring moves a
randomly chosen file across and retries until one is free. The Pix4D fork writes the
claiming team into the commit message specifically so Pool Boy can reap stale locks, and
Pool Boy queries Concourse's ATC to decide whether the claimant is actually still alive.

That last detail is the important one and it maps directly: **our liveness oracle is
Slurm.** A lease names its cluster and job id; the janitor asks `sacct`/`squeue` whether
that job is still running. That is strictly better evidence than a timeout, because a
long queue wait is not the same as a dead worker — and a pure expiry clock cannot tell
them apart. Nothing else on the list has this.

**Git-based mutex actions.** Several exist and they confirm the primitive works in
production. Two different mechanisms, and the difference matters:

- *Claim by push.* `gh-action-mutex` and `shogo82148/actions-mutex` implement spinlocks
  where git itself provides test-and-set, because a push only succeeds as a fast-forward
  of what is on the remote. Note both push to a **dedicated lock branch**, not to main.
- *Claim by ref.* `dnd-it/action-lock` uses git refs directly: a ref can only be created
  once, and the create call returns 422 if it already exists. That is a true atomic
  compare-and-set with no commit, no content, and no contention with ordinary work.

**Recommendation: claim by ref.** Creating `refs/leases/<ntrs-id>` is the claim. It costs
no push to main, does not interleave with content commits, and cannot be defeated by a
rebase. The lease *body* (cluster, job id, expiry, token) goes in the ref's object; the
paper's `state.json` on main is then just a cache of who holds it, written by the holder.

This also fixes a starvation risk that claim-by-push-to-main has and nobody on the list
solves: with enough concurrent writers on one branch, workers can end up in a permanent
fetch/merge/push/retry spiral and never land. Keeping leases off main removes most write
traffic from the contended branch.

### In — git inside Slurm jobs

**datalad-slurm** (`knuedd/datalad-slurm`, on PyPI, documented in the official DataLad
handbook). This is the sleeper. It exists because of a problem we have not hit yet:
**sequential git/DataLad calls inside a parallel Slurm job waste compute time**, and on a
parallel filesystem `datalad status` alone can take many seconds to minutes. Ten sites
doing git operations from inside compute jobs on Lustre will hit this.

Its shape: `datalad slurm-schedule --output=<files> sbatch job.sh` records the intent,
then `datalad slurm-finish` checks job status afterwards and commits the outputs, writing
a `[DATALAD SLURM RUN]` entry into the git log. Open jobs are tracked in a local SQLite
database; `slurm-finish` refuses to commit jobs that are still running or that failed,
and — worth knowing — does not automatically clear those from the database either.

And `datalad slurm-reschedule <commit>` re-runs a recorded job from its commit. **That is
the third loop.** The revalidation pass you asked about is a built-in command here, not
something to design.

**Recommendation:** adopt the *pattern* now — git operations happen in a short
login-node or serial step before and after the compute job, never inside it — and
evaluate the tool itself at Phase 2. It carries git-annex as a dependency, which is a
real decision, so don't take it on before the pipeline shape is settled.

### Reference, not adopt

**GitHub Agentic Workflows / WorkQueueOps.** Confirmed GA since late October. The queue
semantics are right — immutable entries, claim the oldest eligible, completion recorded
only on success, attempt caps, dependency ordering — and it warns about the exact failure
mode we care about, concurrent repo-memory updates overwriting progress during conflict
resolution. But it runs on GitHub's runners, so it cannot reach CVMFS, the corpus or the
clusters. Copy the semantics; run them in Slurm.

Also relevant: the general file-based agent-coordination pattern is now written up as
such, including the honest caveat that it **does not handle dependency ordering or stale
lock recovery** — those need additional design. That is precisely the gap the janitor and
the lease-token rules fill, and it is the part nobody hands you.

---

## 3. What to build

Deterministic CLI, no model in the loop. The agent calls these; it does not reason about
them. This directly serves the "minimise the agentic bits" goal.

```
reanalyse claim [--count N]     # create refs/leases/<id>; 422 → try the next paper
reanalyse renew <id>            # extend expiry while the Slurm job is alive
reanalyse release <id> --status # delete the ref, commit the result
reanalyse janitor               # read-only: ask sacct, report dead leases
reanalyse revalidate <id>       # re-run a finished paper's recorded jobs elsewhere
```

Rules, each borrowed from a named source above:

1. **Claim by ref**, never by pushing to main. (action-lock)
2. **Completion only on success**; failures return to the pool until `max_attempts`. (WorkQueueOps)
3. **Liveness from Slurm, not from a clock** — `sacct` decides whether a lease is dead. (Pool Boy, adapted)
4. **The janitor never reclaims work itself.** It reports; another site acts by following
   the lease rules. Keeps one writer per file.
5. **No git from inside a compute job.** Claim before, commit after. (datalad-slurm)
6. **One writer per file**, and the lease ref is the only contended object.

## 4. What this leaves open

- Whether `row` earns its place as the per-site engine, or plain `sbatch` suffices.
- Whether datalad-slurm's git-annex dependency is acceptable, or we reimplement the
  schedule/finish split ourselves in the CLI.
- Lease expiry when Slurm itself is unreachable from the janitor's site — the janitor can
  only query its own cluster's accounting, so cross-site liveness still needs either a
  per-site janitor or a heartbeat in the lease ref.

---

## Sources

- Concourse pool resource: https://github.com/concourse/pool-resource — fork with team-name commits: https://github.com/Pix4D/pool-resource — Pool Boy: https://github.com/Pix4D/concourse-pool-boy
- Git-ref locking: https://github.com/dnd-it/action-lock
- Push-as-lock mutexes: https://github.com/ben-z/gh-action-mutex, https://github.com/shogo82148/actions-mutex
- Fast-forward push semantics and the push-race spiral: Microsoft Learn, "Race to push"
- datalad-slurm: https://pypi.org/project/datalad-slurm/ and DataLad handbook §3.2 "Native High Performance Computing integration for SLURM"; arXiv:2505.06558
- row: https://row.readthedocs.io/ — signac-flow deprecation notice: https://signac.readthedocs.io/en/latest/cluster_submission.html
- FireWorks: https://github.com/materialsproject/fireworks, PyPI 2.0.x
- Balsam: https://github.com/argonne-lcf/balsam, PyPI balsam-flow 0.7.0a17
- File-based agent coordination pattern: https://agentpatterns.ai/patterns/multi-agent/file-based-agent-coordination/
