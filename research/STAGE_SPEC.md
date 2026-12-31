# Stage Spec — execution contract for the agentic stages

Status: proposal, Dec 30 2026. Implements `MASTER_PLAN.md` §4 as concrete runs.
Does not replace it; where the two disagree, the master plan wins and this file is wrong.

Purpose: say exactly what each stage is, which model runs it, what tools it may touch,
and what it must write. Everything here is `claude -p` or an equivalent headless run
against an OpenAI/Anthropic-compatible endpoint, wrapped in deterministic shell.

---

## 1. The one real conflict, and how it resolves

The master plan puts the plan (`card.md`) at **Stage 4**, inside Loop 2, after a worker
has claimed the paper, and hash-locks it via R3 before any solver code is written. The
proposal to make the seeder the planning phase moves that earlier.

Both are right about different things, and collapsing them would break the invariant:

- **Ranking needs a plan.** A yes/no triage cannot order a queue. To decide *whether this
  is worth doing and what it is worth doing*, the seeder has to form a view of the
  approach. That is a plan, and it belongs in the seed.
- **Pre-registration needs a lock.** The whole anti-overfitting guarantee is that the
  target is frozen, by hash, before the solver exists, and that the independent second
  solve cannot see what number it is aiming at.

**Resolution — two artifacts, not one:**

| Artifact | Written | Contains | Locked? |
|---|---|---|---|
| `plan.md` | Loop 1, seed time | Approach, solver tier, which equations/tables, why it's computable, what it would take, ranking score | No — advisory, may be revised |
| `card.md` | Loop 2, Stage 4 | Pre-registered target value, comparator, tolerance, uncertainty rationale, `evidence/inputs.json` | **Yes** — `card_sha256` committed before any solver runs |

`plan.md` is an *input* to Stage 4, not a replacement for it. Stage 4 still reads the
actual PDF crops and still produces a hash-locked card. This keeps the ranking you want
and the guarantee the plan needs.

Two consequences:

1. **`plan.md` must not state a target value.** If the seed records "their Table 2 gives
   C_L = 0.47 and we should match it", that number is now in a file the second solver can
   read, and the blinding is gone before Loop 2 even starts. The seed says *where* the
   target lives ("Table 2, physical page 14"), never what it is.
2. **A stale plan is expected.** A paper claimed eight months after seeding may have a
   plan written against a solver ladder that has moved. Stage 4 may override `plan.md`;
   if it does, it records why in `card.md`. The plan is a hypothesis, not an instruction.

### Related fix: R5 is currently not blind

`MASTER_PLAN.md:219` gives R5 "Locked `card.md` + PDF crops ONLY". But `card.md` holds
the pre-registered target, so the independent second solver is shown the number it is
supposed to independently reproduce. That is the exact failure the lock exists to prevent.

**Fix:** split the card on write.

- `card.md` — method, inputs, boundary conditions, tolerance *rationale*, evidence pointers
- `card.target.json` — the target value and comparator, hashed into `card_sha256` with the rest

R5 receives `card.md` + crops. It never receives `card.target.json`. The comparison runs
in `check_physics.py` after the second solve lands. Same lock, two views.

---

## 2. Stage table

Mapping the five-stage mental model onto the master plan's ten stages. "Family" means
model family; every review gate requires `reviewer.family != author.family`.

| # | Stage | Loop | Agentic? | Settings file | Writes |
|---|---|---|---|---|---|
| 1a | Prefilter | 1 | **No** — pure code | — | `seed/<year>.rejects.jsonl` |
| 1b | Triage | 1 | Yes, cheap | `scout-triage.json` | triage verdict + quotes |
| 1c | **Plan swarm** | 1 | Yes, fan-out | `scout-plan.json` | `plan.candidates/*.md` |
| 1d | Plan merge + rank | 1 | Yes, large model | `scout-merge.json` | `plan.md`, `state.json` |
| — | R1 scout audit | 1 | Yes, other family | `review-r1.json` | `seed/<year>.r1.md` |
| 2 | Intake | 2 | Yes | `intake.json` | `intake.md`, crops |
| 3 | Questions + R2 | 2 | Yes | `questions.json` | `questions.md`, `tangent.md` |
| 4 | Card + R3 | 2 | Yes | `card.json` | `card.md`, `card.target.json`, `evidence/inputs.json` |
| 5 | Build + R4 | 2 | Yes | `build.json` | `sim/`, known-answer test |
| 6 | Run | 2 | **No** — pure solver | — | `results/`, `logs/` |
| 7 | Physics gates | 2 | **No** — pure code | — | `gates.json` |
| 8 | Verify / 2nd solve + R5 | 2 | Yes, other family | `verify.json` | `verify/`, 2nd `results/` |
| 9 | Report + R6 | 2 | Yes | `report.json` | `report.md`, `record.json` |
| 10 | CI + human gate + R7 | 2 | Partly | `review-r7.json` | `.published.json` |

Three stages have no model in them at all — 1a, 6 and 7. That is deliberate and it is
where the trust comes from. Stage 7 in particular must never be reachable by an agent.

---

## 3. Settings files and tool allowlists

One directory of settings in the repo, one file per stage, referenced by every site. This
is what stops the mid-run blocking problem: in headless mode nothing waits for a human
click, so a tool that is off the list is refused and the run continues rather than
stalling. Never rely on an interactive permission prompt in an unattended stage.

```
config/stages/
  scout-triage.json      scout-plan.json       scout-merge.json
  intake.json            questions.json        card.json
  build.json             verify.json           report.json
  review-r1.json         review-r2.json        ... review-r7.json
```

Each file sets: allowed tools, denied tools, model, endpoint, max turns, and the
working directory the stage may write to.

Allowlists, tightest first:

- **Review stages (R1–R7):** `Read`, `Grep`, `Glob` only. No `Write`, no `Edit`, no
  `Bash`. A reviewer that can edit the thing it reviews is not a reviewer. Its verdict
  goes to stdout and the shell writes it.
- **Scout stages:** `Read`, `Grep`, `Glob`, plus `Write` restricted to the paper's own
  seed directory. No `Bash`. Loop 1 never needs to execute anything.
- **Intake, Questions, Card:** read + write within the paper directory. `Bash` limited to
  `pdftoppm` and hashing. No `sbatch`.
- **Build:** read + write within `sim/`, `Bash` for compilation and the known-answer test
  only. **No `sbatch`** — building and submitting are different privileges.
- **Verify:** read + write within `verify/`, `Bash` with `sbatch`. Cannot read
  `sim/`, solver-1 logs, or `card.target.json`.
- **Report:** read everything in the paper directory except solver-1's prose chain; write
  `report.md` and `record.json`. No `Bash`.

Two rules that cut across all of them:

1. **No stage gets `git`.** Commits are made by the deterministic wrapper, not by a model.
   This is what keeps one-writer-per-file true and keeps the lease logic out of a model's
   hands.
2. **No stage gets network tools except the endpoint it is calling.** Stage 1b/1c may
   call OpenAlex through a wrapper script with a fixed query shape; nothing else reaches
   the internet.

---

## 4. The plan swarm (Stage 1c)

Since the Aleph gateway presents an Anthropic-compatible API, `claude -p` can be pointed
straight at it per-run with a base-URL and model override. No special fan-out machinery
is needed — the swarm is N ordinary headless runs in parallel, each on a different free
model, each writing one file.

```
for model in <free models>; do
  ANTHROPIC_BASE_URL=<aleph>/v1 \
  claude -p --settings config/stages/scout-plan.json \
            --model "$model" \
            "$(cat prompts/plan.md)" \
            > plan.candidates/$model.md &
done
wait
```

Then Stage 1d merges. Points that matter:

- **Cap the fan-out by paper, not by day.** Twenty candidates per paper is already past
  the point of diminishing returns; 5–8 distinct families beats 20 runs of near-duplicates.
- **Free tokens are not free GPU.** Aleph capacity is shared with real users. The swarm
  runs at low priority and must back off on queue depth, per the good-HPC-citizenship rule
  in `MASTER_PLAN.md` §4.2.5.
- **Record which model wrote which candidate.** `record.json` carries the full list, not
  just the merged output, so R7 can later tell which families produce plans that survive.

### Where bouncing models off each other helps, and where it hurts

This distinction is load-bearing and easy to get backwards:

- **Planning — bounce freely.** More independent proposals genuinely produce better plans,
  and a large model merging them produces better still. Stage 1c/1d is built for this.
- **Reviewing — never bounce.** `DESIGN_HISTORY.md` §6.3 cites AgentReview showing that
  discussion rounds between reviewers cause herding and leniency. R1–R7 are strictly
  independent, no shared discussion, no visibility of each other's verdicts. A review
  round that converges because the reviewers talked is worth nothing.

So: converge at plan time, stay isolated at review time.

---

## 5. Commit discipline

Every write or edit inside a claimed paper gets committed, so the full history of attempts
survives — including the failures, which are the interesting part. But:

- Commits happen on the **login/coordinator side**, never inside a compute job
  (`MASTER_PLAN.md` §4.2.3). The compute job writes to its declared scratch directory; the
  finish step validates and commits.
- The wrapper commits, not the model (§3, rule 1).
- **Re-check the lease token at acceptance, not only at claim.** A worker that hit walltime
  can come back after its paper was reassigned and push over the live worker's results.
  `REVIEW_FINDINGS.md` flags this. The merge step must verify that the token in
  `state.json` still matches the token this worker holds, and abort if not.

---

## 6. Publication (Stage 10)

Per `research/PUBLICATION_AND_TEMPLATING.md`:

- Pages site: automatic on merge to main.
- Zenodo: **sandbox** on every CI run; production deposit is capped and promoted by hand.
  A DOI cannot be deleted.
- ReScience C and arXiv: never automated. One or two ReScience C submissions a year,
  hand-written, from the strongest discrepancy findings.

---

## 7. Open

- Whether `plan.md` should be re-validated when a paper is claimed long after seeding, or
  simply allowed to be overridden by Stage 4 (currently the latter).
- Whether R1's stratified audit can run on the swarm's free models, or needs a large model
  to be worth anything.
- The exact back-off signal for Aleph queue depth.
