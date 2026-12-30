# 00d — Storage and provenance: git vs iRODS, data labels, model routing

- **Date:** 2026-08-31
- **Topic:** Where each kind of artifact lives and how provenance is linked. Git for what changes, iRODS for what's produced, with the join designed deliberately. Also: the verifier verdict as the promotion gate, embedding the run script alongside results for long-term durability, scratch as a labelled cache, and a server-side data-label model that constrains which models and endpoints a session may reach.
- **Why it matters here:** this is the storage half of the design. The research-revisited repo follows the same rule — git holds state, cards, code, small results and reports; big outputs stay where they were made, referenced by path and sha256.
- **Source:** claude.ai chat, exported and sanitized (the conversation's opening sections on AI self-improvement, societal implications and post drafting are omitted; tool calls summarized).

---

### User

does irods replace git..

so like while the ai is working , i want to keep track of its changes, to things.

was gonna use git for it, assumed irods is just the data

### Assistant

No, and your original instinct was right. They solve different problems and the overlap is smaller than it looks.

**Git tracks change over time.** Diffs, branches, atomic multi-file commits, revert, bisect, merge. The unit is a snapshot of a tree.

**iRODS tracks objects and their properties.** Replication, checksums, metadata queries, federation, policy at access time. The unit is an object with attributes.

iRODS does have versioning-ish behaviour — replicas, and you can build a versioning policy in the rule engine — but it's nothing like git. There's no diff, no branch, no "show me what changed between iteration 40 and 41," no bisect to find where a regression entered. For a loop where the agent is editing code and configs and you need to see exactly what it changed and roll back a bad step, that's not a nice-to-have, it's the whole mechanism.

So: **git for what changes, iRODS for what's produced.**

- Code, configs, input decks, prompts, instruction files, the agent's reasoning notes → git. Small, textual, diffable, and the history *is* the experiment ledger.
- Simulation outputs, trajectory files, instrument data, anything multi-GB or binary → iRODS. Git will fall over on these, and LFS just moves the problem while adding a second thing to operate.

**The join between them is the piece worth designing deliberately.** When the agent registers a result in iRODS, one of the AVUs should be the git commit SHA that produced it:

```
imeta add -C .../run-4471 git_commit a3f9c21
imeta add -C .../run-4471 git_repo autonomous-researcher
```

Now the chain runs both directions. From a result you can recover the exact code state. From a commit you can query every result it generated. That's a complete provenance record — and it's exactly what a closed, proprietary loop can't produce and a public one can.

One practical note: an agentic loop generates a lot of commits, and commit *messages* matter more than usual here because they're the only human-readable trace of intent. Have the agent write structured ones — hypothesis, what changed, verifier verdict — rather than "update train.py". Six months from now that's the difference between a ledger and a wall of noise.

---

### User

git for operrtational , irods for data source, and data results. perhaps finished work like script to get there

### Assistant

That split is right, and the third piece — publishing the script alongside the results — is the part most people skip.

The reason to do it: a git SHA only resolves if the repo still exists, is still reachable, and hasn't been rewritten. Ten years out, that's not guaranteed. A result bundle carrying the actual script that produced it is self-contained. The SHA gives you the live link; the embedded copy gives you the durable one. Keep both — they fail differently.

So a finished result collection looks like:

```
/zone/proj-x/results/run-4471/
  ├── outputs/           # the actual data
  ├── provenance/
  │   ├── run.sh         # exact script executed
  │   ├── inputs.json    # paths + checksums of what went in
  │   └── env.txt        # module list, container digest, model ID
  └── (AVUs: git_commit, git_repo, model, verifier_verdict, wall_time)
```

Two things worth being deliberate about:

**"Finished" needs a definition the loop can evaluate.** Most of what an agentic run produces is failed or superseded attempts, and if everything gets promoted to a durable result collection you've built an expensive junk drawer. The cleanest rule is the one already in the architecture: **the verifier's verdict is the promotion gate.** Passed → promote with full provenance.

_(Noted exception agreed in the same chat: negative results are scientifically valuable and should be promotable too, with their verdict recorded as such.)_

---

### On scratch as a labelled cache

- **Small files hurt on a parallel filesystem.** If a dataset is thousands of small files, keep it as a tar or squashfs on scratch and loop-mount or extract to node-local at job start. Lustre metadata operations on many small files are exactly the pathology that makes people think the storage is slow.
- **Quota is a loop-stopper.** An agentic loop that stages datasets autonomously will hit the quota wall at 2am and fail in a way that looks like a bug. The harness should check available space before staging and evict least-recently-used from its own cache rather than discovering the limit through a write failure.
- **One directory per project, permissions matching the label** — no group-shared staging area across projects with different labels.
- **A manifest file propagates data labels across sessions**, so staged scratch data is treated as a cache rather than as unlabelled working data.
- Whether restricted data is allowed on scratch at all, or only on node-local, is a policy call better decided at design time than during an incident.

---

### On model routing by data label

The design discussed: a project-level routing policy where **data labels constrain which models and endpoints are available to a session** — enforced server-side via a high-water-mark session label rather than per-request inspection.

1. A session's label is the highest label of any data it has touched.
2. Once a session touches sensitive data, only cleared models are reachable for the rest of that session, full stop.
3. Anything written back inherits the session label as an AVU — otherwise you launder on the way out instead of the way in.
4. Enforcement sits in policy enforcement points and the router, both server-side. **The agent doesn't police itself; you cannot prompt your way past a policy enforcement point.**

Declassification becomes an explicit, privileged, logged transition — a de-identification step allowed to emit a lower label — rather than something that happens by accident because a model was helpful. This maps closely onto information-flow enforcement, security attributes and audit controls, so the compliance story writes itself instead of being retrofitted.

**Where it bites:**
- **iCAT under agentic load.** Thousands of AVU writes per run will find the limits of Postgres tuning fast. Batch metadata operations; tag per-collection rather than per-file where possible.
- **Rule engine debugging is genuinely unpleasant.** Use the Python rule engine plugin and keep logic in testable Python rather than iRODS Rule Language.
- **Sensitive data on a shared GPU cluster** is a separate problem — the label model handles data flow, not which node the model runs on. Enclave nodes are a partition question.
- **Honest alternative:** if this is single-site and non-sensitive, MinIO plus a metadata table is a tenth the operational weight. iRODS pays off specifically when you need federation, heterogeneous storage, and defensible policy at the data layer.

**The thing to build first:** policy enforcement points that write an immutable provenance AVU on every registration, before any of the gating. The product of an open loop isn't the discovery, it's the ability to prove where it came from.

---

### On access modes

Three ways to reach iRODS data: **iCommands** (the native CLI, most common, explicit staging); a **FUSE mount** (`irodsFs` classically, now more often CyVerse's Go-based `irodsfs`), which gives a POSIX-ish path so unmodified applications work; and **NFSRODS**, which presents a zone over NFSv4.1 so clients need no iRODS awareness at all.

---

## Note on how this applies to research-revisited

The corpus pipeline ended up following the same rule with simpler tools: git holds the ledger, cards, code, small results and reports; the OCR corpus and PDFs live on Lustre with a `manifest.jsonl`; the published corpus goes to Hugging Face. iRODS was never wired in. The durable-bundle idea survives as the per-paper directory (`sim/`, `slurm/` with every log, `results/`, `state.json` recording models, job IDs and commits), which is the same self-contained provenance bundle in git form.
