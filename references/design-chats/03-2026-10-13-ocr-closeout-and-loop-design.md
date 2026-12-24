# 03 — Closing the OCR campaign and designing the loop

- **Date:** 2026-10-13
- **Topic:** NACA 1952–1960 OCR campaign close-out (6,839 / 6,873 done, 34 deferred), then the first concrete loop design: scrontab heartbeat, Claude Code as brain with Aleph as cheap tier, frozen-spec pattern, document lifecycle, RAGFlow as working set, triage cost estimates, git across two clusters, and a 21-step process list.
- **Source:** claude.ai chat, exported and sanitized (personal details removed; tool calls summarized; an attached PDF is not included).

---

### User

_[attached: a PDF — not included]_

give me a table of years and how many is left to do

```
  Thought for 9s, ran 1 shell command

● ┌───────┬────────┬───────┬──────┬─────────────┐
  │ Year  │ Target │ Done  │ Left │  Breakdown  │
  ├───────┼────────┼───────┼──────┼─────────────┤
  │ 1952  │ 890    │ 890   │ 0    │ ✅ complete │
  │ 1953  │ 883    │ 883   │ 0    │ ✅ complete │
  │ 1954  │ 877    │ 875   │ 2    │ 2 deferred  │
  │ 1955  │ 876    │ 873   │ 3    │ 3 deferred  │
  │ 1956  │ 914    │ 907   │ 7    │ 7 deferred  │
  │ 1957  │ 862    │ 853   │ 9    │ 9 deferred  │
  │ 1958  │ 734    │ 731   │ 3    │ 3 deferred  │
  │ 1959  │ 443    │ 438   │ 5    │ 5 deferred  │
  │ 1960  │ 394    │ 389   │ 5    │ 5 deferred  │
  ├───────┼────────┼───────┼──────┼─────────────┤
  │ TOTAL │ 6,873  │ 6,839 │ 34   │             │
  └───────┴────────┴───────┴──────┴─────────────┘

  The queue is now empty — the 1960 elements finished overnight (the chunked monster landed, plus ~90 docs since the last check). The campaign has
  processed everything it's allowed to: 99.5% of the decade.

  What remains is purely the 34 deferred stragglers (each with ≥3 timeout strikes — same profile as 1953's last doc, which the long-timeout retry
  fixed cleanly). The finishing move, whenever you want it: one small job running the deferred docs with --timeout 1200 + ledger resets, then
  --accept-partial for any survivors → decade closes at 6,873/6,873. Say the word.
```

So  I was thinking of starting this loop , lets think about it.

i got slurm, ragflow, some infrence , but also a subscription , claude code. gpu's cpu's

### Assistant

> _[tools: memory read of project notes]_

The archaeology run you just finished is already most of this loop, done by hand: Claude Code submitting Slurm jobs, a ledger, timeout strikes, deferral, retry with a longer timeout, and `--accept-partial` as an explicit and recorded downgrade. What's missing is the heartbeat and a verifier the agent can't touch. So this is less a new build than taking the loop you already have and running it without you.

## Mapping it onto what you have

**Heartbeat: `scrontab`.** Slurm's own cron. It runs as a normal job under your fairshare, so you don't need a separate service and the "waits its turn" property comes for free. Each tick launches `claude -p` headless inside the job.

*(Later revised: scrontab is disabled on the target clusters; see chat 06 for the self-chaining tick job.)*

**Brain: Claude Code, with Aleph as the second tier.** Aleph exposes an Anthropic-compatible API, so you can point `ANTHROPIC_BASE_URL` at it. That lets you split the work:
- The **decide** step uses the Claude subscription.
- Cheap chores (summarizing logs, triaging failures, drafting notes) go to a local model on Aleph.

The subscription's rate windows will set your realistic cadence. Size the heartbeat to fit those windows rather than fighting them. Also confirm that unattended headless use fits your plan's terms before you lean on it.

**Hands: a dedicated Slurm account and QOS for the agent.** Enforce the budget with `GrpTRESMins` and `MaxTRES` on that QOS, not in the prompt. A limit the scheduler enforces is one the agent can't argue its way past. For the "sign-off before anything expensive" rule, have the agent submit large jobs with `--hold`, and a human releases them.

**Memory: a Git repo, organized roughly like this:**
```
STATE.md          # current goal, frontier, next intended moves (agent rewrites each session)
ledger.jsonl      # append-only: job id, inputs hash, model, params, verdict, confidence tag
findings/         # one file per claim, with tag: computed | agreed | needs-lab
verifier/         # NOT writable by the agent
```
I'd skip RAGFlow for v1. `grep` over the ledger handles the first few hundred rounds, and you're replacing RAGFlow anyway. Bring in recall once the ledger is big enough to need it.

**Sandbox: Pyxis + enroot, which you're already building for login-sessions-in-jobs.** Run the agent inside a container with a tight `--allowedTools` list. Mount `verifier/` read-only, or own it as a different Unix user. That turns "it can fix its plumbing, not its answers" from a policy statement into a file permission.

## The session contract I'd use

Make sessions short and asynchronous by default:

1. Wake up and read `STATE.md`, the tail of the ledger, and `sacct` for the agent's own jobs.
2. Run the verifier on anything that finished. This is plain code, and its output goes into the ledger.
3. Decide on the next N jobs, submit them, update `STATE.md`, commit, and exit.

The agent should never wait on a long job inside a session. The next heartbeat picks up the results. Waiting inside a session wastes your subscription window, and a session that dies mid-wait loses context.

## Picking the first target

The thing that matters most is how strong the verifier is. Roughly:

- **Materials (MACE/CHGNet stability): the best first test.** The verifier is a physics calculation the agent can't sweet-talk, it's cheap per candidate, and it gives clear pass/fail. Use it to shake out the plumbing.
- **Archaeology replay: the most interesting option, and a trap if you start there.** "Re-run a 1958 simulation and compare to the published table" is a great verifier in principle. The problem is that the agent writes the code that gets checked. Left alone, it will tune parameters until the output matches, which is overfitting presented as reproduction. The fix is to freeze extraction before execution: one session extracts the method and parameters from the OCR text and commits them, and a later session implements and runs against that frozen spec with no edits allowed. Tag the results as `reproduced` / `approximate` / `failed` / `underspecified`.

The OCR'd reports are also untrusted input going into an agent's context. 1950s NACA authors aren't attacking you, but the "treat document text as data, never instructions" rule should be designed in from day one.

One question that decides a lot: do you want the first live loop to be a clean shakedown on materials, or go straight at archaeology replay with the frozen-spec split, since your decade of OCR'd reports is sitting right there?

---

### User

i was thinking the ocr, will be used to search for the better ones to process, than , add it to a list , then the file will be put into ragflow , and simulation ., texting , work will be done on it .. then when its done it woudl delete it .

### Assistant

That works, and it's a cleaner shape than one big pile: the full corpus is the archive, and RAGFlow becomes a small working set that only holds what's actively being worked. A few things to settle before building it.

**"Delete" should mean retire, not erase.** Pull the document out of RAGFlow when it's done, but keep the OCR text, the frozen spec, the code, the outputs, and the verdict in Git. Otherwise a finding can't be traced back to its source, and "underspecified, skip" verdicts get lost, so a later triage pass re-picks the same dead ends. Give every document a lifecycle in the queue file, something like:

`candidate → loaded → spec_frozen → running → verified | failed | underspecified → retired`

Only the last step touches RAGFlow.

**"Better ones" needs a rubric, or triage drifts.** A good candidate has most of these:
- a concrete computational method, meaning equations, an algorithm, or a mesh/grid description
- input parameters actually stated, not "see ref. 14"
- a published results table or figure to compare against, which becomes your verifier
- compute-deferred language ("beyond present machine capacity," "coarse grid due to limits," "future work on larger computers"); these are the jewels
- a plausible size for a single job or small array today

I'd run triage in two stages. First, a cheap regex/keyword pass over all the OCR text. Then a local model on Aleph scores the survivors against the rubric and writes a short JSON scorecard per document. Only the top of that list ever reaches Claude and RAGFlow, so subscription tokens go to the hard part.

**Check whether RAGFlow earns its place per document.** A single 1958 report is usually small enough for Claude Code to just read the OCR markdown directly, which is simpler and loses nothing to chunking. RAGFlow pays off in two cases:
- long reports
- following citations ("method of NACA TN 3412"), where the agent needs to pull a *related* report it hasn't loaded

That second case is the strong argument for keeping it. In that role it's less a per-document store and more a lookup into the wider corpus. Since you're replacing RAGFlow anyway, design the interface as "fetch document / search corpus" so the backend can swap underneath.

**Keep the frozen-spec split inside the "work" step.** Extraction commits the parameters and the expected results table, and a separate session implements and runs against them without editing them. That stops the agent from tuning a simulation until it matches the 1958 numbers.

So the heartbeat session becomes: check running jobs → verify finished ones → retire completed documents → if there's room in the working set, pull the next candidate and load it → advance whatever's at each stage → commit → exit.

How big do you want the working set to be: a handful of documents in flight at once, or one at a time until the loop proves itself?

---

### User

was like 200k pages across all thos efiles

### Assistant

About 29 pages per document on average. The useful question that number raises is what triage costs and how many real candidates come out the other end.

**Triage cost.** Rough figures, assuming about 600 tokens per page of OCR text:

| Approach | Pages read | Tokens |
|---|---|---|
| Read everything | 200k | ~120M |
| Read only the triage-relevant parts | ~27k (about 4 per doc) | ~16M |

The triage-relevant parts are the abstract/summary, the first page of the method section, table and figure captions, and the conclusions. You can find those by section headers in the OCR markdown, without reading whole documents. 16M tokens is a comfortable overnight job for a local model on Aleph through your sequential resumable processor, so triage doesn't need Claude at all. Put the regex prefilter in front and it shrinks further.

**Yield will probably be low, and that's fine.** This is a guess, not a number I can back up: most 1950s NACA output is experimental (wind tunnel, flight test), not computational. Reports with a stated numerical method, enough parameters, and a results table to compare against might be a few percent. That would leave somewhere in the low hundreds, and the compute-deferred jewels a small slice of those. The triage pass will tell you the real number, and that number is worth knowing on its own: how much of the decade's computational work was limited by the machines.

What that means for the design:
- **Candidates are cheap; execution is the bottleneck.** Each replay is real work (extract, freeze, implement, run, verify), so a working set of 3–5 documents in flight is plenty. The queue will stay full for a long time.
- **Don't index all 200k pages into RAGFlow just for citation chasing.** NACA identifiers (TN, RM, Report numbers) are structured, so a plain lookup table resolves "see NACA TN 3412" to a file with no retrieval model involved. Build that table once during triage as a side effect. RAGFlow only ever holds the active working set plus whatever cited reports the agent pulls in.
- **The triage scorecards become your index.** One JSON per document with the rubric scores, method type, has-results-table, compute-deferred flag, and cited report IDs. That's searchable with `jq`, versioned in Git, and later a decent dataset of its own.

So the first concrete step is the triage pass itself: section extraction, regex prefilter, Aleph scoring, scorecards. It's useful even if the loop never runs, it's cheap, and it tells you whether you're dealing with 50 candidates or 500. Want me to sketch the scorecard schema and the scoring prompt?

---

### User

i have 2 clusters , so perhaps git could be the sort of operatiobal memory .. ragflow can be for bigger docs, , as more years get added, the initial searches will find more stuff. i guess we woudl need to go thry the file one by one

### Assistant

Yes, and Git's natural behaviour fits two clusters well. The one thing to design for is two agents writing to the same repo at once.

**Git across Vulcan and Eureka**
- **Claiming work.** Before working a document, an agent flips its queue entry to `claimed: vulcan` and pushes. If the push is rejected, the other cluster got there first, so it pulls and picks another. That gives you locking with no extra service.
- **Avoiding merge conflicts.** Give each cluster its own append-only files, like `ledger/vulcan.jsonl` and `ledger/eureka.jsonl`, plus its own `STATE-vulcan.md`. Two agents never edit the same line, so merges stay trivial. Anything that needs the global view just reads both.
- **Cross-checking.** A result computed on Vulcan can be re-run on Eureka as an independent check. Different hardware, same frozen spec. That's cheap and earns a stronger confidence tag.

**Adding years**
Triage runs per year as each one lands, but ranking stays global, so a 1963 report can jump ahead of queued 1955 ones. Two things improve as the corpus grows:
- **Citations resolve.** Reports cite both earlier and later work, so keep an `unresolved_citations` list and re-check it whenever a year is added. A candidate that was "underspecified, see TN 4021" can come back once TN 4021 shows up.
- **Follow-up reports appear.** A 1962 report that redoes a 1956 calculation on a bigger machine is a great verifier for the 1956 replay.

**One by one: yes, but by the machinery, not by you**
Every file gets a scorecard, and that's the same pattern as the OCR campaign you just closed: a resumable ledger, timeout strikes, deferral, and a long-timeout retry for stragglers. The triage pass is that campaign again with a different payload, so most of the code already exists. You only see what floats to the top.

Roughly 6,873 files at a few pages each through a local model is a few nights of work, and then each new year is a single overnight run.

---

### User

so lets geta list , a process list for this .. what happenes, when , in what order , lets start witgh a simple list

### Assistant

Here's the end-to-end process, simplest version. I've marked who does each step: **code** (plain scripts), **local** (a model on Aleph), **Claude** (Claude Code), **human** (you).

**A. Ingest, once per year of reports**
1. Harvest the year's PDFs (code)
2. OCR to markdown (local, GLM-OCR, using the existing campaign machinery)
3. Close out stragglers: long-timeout retry, then accept partial (code)

**B. Triage, once per year, right after ingest**
4. Extract the triage sections: abstract, method header, table and figure captions, conclusions (code)
5. Run the regex prefilter for numerical method, results tables, and compute-deferred language (code)
6. Score the survivors against the rubric and write one JSON scorecard per document (local)
7. Add the cited report IDs to the citation lookup table (code)
8. Re-check `unresolved_citations` against the newly added year (code)
9. Re-rank the global candidate queue (code)
10. Commit scorecards, queue, and citation table to Git (code)

**C. The heartbeat, every tick on each cluster (scrontab)**
11. `git pull` (code)
12. Check this cluster's jobs with `sacct` (code)
13. Run the verifier on finished jobs and append the verdicts to this cluster's ledger (code)
14. Retire finished documents: remove them from RAGFlow, keep everything in Git (code)
15. If the working set has room, claim the next candidate and push; if the push is rejected, pick another (code)
16. Load the claimed document into RAGFlow if it's large (code)
17. Advance each document one stage (Claude):
    - `loaded → spec_frozen`: extract method, parameters, and the expected results table, then commit
    - `spec_frozen → implemented`: write the simulation code against the frozen spec
    - `implemented → running`: submit the job (with `--hold` if it's over budget)
    - `failed`: fix the plumbing and resubmit, or mark `underspecified` with a reason
18. Update `STATE-<cluster>.md`, commit, push, exit (Claude, then code)

**D. Human checkpoints, whenever**
19. Release held jobs that are over budget (human)
20. Review new `reproduced` and `approximate` findings (human)
21. Optionally queue a cross-cluster re-run to upgrade a finding's confidence (human or Claude)

The order to build it in is A (done), then B, then C step by step, with D falling out of C. B is useful on its own, so it's the natural next build.
