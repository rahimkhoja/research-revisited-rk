# 06 — Catch-up, naming, report types, multi-cluster process

- **Date:** 2026-12-20
- **Topic:** A consolidated status summary of chats 01–05, naming the pieces, the NASA/NACA input report series vs. the output report types we write, the multi-cluster process without cron/scrontab (self-chaining tick jobs, one-writer git rule, leases), "is this peer review?" (no — reanalysis), and settling the project name.
- **Source:** claude.ai chat, exported and sanitized (chat-search listing, repo-access troubleshooting and personal details removed; tool calls summarized).

---

### User

can you rad the pipeline and ocr parts.. chats, no need to deal with the posts

we need you to get up to date with what we have done

### Assistant

> _[tools: memory read of project notes; read_conversation over chats 01–05]_

I've read the pipeline and OCR chats (Jul 28, Aug 1, Oct 13, Oct 21, Nov 15–17). Here's where things stand.

## What actually exists (as of mid-Nov)

- **Corpus:** NTRS harvest of about 96k docs. NACA 1952–60 OCR is finished: 6,839 of 6,873 docs, with 34 deferred stragglers that need a `--timeout 1200` retry and then `--accept-partial`. The 1961–70 OCR was running. In October triage the corpus was quoted at roughly 200k pages total (about 29 per doc). In the Oct 21 chat the count was 8,482 OCR'd docs.
- **OCR stack:** GLM-OCR is primary (0.9B, MIT licence, outputs markdown with LaTeX). olmOCR-2-7B-FP8 is the second opinion, and pages where the two disagree get flagged as low confidence. Output is flat `.md` files at `corpus/{source}/{year}/{doc_id}.md` on Lustre, PDFs sit on scratch, and a `manifest.jsonl` tracks status. Hugging Face is where the full corpus gets published. Parquet and AI-generated metadata were turned down.
- **OCR campaign machinery:** manifest as the idempotency key, immutable worklists, weighted shards, failure ledgers with timeout strikes, deferral, self-requeue. This is the template for everything that follows.
- **Hand-run proof:** PROCESS.md in `example-using-agenticai/naca-papers`, proven on Lessen 1950 (recovered the lower neutral branch) and Pekeris 1951 (found an error in eq. 9). A queue of 13 papers is staged, with #7 (the time-lag DDE) marked as next.
- **Vulcan handoff (`autonomous-researcher-v1`):** agreed to be **prep work**. There's no worker, no ledger, no scrontab, no verifier and no review loops yet.

## Design decisions settled

- **Selection rule:** the question is "can we simulate it?", not "is it new?". Every good paper gets simulated and written up, nulls included. Prior art via OpenAlex is context, not a filter.
- **The repo is the bus.** One ledger repo with one directory per paper. A worker claims a paper by pushing, and a rejected push means it lost the claim. Each paper has its own `state.json`, which avoids the shared-`.jsonl` race conditions that project-atlantis has.
- **Per-paper directory:** `source/` (PDF, OCR md, page PNGs), `card.md`, `sim/`, `slurm/` (every log, failures included), `results/`, `review/`, `report.md`, `state.json`.
- **Stages:** Corpus, Scout, Intake (page renders, RAGFlow load for big docs, OpenAlex), Read and plan (card with a locked goal and a mode: reproduce, extend or explore), Build and run, Verify, Write, Gate, Publish. Tangent cards are a side channel for creative ideas.
- **Review loops R1–R7:** scout sampling, **question ranking (R2, the key one)**, card break-test, code vs. card, independent second solve, "is the claim the right size for the evidence", and a retrospective. Each review uses a different model family, sees only the inputs meant for it, and tracks its pass rate so rubber-stamping shows up.
- **Hard-coded shell, agentic inside.** The fixed code handles wake, claim, budgets, retry caps, commits and the gate. The agent does the reading, solving, cluster debugging and writing.
- **Wake-up:** scrontab, not GitHub Actions. Actions would need SSH keys into a login node, and a cloud runner can't reach RAGFlow anyway. *(Revised later in this chat: scrontab is disabled; see the multi-cluster section below.)*
- **Models by stage:** Qwen on Aleph for scouting, a strong model for the card and write-up, GLM 5.3/5.4 to build, and the Google research models or donated tokens to verify. A config file maps stages to models with fallbacks, and every commit records which model was used.
- **Gate:** a result of reproduced or inconclusive publishes automatically. A discrepancy, an extension or an explore result goes to a PR for human approval. Later steps are Zenodo, then ReScience C or Agents4Science. Never arXiv automatically.
- **Name rule:** nothing goes out that would embarrass UAlberta, Amii or the Alliance.

## Ideas that changed or got dropped along the way

- July's "skip OCR, feed page images to a vision model" was replaced by full OCR. Page images survive only as the ground-truth check for equations that the results depend on.
- RAGFlow went from searching the whole corpus, to a per-paper workbench for big docs only, to "maybe replace it" (that's a separate RAG doc-service project).
- Six repos became one ledger. The "materials first as a shakedown" idea lost out to going straight at archaeology with known-answer tests.
- **Still undecided:** where the date window ends. The handoff caps it at 1980, and going to 2000 was also mentioned.

## Build order last agreed

1. Repo layout and `state.json` schema
2. Scout over the 1950s OCR; the "relevance filter" from the handoff becomes this stage
3. A worker for stages 3–6 on one cluster, run **supervised** on the 13 staged papers. Lessen and Pekeris must pass.
4. Verify stage with a second model family
5. Gate and templates
6. Scheduling on both clusters, with Eureka running the scout continuously

---

### User

i feel like the ocr, review and such , should have a better name, i was also told there may be standard types of reports we may want to write, the nasa files are sorta varied, so i dunno if there is one big list

### Assistant

> _[tools: WebSearch NASA STI report series types; WebSearch NACA report series designations; WebSearch ReScience C replication vs reproduction]_

The names and the report types are really one design question. There are two separate lists: the NASA report types that come **in** (fixed and well defined), and the report types we write **out** (no single standard list, so we pick a short set ourselves).

## The input side: there is a fixed list

The NASA files look varied, but they come from a finite set of report series, and NTRS already labels each document with its type.

**NACA (to 1958):** a Research Memorandum (RM) number encodes which lab wrote it and the issue date, while Technical Memoranda (TM) and Technical Notes (TN) are simply numbered in sequence. There are also the formal numbered Reports, and the wartime series: Wartime Reports, Advance Confidential Reports, Advance Restricted Reports and Memorandum Reports. Many RMs started out classified and were later declassified.

**NASA (1958 on):** the series are CP, CR, EP, RP, SP, TM, TP and TT (conference, contractor, educational, reference, special, technical memorandum, technical publication, translation), plus older ones like TN and TR that are now mostly obsolete.

**NTRS labels these for us:** its API data dictionary has a fixed document-type field with values like Contractor Report (CR), Special Publication (SP), Technical Memorandum (TM) and Technical Publication (TP).

What that means for the pipeline:
- **Store the series as a field in the manifest and on the scorecard.** The scout can then weight by it.
- **Some series are mostly duds.** Translations (TT, and many NACA TMs, which were often translated foreign papers) and conference collections are poor targets. Formal Reports, TNs and TPs are the main seam. Contractor Reports are long and varied, so they're the ones that need RAGFlow.
- The series affects how the paper gets **read**, not which output template we use.

## The output side: a small fixed set we choose

Nobody has one master list. The nearest existing standard is ReScience C: it labels a replication "Re" and a reproduction "Rp", and adds a negation for a failed attempt (¬Re, ¬Rp). In their terms, a replication means writing and running new software from nothing but the published description of the method. That is exactly what we do, since 1950s papers have no code.

Six output types, picked by the outcome class:

| Type | When | Gate |
|---|---|---|
| **Replication [Re]** | Our new solver matches the paper | auto |
| **Failed replication [¬Re]** | Couldn't match; says why (underspecified, OCR, method) | auto |
| **Completion note** | Ran the calculation they deferred | human |
| **Discrepancy note** | Evidence of an error in the original (like Pekeris eq. 9) | human, strict |
| **Exploration note** | Creative mode: our own question about their work | human |
| **Assessment record** | Not simulable. A short card, not a paper | auto |

Later there's a seventh, the **Digest**: a periodic report across many papers ("1950s: N scouted, M simulated, K confirmed…"). That's the meta-science paper, and it's the one most likely to get published.

All six share one header and footer with the provenance (paper ID, series, models, commits, job IDs). Only the body changes.

## Names

Themed options, with a plain alternative for each:

| Piece | Themed | Plain |
|---|---|---|
| Harvest + OCR + corpus | **Memory Alpha**, the Federation's central archive | Archive |
| OCR engine | **Babel**: turns unreadable scans into text, like the Babel fish | Reader |
| Scout | **Prospector** | Scout |
| Question picking (R2) | **Earth**, the computer built to find the Question after Deep Thought gave the Answer | Questioner |
| Adversarial reviewers | **Vogon**: bureaucratic, reads your work out loud and hates it | Referee |
| Whole system | Autonomous Researcher | |

Sources: NASA STI report-series documentation and NTRS OpenAPI data dictionary (sti.nasa.gov); NACA publication-series explanatory charts (ntrs.nasa.gov); ReScience C FAQ and about pages (rescience.github.io, resciencec.theoj.org).

---

### User

they seem to hace cron, and scron disabled, but you can run jobs that run jobs in the future.

we also may want to use many clusters at once, so having git as the central source, can be tricky ,, we eneed to define the porcess

### Assistant

Self-resubmitting jobs can replace cron, and git can coordinate many clusters, as long as each file has only one writer at a time.

## 1. The heartbeat: a self-chaining tick job

There's no cron, so each cluster runs a small **tick** job that schedules the next tick before doing anything else:

```
tick.sh  (1 CPU, ~10 min, small QOS)
 1. If another ar-tick is already pending or running for me → exit
 2. sbatch --begin=now+6hours tick.sh     ← next tick queued FIRST
 3. do the coordination work (below)
 4. exit
```

Queuing the next tick first means a crash in this tick doesn't kill the chain. The check in step 1 stops a double-submit from forking it into two chains. Each cluster's spacing goes in its profile (Eureka every hour, a busy national cluster every 12 hours).

**The tick only coordinates; it never does the work.** Reading, solving and writing happen in separate **worker** jobs that the tick submits with `sbatch`. A worker can run for hours, while the tick stays small and fast.

**Chain-break alarm:** every tick writes `clusters/<name>.json` with a `last_tick` time. A scheduled GitHub Action, which only reads the repo and needs no cluster access, opens an issue if a cluster goes quiet for 2× its spacing. Re-seed that cluster with one `sbatch`.

## 2. Git with many clusters: the one-writer rule

Git coordination gets tricky when two writers touch the same file. The fix is a strict rule: **every file has exactly one writer at any moment.**

| File | Who writes it |
|---|---|
| `clusters/<name>.json` | only that cluster |
| `papers/<id>/**` | only the cluster holding the paper's lease |
| `queue/<year>/<id>.json` (candidate) | only the scout that created it |
| index pages, dashboards | only a GitHub Action, generated from the files above, never hand-edited |

With that rule, `git pull --rebase` never conflicts during normal work, because different clusters touch different files. The **only** moment two writers collide is a claim, and that collision is how a lost claim gets detected.

No shared append-only logs and no global queue file: those are what broke project-atlantis.

## 3. Claims and leases

A paper's `state.json` holds its owner and a lease:

```json
{ "stage": "build", "owner": "vulcan", "lease_until": "2026-12-22T06:00Z",
  "attempts": 1, "jobs": [{"cluster":"vulcan","id":4412093}], "history": [...] }
```

- **Claim:** set the owner and lease, commit, push. If the push is rejected, fetch and rebase. If the rebase conflicts on that `state.json`, someone else won, so drop it and pick another.
- **Re-read after a successful push.** Only proceed if the file still names you.
- **Renew:** every tick extends the lease on each paper the cluster owns.
- **Steal:** if a lease is expired by more than 2× the owner's tick spacing, any cluster may claim the paper. It restarts the current stage from the last commit, so nothing done before that commit is lost.
- **Pinning:** a paper stays on one cluster from build to finish. Its Slurm job IDs and large outputs live on that cluster, and only that cluster can `sacct` them. The one exception is **verify**: another cluster can run it from repo contents only, which makes it a genuine cross-cluster check.

## 4. What each tick does

```
1. chain: dedupe check, queue next tick
2. git fetch && git reset --hard origin/main      (clean clone, never stash)
3. write clusters/<me>.json (last_tick, free capacity)
4. renew leases on my papers → push
5. sacct my jobs → update those papers' state.json
6. if I have capacity: claim 1–N papers (verify work first, then new ones) → push
7. for each paper of mine whose stage is ready: sbatch a worker for that stage
8. push (retry with random backoff, max 5 tries; on final failure exit, and the next tick retries)
```

**Worker jobs:** pull, check that the lease is still theirs, run the agentic stage, commit at every step locally, then push at the end of the stage and at checkpoints. If a worker finds it lost its lease (the paper was stolen), it stops without pushing and leaves its work in a local `orphans/` directory.

**The scout claims by year, not by paper:** `scout/<year>.json` gets a lease the same way, so two clusters never scan the same year. Or, simpler: run the scout only on Eureka.

## 5. Per-cluster profile

`clusters/<name>.profile.yaml` holds the facts each cluster's tick needs:
- tick spacing and maximum papers in flight
- account and QOS
- whether compute nodes can reach GitHub, Aleph and RAGFlow
- the git credential: a fine-grained token or deploy key per cluster, scoped to this repo only, so one leaked key doesn't expose everything

## Things to settle

1. **Outbound access from compute nodes.** Vulcan has the squid proxy, but on most Alliance clusters compute nodes can't reach the internet. If a tick can't reach GitHub, that cluster can't use this model. The workaround would be a push relay, which is more machinery, so it's worth checking cluster by cluster first.
2. **Self-chaining job policy on clusters we don't run.** A tiny job that resubmits itself every few hours is usually fine, but some sites have rules about it — ask the admins first.
3. **Lease length vs. worker runtime.** The lease has to outlive the longest worker, or the tick has to keep renewing it while the worker runs. Make it 2× the cluster's tick spacing.

---

### User

with the ocr thing, are we peer reviewing these things, or is what i am suggesting a bit sifferent

### Assistant

It's different, and the difference matters for how you describe it.

**Peer review** happens before publication. A few experts read a submitted manuscript and judge whether it's sound and worth publishing. They almost never re-run anything; they read, critique and recommend accept, revise or reject. It's a gate.

**What this project does** happens decades after publication, to papers that already passed whatever review NACA or NASA had. It doesn't judge whether the paper should be published. It rebuilds the work independently from its text and sees what happens. The established names for that are:

- **Replication** (or computational re-examination): rebuild the method from the paper's description alone and check whether the results hold. That's the Lessen and Pekeris work, and it's what ReScience C calls `[Re]`.
- **Reanalysis or extension:** take their method and finish what they couldn't, such as the deferred calculations, bigger grids, or the parameter range they had to skip. That's new research that builds on old work, not a review of it.
- **Post-publication review:** the general term for critiquing published work, such as comments, errata and discrepancy notes. Discrepancy notes fall here.

So the honest one-line description is something like: *"systematic computational replication and extension of historical technical literature"*. "Peer review" would actually undersell it, because reviewers don't run anything and this does.

**Where peer review does show up in the process: in two places, both about our own output.**

1. **Internally:** the reviewer loops (R1–R7) are a pre-publication review of the papers *the system* writes. They're closer to peer review than anything else in the pipeline, except the "peers" are other model families and a human.
2. **Externally:** when a report goes to ReScience C or a journal, it gets real peer review there. Our outputs are the manuscripts.

In short: the old papers get replicated and extended, and our papers get peer reviewed. Keeping the two words separate also helps with the "don't make the institutions look bad" rule. Calling it "AI peer-reviewing NASA" sounds like an AI passing judgment on scientists. "Independently replicating and extending NASA's public research on Canadian HPC" describes the same work in a way that doesn't.

One wrinkle: if someone sends a *current* paper and asks for this treatment before it's published, then it really is peer review (an AI-assisted reproducibility check). That's a possible later use of the same machinery, but it isn't what the system is doing now.

---

### User

make some kewl names for it .. i do like reanalysys

### Assistant

**Built on "reanalysis"**
- **Reanimator**: reanalysis plus bringing dead papers back to life.
- **Re:** (as in a reply): every output is literally a reply to the paper, titled *Re: NACA TN 2432*. It also matches ReScience's `[Re]` tag.
- **Recompute**: plain, says exactly what it does.
- **Second Pass**: the papers get a second pass 70 years later.

**Hitchhiker's**
- **Magrathea**: the planet builders who rebuilt Earth Mk II from the original plans.
- **Milliways**: the Restaurant at the End of the Universe. Old papers served on new hardware.
- **Slartibartfast**: the one who did the fjords and keeps revisiting his old work.

**Trek**
- **Guardian of Forever**: the portal into the past.
- **Krenim**: the people who used temporal calculations to restore history.

**Archaeology and the dead**
- **Séance**: conversations with dead authors.
- **Palimpsest**: a page written over a page, new work layered on old.
- **Ghostwriter**: writes back to authors who are long gone.

**On the deferred work**
- **Unfinished Business**: the authors literally wrote "beyond present computing capacity."
- **The Backlog**: seventy years of deferred calculations, finally being cleared.

Pick at the time: **Reanimator** for the system, with **Re:** as the title format for every output.

---

### User

this is gonna run without grants,

Autonomous Reanalysis

nah .. there has to be something batter

### Assistant

- **Revenant**: someone who comes back from the dead.
- **Hindcast**: the meteorology term for running a modern model against the past to check it. Climate scientists call the datasets that rebuild past weather with modern models *reanalyses* (ERA5, MERRA), so it ties straight back to "reanalysis".
- **ReNASAnce**: a rebirth of old knowledge, with NASA built in (fits less well once the corpus grows into OSTI and DTIC).
- **Ouroboros**: the snake eating its own tail — an endless self-running loop where the past feeds the future.
- **Tachyon**: a particle that travels backward in time.
- **Necromancer**: raises the dead, and makes them do work.
- **Rerun**: a TV rerun and a compute rerun.

Tagline: ***"Mostly Harmless"*** as the outcome label for a clean replication.

---

### User

we are gonna call it `reanalyse`if thats ok with oyu

### Assistant

Yes, and it's a good choice. It's a real verb, it says exactly what the system does, and it ties into the climate-science meaning of "reanalysis" (rebuilding the past with modern models) without needing to explain it.

A few small things to settle now so they don't drift:

- **Spelling:** "reanalyse" is the British spelling; Americans will type `reanalyze`. Pick one and stick with it everywhere; consider registering `reanalyze` as an alias if a domain or org name is ever needed.
- **Naming the outputs:** the system is `reanalyse`, and each output is "a reanalysis of NACA TN 2432". The `Re:` title format still works on top of that: *Re: NACA TN 2432 — Completion note*.
- **Check for collisions** on GitHub, PyPI and Hugging Face before publishing.

---

### User

* `second-pass`
* `reanalysis`
* `reanalyse`
* `research-revisited`

did you think these are better?

### Assistant

No, I'd stick with `reanalyse`:

- **`reanalyse`** is the best. It's a verb, so it reads like a tool that does something. It's distinctive enough to search for, and the meaning is clear.
- **`reanalysis`** has the most dignified sound, but it gets buried. In science that word mostly means climate datasets (ERA5, MERRA, NCEP), so anyone searching for the project lands in climate data. It also describes a thing, not a system.
- **`second-pass`** is modest and friendly, but it sounds like a linter or a compiler stage.
- **`research-revisited`** is clear but long and bland, more like a blog series or podcast than a system.

A useful split: call the **system** `reanalyse` and each **output** "a reanalysis". The system does the verb and produces the noun.

*(Outcome: the repository was ultimately named `research-revisited`.)*
