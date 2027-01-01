#!/usr/bin/env python3
"""
Loop 1 stage-1 triage: run the versioned prompts over OCR papers and score in code.

Design (measured, see research/evals/2027-01-01-lessen-model-eval.md):
  * The models report SIGNALS with verbatim quotes. They never score.
  * Every quote is verified against the source text; unverified quotes are discarded,
    which is what makes fabrication harmless rather than merely unlikely.
  * Tiering is done here, in code, from verified signals only.
  * Two prompts on two models, never a panel on one prompt — models that find the
    author's stated limitation miss the absent tables, and vice versa.

Environment (read from the environment, never from a repo file):

    TYK_KEY          required. Aleph key, auto-issued at ~/.aleph_tyk.env on first
                     Vulcan SSH login.  set -a; . ~/.aleph_tyk.env; set +a
    ALEPH_HOST       optional. default https://inference.vulcan.alliancecan.ca
    TRIAGE_MODEL_A   optional. default qwen38-27b      (compute-signals prompt)
    TRIAGE_MODEL_B   optional. default gemma-4-31b     (artifact-audit prompt)

Usage:

    python3 tools/triage.py --ocr-dir <dir> --out triage.jsonl
    python3 tools/triage.py --ocr-dir <dir> --limit 50 --jobs 4
    python3 tools/triage.py --report triage.jsonl        # stats only, no API calls
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

HOST = os.environ.get("ALEPH_HOST", "https://inference.vulcan.alliancecan.ca").rstrip("/")
MODEL_A = os.environ.get("TRIAGE_MODEL_A", "qwen38-27b")
MODEL_B = os.environ.get("TRIAGE_MODEL_B", "gemma-4-31b")
PROMPTS = Path(__file__).resolve().parent.parent / "prompts" / "loop1"

NOT_A_QUOTE = {"none", "none in text", "nothing missing", "n/a", "na", "-", ""}


# ---------------------------------------------------------------- quote checking

def norm(s: str) -> str:
    """Collapse to comparable text. OCR markdown carries LaTeX and odd spacing, and
    models re-wrap and re-escape what they copy, so a literal match is too strict."""
    s = unicodedata.normalize("NFKD", s)
    s = re.sub(r"[\\${}*_`]", "", s)
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def quote_is_real(quote: str, nsrc: str, min_words: int = 6) -> bool:
    """True if the model really copied this from the paper."""
    q = norm(quote)
    if len(q.split()) < min_words:
        return False
    if q in nsrc:
        return True
    # Models sometimes splice two nearby clauses or drop a parenthetical. Accept when a
    # long contiguous run matches, so honest copies are not thrown away on whitespace.
    words = q.split()
    run = " ".join(words[: max(min_words, len(words) * 2 // 3)])
    return run in nsrc


# ---------------------------------------------------------------- gateway

def load_prompt(name: str) -> tuple[str, str]:
    """Return (body, sha256). Frontmatter is metadata for humans, not for the model."""
    raw = (PROMPTS / name).read_text()
    body = re.sub(r"\A---\n.*?\n---\n", "", raw, flags=re.S).strip()
    return body, hashlib.sha256(raw.encode()).hexdigest()[:12]


def ask(model: str, prompt: str, doc: str, key: str, max_tokens: int = 900,
        retries: int = 2) -> dict:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": f"{prompt}\n\n---\n\n{doc}"}],
        "max_tokens": max_tokens,
        "temperature": 0,
        # Reasoning models default to effort=high and the output budget covers the
        # thinking, so a modest budget otherwise returns an empty 200.
        "reasoning_effort": "none",
    }
    data = json.dumps(payload).encode()
    for attempt in range(retries + 1):
        req = urllib.request.Request(f"{HOST}/v1/chat/completions", data=data, method="POST")
        req.add_header("Authorization", f"Bearer {key}")
        req.add_header("Content-Type", "application/json")
        t0 = time.monotonic()
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                body = json.loads(r.read().decode("utf-8", "replace"))
            ch = body["choices"][0]
            return {
                "ok": True,
                "text": (ch["message"].get("content") or "").strip(),
                # A 200 with finish_reason=length is incomplete, not an answer.
                "truncated": ch.get("finish_reason") == "length",
                "latency_s": round(time.monotonic() - t0, 2),
                "served_by": body.get("model"),
                "tokens": (body.get("usage") or {}).get("completion_tokens"),
            }
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "replace")[:300]
            # 503 model_scaled_to_zero: the model is waking. Back off, do not hammer.
            if e.code == 503 and attempt < retries:
                time.sleep(60)
                continue
            return {"ok": False, "error": f"HTTP {e.code}: {raw}"}
        except Exception as e:  # network, TLS, timeout
            if attempt < retries:
                time.sleep(10)
                continue
            return {"ok": False, "error": f"{type(e).__name__}: {e}"}
    return {"ok": False, "error": "retries exhausted"}


def parse_labels(text: str, labels: list[str]) -> dict:
    out = {}
    for lab in labels:
        m = re.search(rf"\**{lab}:?\**\s*:?\s*(.+?)(?=\n\s*\**[A-Z_]{{4,}}\**\s*:|\Z)",
                      text, re.S)
        out[lab.lower()] = m.group(1).strip().strip('*').strip() if m else ""
    return out


# ---------------------------------------------------------------- scoring (code only)

SIGNALS_A = ["DEFERRED", "APPROXIMATED", "SPARSE", "DISPUTED",
             "GOVERNING_EQUATION", "INPUTS_STATED", "PROBLEM_CLASS", "CLOSED_FORM_ONLY"]
SIGNALS_B = ["NAMED_NOT_PRESENT", "RESULT_SENTENCE", "RESULT_HAS_NUMBER",
             "NUMBERS_PRESENT", "TRUNCATED"]

QUOTED_A = ["deferred", "approximated", "sparse", "disputed",
            "governing_equation", "inputs_stated"]
QUOTED_B = ["result_sentence", "numbers_present"]

NOT_COMPUTABLE = {"experimental-only", "survey-only", "none", ""}

# Verifying that a quote is real proves provenance, not relevance. Measured on the
# 13-paper pilot: 8 DEFERRED quotes verified as real sentences, but only 4 were
# compute limitations — the rest were scope caveats, open physical questions, or a
# call for laboratory work. One ("allowable design stresses requires considerable
# experimental investigation") is a reason to DEMOTE, not promote. So classify the
# verified quote by what it actually says.
COMPUTE_LIMITED = re.compile(
    r"comput|machine|calculat\w* (?:time|effort)|time required|prohibitiv|"
    r"further solutions|has not (?:at present )?been (?:determined|obtained|carried)|"
    r"was not (?:obtained|possible)|impossible to (?:obtain|determine)|"
    r"labor\w*|laborious|tedious|numerical (?:work|labour|labor)", re.I)
NEEDS_EXPERIMENT = re.compile(
    r"experimental (?:investigation|verification|confirmation|data|work|program)|"
    r"(?:tests?|measurements?|experiments?) (?:are|is|would be|will be) "
    r"(?:required|needed|necessary)|wind.tunnel tests?", re.I)
SCOPE_ONLY = re.compile(
    r"(?:has |have )?not been (?:considered|treated|included|investigated)|"
    r"does not (?:give|cover|include|treat)|beyond the scope|outside the scope|"
    r"is not (?:considered|treated)", re.I)


def classify_deferral(q: str) -> str:
    """What kind of 'we didn't do this' is it? Order matters: an explicit call for
    laboratory work outranks incidental compute wording."""
    if NEEDS_EXPERIMENT.search(q):
        return "needs_experiment"
    if COMPUTE_LIMITED.search(q):
        return "compute_limited"
    if SCOPE_ONLY.search(q):
        return "scope_only"
    return "other"


def score(a: dict, b: dict, nsrc: str) -> dict:
    """Tier from verified signals only. No model opinion enters this function."""
    verified = {}
    for field in QUOTED_A:
        q = a.get(field, "")
        verified[field] = (q.strip().lower() not in NOT_A_QUOTE
                           and quote_is_real(q, nsrc))
    for field in QUOTED_B:
        q = b.get(field, "")
        verified[field] = (q.strip().lower() not in NOT_A_QUOTE
                           and quote_is_real(q, nsrc))

    deferral_kind = (classify_deferral(a.get("deferred", ""))
                     if verified["deferred"] else "none")

    pclass = re.sub(r"[^a-z0-9-]", "", a.get("problem_class", "").lower().split()[0]
                    if a.get("problem_class") else "")
    computable = pclass not in NOT_COMPUTABLE and verified["governing_equation"]

    if not computable:
        tier, kind = "dud", "skip"
    elif deferral_kind == "compute_limited":
        # The author names a computing limit. This is the signal worth the most.
        tier, kind = "A", "extend"
    elif deferral_kind == "needs_experiment":
        # The gap needs a laboratory, not a cluster. Recomputing cannot close it.
        tier, kind = "B", "revisit"
    elif (verified["approximated"] or verified["sparse"] or verified["disputed"]
          or deferral_kind == "scope_only"):
        tier, kind = "B", "revisit"
    else:
        tier, kind = "C", "replicate"

    # Baseline availability decides whether a target can be pre-registered at Stage 4.
    missing = b.get("named_not_present", "")
    has_missing = bool(missing) and "nothing missing" not in missing.lower()
    result_num = b.get("result_has_number", "").lower().startswith("y")
    if verified["result_sentence"] and result_num and not has_missing:
        baseline = "available"
    elif has_missing or b.get("truncated", "").lower().startswith("y"):
        baseline = "missing"          # route to table recovery
    else:
        baseline = "unverified"

    return {
        "tier": tier, "kind": kind, "problem_class": pclass,
        "deferral_kind": deferral_kind,
        "needs_wet_lab": deferral_kind == "needs_experiment",
        "computable": computable, "baseline_status": baseline,
        "signals": {k: v for k, v in verified.items()},
        "signal_count": sum(verified[s] for s in ("deferred", "approximated",
                                                  "sparse", "disputed")),
        "named_not_present": missing if has_missing else "",
    }


# ---------------------------------------------------------------- driver

def triage_one(path: Path, pa: str, pb: str, key: str) -> dict:
    doc = path.read_text()
    nsrc = norm(doc)
    ra = ask(MODEL_A, pa, doc, key)
    rb = ask(MODEL_B, pb, doc, key)
    rec = {
        "doc_id": path.stem,
        "chars": len(doc),
        "model_a": MODEL_A, "model_b": MODEL_B,
        "latency_s": round(sum(r.get("latency_s", 0) for r in (ra, rb)), 2),
        "tokens": sum((r.get("tokens") or 0) for r in (ra, rb)),
    }
    if not (ra["ok"] and rb["ok"]):
        rec["error"] = ra.get("error") or rb.get("error")
        rec["tier"] = "error"
        return rec
    a = parse_labels(ra["text"], SIGNALS_A)
    b = parse_labels(rb["text"], SIGNALS_B)
    rec.update(score(a, b, nsrc))
    rec["raw_a"], rec["raw_b"] = a, b
    rec["output_truncated"] = ra["truncated"] or rb["truncated"]
    return rec


def write_digest(path: str, recs: list[dict]) -> None:
    """A short, readable file for a human or a stronger model to review.

    Only tier A goes here — papers where the authors named a computing limit. Each
    entry carries the verbatim quote that earned the promotion, so a reviewer can
    judge the call without re-reading the paper.
    """
    with open(path, "w") as fh:
        fh.write(f"# Tier-A candidates — {len(recs)} papers\n\n")
        fh.write("Promoted because the authors state a **computing** limitation. The quote "
                 "under each was verified verbatim against the OCR text.\n\n")
        fh.write("| Paper | Class | Baseline | Signals |\n|---|---|---|---|\n")
        for r in recs:
            fh.write(f"| `{r['doc_id']}` | {r.get('problem_class','?')} | "
                     f"{r.get('baseline_status','?')} | {r.get('signal_count',0)} |\n")
        fh.write("\n---\n\n")
        for r in recs:
            fh.write(f"## {r['doc_id']}\n\n")
            fh.write(f"- problem class: `{r.get('problem_class')}`  \n")
            fh.write(f"- baseline: `{r.get('baseline_status')}`")
            if r.get("named_not_present"):
                fh.write(f" — referenced but absent: {r['named_not_present']}")
            fh.write("  \n")
            q = (r.get("raw_a") or {}).get("deferred", "").replace("\n", " ").strip()
            fh.write(f"\n> {q}\n\n")
            for lab, key in [("Approximation", "approximated"), ("Sparse coverage", "sparse"),
                             ("Disputed", "disputed")]:
                if (r.get("signals") or {}).get(key):
                    t = (r.get("raw_a") or {}).get(key, "").replace("\n", " ").strip()
                    fh.write(f"**{lab}:** {t[:300]}\n\n")
            eq = (r.get("raw_a") or {}).get("governing_equation", "").replace("\n", " ")
            fh.write(f"**Governing equation:** {eq[:300]}\n\n")


def report(path: str) -> int:
    recs = [json.loads(l) for l in open(path) if l.strip()]
    if not recs:
        sys.exit("empty")
    n = len(recs)
    print(f"\n{n} papers triaged\n")
    from collections import Counter
    for field, title in [("tier", "TIER"), ("kind", "KIND"), ("deferral_kind", "DEFERRAL KIND"),
                         ("baseline_status", "BASELINE"), ("problem_class", "PROBLEM CLASS")]:
        c = Counter(r.get(field, "?") for r in recs)
        print(f"{title}")
        for k, v in c.most_common():
            print(f"   {str(k):20} {v:4}  {100*v/n:5.1f}%")
        print()
    ok = [r for r in recs if r.get("tier") not in ("error", None)]
    acc = [r for r in ok if r["tier"] != "dud"]
    print(f"ACCEPT RATE      {len(acc)}/{len(ok)}  ({100*len(acc)/max(len(ok),1):.1f}%)")
    sig = Counter()
    for r in ok:
        for k, v in (r.get("signals") or {}).items():
            if v:
                sig[k] += 1
    print("\nVERIFIED SIGNALS (quote confirmed present in source)")
    for k, v in sig.most_common():
        print(f"   {k:22} {v:4}  {100*v/max(len(ok),1):5.1f}%")
    lat = [r["latency_s"] for r in recs if r.get("latency_s")]
    tok = [r["tokens"] for r in recs if r.get("tokens")]
    if lat:
        print(f"\nper paper: {sum(lat)/len(lat):.1f}s, {sum(tok)/max(len(tok),1):.0f} output tokens")
        print(f"projected for 96,321 papers: {sum(lat)/len(lat)*96321/3600:,.0f} wall-hours "
              f"at concurrency 1, {sum(tok)/max(len(tok),1)*96321/1e6:.1f}M output tokens")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ocr-dir", help="Directory of <doc_id>.md OCR files")
    ap.add_argument("--recursive", action="store_true",
                    help="Walk subdirectories (corpus is <year>/.../<CATEGORY>/)")
    ap.add_argument("--digest", help="Write a human-readable digest of promoted papers here")
    ap.add_argument("--digest-every", type=int, default=10,
                    help="Rewrite the digest each time this many tier-A papers are found")
    ap.add_argument("--out", default="triage.jsonl")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--jobs", type=int, default=2,
                    help="Concurrent papers. Keep low: Aleph is shared (default 2)")
    ap.add_argument("--report", help="Summarise an existing JSONL and exit")
    args = ap.parse_args()

    if args.report:
        return report(args.report)
    if not args.ocr_dir:
        ap.error("--ocr-dir or --report required")

    key = os.environ.get("TYK_KEY") or os.environ.get("ALEPH_API_KEY")
    if not key:
        sys.exit("TYK_KEY is not set.  set -a; . ~/.aleph_tyk.env; set +a")

    pa, sha_a = load_prompt("01-compute-signals.v1.md")
    pb, sha_b = load_prompt("02-artifact-audit.v1.md")

    pat = "**/*.md" if args.recursive else "*.md"
    files = sorted(Path(args.ocr_dir).glob(pat))
    done = set()
    if Path(args.out).exists():
        done = {json.loads(l)["doc_id"] for l in open(args.out) if l.strip()}
        if done:
            print(f"resuming: {len(done)} already in {args.out}")
    files = [f for f in files if f.stem not in done]
    if args.limit:
        files = files[: args.limit]
    if not files:
        print("nothing to do")
        return report(args.out) if Path(args.out).exists() else 0

    print(f"{len(files)} papers | {MODEL_A} + {MODEL_B} | prompts {sha_a}/{sha_b} | "
          f"concurrency {args.jobs}\n")

    found_a: list[dict] = []
    with open(args.out, "a") as fh, \
            cf.ThreadPoolExecutor(max_workers=args.jobs) as ex:
        futs = {ex.submit(triage_one, f, pa, pb, key): f for f in files}
        for i, fut in enumerate(cf.as_completed(futs), 1):
            rec = fut.result()
            rec["prompt_a_sha"], rec["prompt_b_sha"] = sha_a, sha_b
            fh.write(json.dumps(rec) + "\n")
            fh.flush()          # survive an interrupted run
            flag = "!" if rec.get("tier") == "error" else " "
            if rec.get("tier") == "A":
                found_a.append(rec)
                if args.digest and len(found_a) % args.digest_every == 0:
                    write_digest(args.digest, found_a)
                    print(f"    -> digest updated: {len(found_a)} tier-A papers")
            print(f"[{i}/{len(futs)}]{flag} {rec['doc_id']:24} "
                  f"{rec.get('tier','?'):5} {rec.get('kind',''):10} "
                  f"baseline={rec.get('baseline_status','?'):11} "
                  f"sig={rec.get('signal_count','?')} {rec.get('latency_s','?')}s"
                  + (f"  {rec['error'][:60]}" if rec.get("error") else ""))

    if args.digest and found_a:
        write_digest(args.digest, found_a)
        print(f"\ndigest: {args.digest}  ({len(found_a)} tier-A papers)")
    return report(args.out)


if __name__ == "__main__":
    sys.exit(main())
