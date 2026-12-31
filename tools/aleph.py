#!/usr/bin/env python3
"""
Talk to Aleph models from the command line, one at a time or as a panel.

Built for the review stages in MASTER_PLAN §4.3: get several independent model
families to look at the same artifact without seeing each other's answers, which
is the isolation those gates require.

Key comes from the environment, never from a repo file:

    set -a; . ~/.aleph_tyk.env; set +a     # exports TYK_KEY
    python3 tools/aleph.py models
    python3 tools/aleph.py ask qwen38-27b "What is 17 times 19?"
    python3 tools/aleph.py panel "Is this reasoning sound?" --file card.md
    python3 tools/aleph.py panel "Review this" --file report.md --json out.json

Defaults to the always-on models only. Waking a sleeping model takes a GPU slot
that other Vulcan users may need, so --include-sleeping is opt-in.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

HOST = os.environ.get("ALEPH_HOST", "https://inference.vulcan.alliancecan.ca")

# Always-on chat models with enough capability to be worth asking. Ordered so the
# default panel spans distinct families, which is what reviewer.family != author.family needs.
DEFAULT_PANEL = ["qwen35-122b", "gpt-oss-120b", "gemma-4-31b", "qwen38-27b"]

REDACT = re.compile(r"(eyJ[A-Za-z0-9_\-]{10,}|sk-[A-Za-z0-9_\-]{6,}|Bearer\s+\S+)")


def scrub(t: str) -> str:
    return REDACT.sub("[REDACTED]", t)


def key() -> str:
    k = (os.environ.get("TYK_KEY") or os.environ.get("ALEPH_API_KEY")
         or os.environ.get("OPENAI_API_KEY"))
    if not k:
        sys.exit("No key. Run:  set -a; . ~/.aleph_tyk.env; set +a")
    return k


def call(path: str, payload: dict | None = None, timeout: int = 600) -> tuple[int, object]:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(f"{HOST}{path}", data=data,
                                 method="POST" if data else "GET")
    req.add_header("Authorization", f"Bearer {key()}")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read().decode("utf-8", "replace")
            try:
                return r.status, json.loads(body)
            except json.JSONDecodeError:
                return r.status, scrub(body)
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(raw)
        except json.JSONDecodeError:
            return e.code, scrub(raw)[:500]
    except Exception as e:
        return 0, f"{type(e).__name__}: {scrub(str(e))}"


def catalogue(include_sleeping: bool = False, kind: str = "chat") -> list[dict]:
    status, body = call("/v1/models?all=true")
    if status != 200 or not isinstance(body, dict):
        sys.exit(f"/v1/models failed ({status}): {str(body)[:200]}")
    rows = [m for m in body.get("data", []) if isinstance(m, dict)]
    if kind:
        rows = [m for m in rows if m.get("type") == kind]
    if not include_sleeping:
        rows = [m for m in rows if m.get("availability") == "ready"]
    return sorted(rows, key=lambda m: m.get("id", ""))


def ask(model: str, prompt: str, *, system: str | None = None, max_tokens: int = 4096,
        effort: str = "none", temperature: float = 0.0,
        retries: int = 2) -> dict:
    """One chat call. Handles cold starts: a sleeping model answers 503 with
    model_scaled_to_zero and a hint, so wait and retry rather than calling it dead."""
    msgs = ([{"role": "system", "content": system}] if system else []) + \
           [{"role": "user", "content": prompt}]
    payload = {"model": model, "messages": msgs, "max_tokens": max_tokens,
               "temperature": temperature}
    if effort:
        # Reasoning models default to effort=high and the output budget covers the
        # thinking, so a small budget can return an empty 200. "none" turns it off.
        payload["reasoning_effort"] = effort

    for attempt in range(retries + 1):
        t0 = time.monotonic()
        status, body = call("/v1/chat/completions", payload)
        elapsed = time.monotonic() - t0

        if status == 503 and isinstance(body, dict):
            err = (body.get("error") or {})
            code = err.get("code", "")
            msg = err.get("message", "")
            if "scaled_to_zero" in str(code) or "starting" in str(err.get("type", "")):
                if attempt < retries:
                    wait = 60
                    print(f"    {model}: cold start, waiting {wait}s ({msg[:70]})",
                          file=sys.stderr)
                    time.sleep(wait)
                    continue
            return {"model": model, "status": status, "error": msg or str(body)[:300],
                    "latency_s": round(elapsed, 2)}

        if status != 200 or not isinstance(body, dict):
            return {"model": model, "status": status, "error": str(body)[:400],
                    "latency_s": round(elapsed, 2)}

        try:
            choice = body["choices"][0]
            text = choice["message"].get("content") or ""
            reasoning = choice["message"].get("reasoning_content") or ""
        except (KeyError, IndexError, TypeError):
            return {"model": model, "status": status,
                    "error": f"unexpected shape: {json.dumps(body)[:250]}",
                    "latency_s": round(elapsed, 2)}

        usage = body.get("usage") or {}
        finish = choice.get("finish_reason")
        out = {
            "model": model,
            "served_by": body.get("model"),
            "status": 200,
            "latency_s": round(elapsed, 2),
            "finish_reason": finish,
            # A 200 with finish_reason=length is incomplete, not an answer.
            "truncated": finish == "length",
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
            "text": text.strip(),
        }
        if reasoning:
            out["reasoning_chars"] = len(reasoning)
        if body.get("resources"):
            out["resources"] = body["resources"]
        return out

    return {"model": model, "status": 0, "error": "exhausted retries"}


def cmd_models(args) -> int:
    rows = catalogue(args.include_sleeping, kind=None if args.all else "chat")
    print(f"{'id':34} {'type':14} {'avail':10} {'ctx':>8} {'max_out':>8}  cold start")
    print("-" * 100)
    for m in rows:
        sc = m.get("scaling") or {}
        print(f"{m.get('id',''):34} {m.get('type',''):14} "
              f"{m.get('availability',''):10} {str(m.get('context_window','')):>8} "
              f"{str(m.get('max_completion_tokens','')):>8}  {sc.get('cold_start_estimate','')}")
    print(f"\n{len(rows)} models"
          + ("" if args.include_sleeping else "  (ready only; --include-sleeping for the rest)"))
    return 0


def cmd_ask(args) -> int:
    prompt = args.prompt
    if args.file:
        prompt = f"{prompt}\n\n---\n\n{open(args.file).read()}"
    r = ask(args.model, prompt, system=args.system, max_tokens=args.max_tokens,
            effort=args.effort)
    if r["status"] != 200:
        print(f"{r['model']}: FAILED ({r['status']}) {r.get('error','')}", file=sys.stderr)
        return 1
    print(r["text"])
    if r.get("truncated"):
        print(f"\n[truncated at {args.max_tokens} tokens — raise --max-tokens]",
              file=sys.stderr)
    print(f"\n[{r['model']} · {r['latency_s']}s · "
          f"{r.get('completion_tokens')} out tokens]", file=sys.stderr)
    return 0


def cmd_panel(args) -> int:
    """Ask several models the same thing, in parallel, with no cross-talk.

    Isolation matters: MASTER_PLAN §4.3 and DESIGN_HISTORY §6.3 (AgentReview) require
    reviewers not to see each other's verdicts, because discussion causes herding and
    leniency. This never shows one model another's answer.
    """
    prompt = args.prompt
    if args.file:
        prompt = f"{prompt}\n\n---\n\n{open(args.file).read()}"

    models = args.models or DEFAULT_PANEL
    if args.include_sleeping is False:
        ready = {m["id"] for m in catalogue(False)}
        skipped = [m for m in models if m not in ready]
        models = [m for m in models if m in ready]
        for m in skipped:
            print(f"  skipping {m} (not ready; --include-sleeping to wake it)",
                  file=sys.stderr)
    if not models:
        sys.exit("No ready models in the panel.")

    print(f"Asking {len(models)} models in parallel: {', '.join(models)}\n",
          file=sys.stderr)

    results = []
    with cf.ThreadPoolExecutor(max_workers=min(len(models), 4)) as ex:
        futs = {ex.submit(ask, m, prompt, system=args.system,
                          max_tokens=args.max_tokens, effort=args.effort): m
                for m in models}
        for fut in cf.as_completed(futs):
            results.append(fut.result())

    results.sort(key=lambda r: models.index(r["model"]) if r["model"] in models else 99)

    for r in results:
        print("=" * 78)
        if r["status"] != 200:
            print(f"{r['model']}  — FAILED ({r['status']})")
            print(f"  {r.get('error','')[:300]}")
            continue
        served = f" (served by {r['served_by']})" if r.get("served_by") \
            and r["served_by"] != r["model"] else ""
        print(f"{r['model']}{served}  — {r['latency_s']}s, "
              f"{r.get('completion_tokens')} tokens"
              + ("  [TRUNCATED]" if r.get("truncated") else ""))
        print("=" * 78)
        print(r["text"] or "(empty)")
        print()

    ok = [r for r in results if r["status"] == 200 and r.get("text")]
    print(f"{len(ok)}/{len(results)} answered.", file=sys.stderr)

    # Aliasing check: if two "families" resolve to one backing model, the review
    # isolation in §4.3 is satisfied on paper and violated in fact.
    backing = {}
    for r in ok:
        backing.setdefault(r.get("served_by") or r["model"], []).append(r["model"])
    for b, ms in backing.items():
        if len(ms) > 1:
            print(f"  WARNING: {', '.join(ms)} were all served by {b} — "
                  f"these are not independent reviewers.", file=sys.stderr)

    if args.json:
        with open(args.json, "w") as fh:
            json.dump({"prompt_sha": __import__("hashlib").sha256(prompt.encode()).hexdigest(),
                       "asked_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                       "models": models, "results": results}, fh, indent=2)
        print(f"  wrote {args.json}", file=sys.stderr)
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    m = sub.add_parser("models", help="List models")
    m.add_argument("--all", action="store_true", help="All types, not just chat")
    m.add_argument("--include-sleeping", action="store_true")
    m.set_defaults(func=cmd_models)

    a = sub.add_parser("ask", help="Ask one model")
    a.add_argument("model")
    a.add_argument("prompt")
    a.set_defaults(func=cmd_ask)

    p = sub.add_parser("panel", help="Ask several models the same thing, independently")
    p.add_argument("prompt")
    p.add_argument("--models", nargs="*", help=f"default: {' '.join(DEFAULT_PANEL)}")
    p.add_argument("--json", help="Write all answers to this JSON file")
    p.set_defaults(func=cmd_panel)

    for q in (a, p):
        q.add_argument("--file", help="Append this file's contents to the prompt")
        q.add_argument("--system", help="System prompt")
        q.add_argument("--max-tokens", type=int, default=4096)
        q.add_argument("--effort", default="none",
                       choices=["none", "low", "high", "xhigh"],
                       help="Reasoning effort; 'none' keeps the output budget for the answer")
        q.add_argument("--include-sleeping", action="store_true", default=False)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
