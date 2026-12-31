#!/usr/bin/env python3
"""
Probe the Aleph inference gateway and emit a model-capability report.

Aleph is the Alliance-hosted gateway on Vulcan. This script discovers what it
serves, measures each model, and writes a JSON report that can seed
`config/models.yaml` (sub-plan 04) and the model-routing table in MASTER_PLAN §6.

Run it where Aleph is reachable (a Vulcan login node, or any host with network
access to the gateway). It is deliberately dependency-free: stdlib only, so it
runs under the CVMFS python without a venv.

The API key is read from the environment. It is never read from a file in the
repo, never logged, and never written into the report.

    export ALEPH_API_KEY=...            # do not paste this into a chat
    python3 tools/aleph_probe.py --base-url https://inference.vulcan.alliancecan.ca/v1
    python3 tools/aleph_probe.py --anthropic   # also probe the Anthropic-compatible path

Exit status is 0 if at least one model answered, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

DEFAULT_BASE = "https://inference.vulcan.alliancecan.ca/v1"

# A deliberately checkable prompt: the answer is verifiable without a judge model,
# which is the same generator/verifier split the project itself uses.
PROBE_PROMPT = "What is 97 times 13? Reply with only the number."
PROBE_EXPECT = "1261"

REDACT = re.compile(r"(sk-[A-Za-z0-9_\-]{6,}|Bearer\s+\S+)", re.I)


def scrub(text: str) -> str:
    """Never let a key reach stdout or the report, even via an error body."""
    return REDACT.sub("[REDACTED]", text)


def request(url: str, key: str, payload: dict | None = None, timeout: int = 120,
            anthropic: bool = False):
    """One HTTP call. Returns (status, parsed_or_text, elapsed_seconds)."""
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
    req.add_header("Authorization", f"Bearer {key}")
    req.add_header("Content-Type", "application/json")
    # Anthropic-compatible surfaces often want these too; harmless on OpenAI-style.
    # Only send Anthropic headers when actually using that surface: with
    # anthropic-version set, /v1/models returns the Anthropic-format list
    # (type="model", no `availability`), which breaks readiness filtering.
    if anthropic:
        req.add_header("x-api-key", key)
        req.add_header("anthropic-version", "2023-06-01")

    start = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", "replace")
            elapsed = time.monotonic() - start
            try:
                return resp.status, json.loads(body), elapsed
            except json.JSONDecodeError:
                return resp.status, scrub(body), elapsed
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        return e.code, scrub(body)[:600], time.monotonic() - start
    except Exception as e:  # network, TLS, DNS, timeout
        return 0, f"{type(e).__name__}: {scrub(str(e))}", time.monotonic() - start


def list_models(base: str, key: str, all_models: bool = False,
                ready_only: bool = True) -> list[str]:
    """Always enumerate with ?all=true: the plain list omits `availability`
    and `type`, so readiness cannot be checked without it. Filter afterwards."""
    status, body, _ = request(f"{base}/models?all=true", key)
    if status != 200 or not isinstance(body, dict):
        print(f"  ! /models returned {status}: {str(body)[:300]}", file=sys.stderr)
        return []
    rows = [m for m in body.get("data", []) if isinstance(m, dict) and m.get("id")]
    if not all_models:
        rows = [m for m in rows if m.get("type") == "chat"]
    if ready_only:
        # availability: ready | sleeping | starting | unavailable | unknown.
        # Waking a sleeping model costs a GPU slot others may need.
        rows = [m for m in rows if m.get("availability") == "ready"]
    return sorted(m["id"] for m in rows)


def probe_chat(base: str, key: str, model: str, max_tokens: int) -> dict:
    """OpenAI-style /chat/completions."""
    status, body, elapsed = request(
        f"{base}/chat/completions",
        key,
        {
            "model": model,
            "messages": [{"role": "user", "content": PROBE_PROMPT}],
            "max_tokens": max_tokens,
            "temperature": 0,
            # Aleph reasoning models default to effort=high and the output budget
            # covers the thinking; without this a probe spends it all reasoning
            # and returns an empty 200. Unlisted params are passed through.
            "reasoning_effort": "none",
        },
    )
    out: dict = {"model": model, "surface": "openai", "status": status,
                 "latency_s": round(elapsed, 2)}
    if status != 200 or not isinstance(body, dict):
        out["error"] = str(body)[:400]
        return out

    try:
        text = body["choices"][0]["message"]["content"] or ""
    except (KeyError, IndexError, TypeError):
        out["error"] = f"unexpected shape: {json.dumps(body)[:300]}"
        return out

    usage = body.get("usage") or {}
    completion = usage.get("completion_tokens")
    finish = (body["choices"][0] or {}).get("finish_reason")
    out.update(
        reply=text.strip()[:120],
        correct=PROBE_EXPECT in text.replace(",", ""),
        # A 200 with finish_reason=length is an incomplete answer, not a wrong one.
        truncated=(finish == "length"),
        prompt_tokens=usage.get("prompt_tokens"),
        completion_tokens=completion,
        served_by=body.get("model"),           # may differ from requested — worth knowing
        finish_reason=(body["choices"][0] or {}).get("finish_reason"),
    )
    if completion and elapsed > 0:
        out["tokens_per_s"] = round(completion / elapsed, 1)
    return out


def probe_anthropic(base: str, key: str, model: str, max_tokens: int) -> dict:
    """Anthropic-style /messages — this is what `claude -p` needs (MASTER_PLAN §11.4)."""
    root = base[:-3] if base.endswith("/v1") else base
    status, body, elapsed = request(
        f"{root}/v1/messages",
        key,
        payload={
            "model": model,
            "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": PROBE_PROMPT}],
        },
        anthropic=True,
    )
    out: dict = {"model": model, "surface": "anthropic", "status": status,
                 "latency_s": round(elapsed, 2)}
    if status != 200 or not isinstance(body, dict):
        out["error"] = str(body)[:400]
        return out
    try:
        text = "".join(b.get("text", "") for b in body.get("content", []))
    except (AttributeError, TypeError):
        text = ""
    out.update(reply=text.strip()[:120], correct=PROBE_EXPECT in text.replace(",", ""))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", default=os.environ.get("ALEPH_BASE_URL", DEFAULT_BASE))
    ap.add_argument("--models", nargs="*", help="Probe only these (default: all served)")
    ap.add_argument("--limit", type=int, default=0, help="Probe at most N models")
    ap.add_argument("--max-tokens", type=int, default=256)
    ap.add_argument("--all", action="store_true",
                    help="Include non-chat models (?all=true)")
    ap.add_argument("--include-sleeping", action="store_true",
                    help="Also probe scaled-to-zero models (wakes them — costs a GPU slot)")
    ap.add_argument("--anthropic", action="store_true",
                    help="Also probe the Anthropic-compatible /v1/messages path")
    ap.add_argument("--out", default="aleph_probe_report.json")
    args = ap.parse_args()

    key = os.environ.get("ALEPH_API_KEY") or os.environ.get("OPENAI_API_KEY")
    if not key:
        print("ALEPH_API_KEY is not set.\n"
              "  export ALEPH_API_KEY=...   (do not paste the key into a chat)",
              file=sys.stderr)
        return 1

    base = args.base_url.rstrip("/")
    print(f"Gateway: {base}")

    served = list_models(base, key, all_models=args.all,
                         ready_only=not args.include_sleeping)
    print(f"Models served: {len(served)}")
    if not served and not args.models:
        print("Could not enumerate models and none were named with --models.", file=sys.stderr)
        return 1

    targets = args.models or served
    unknown = [m for m in targets if served and m not in served]
    if unknown:
        print(f"  ! not in /models, probing anyway: {', '.join(unknown)}")
    if args.limit:
        targets = targets[: args.limit]

    results = []
    for i, model in enumerate(targets, 1):
        print(f"[{i}/{len(targets)}] {model} ... ", end="", flush=True)
        r = probe_chat(base, key, model, args.max_tokens)
        results.append(r)
        if r["status"] == 200:
            if r.get("correct"):
                mark = "ok"
            elif r.get("truncated"):
                mark = "TRUNCATED (budget spent, likely thinking)"
            else:
                mark = "WRONG ANSWER"
            tps = f", {r['tokens_per_s']} tok/s" if r.get("tokens_per_s") else ""
            print(f"{mark} in {r['latency_s']}s{tps}")
            if r.get("served_by") and r["served_by"] != model:
                print(f"      note: request for {model} was served by {r['served_by']}")
        else:
            print(f"FAILED ({r['status']}) {r.get('error', '')[:140]}")

        if args.anthropic:
            a = probe_anthropic(base, key, model, args.max_tokens)
            results.append(a)
            print(f"      anthropic surface: "
                  + ("ok" if a["status"] == 200 and a.get("correct")
                     else f"{a['status']} {a.get('error','')[:100]}"))

    ok = [r for r in results if r["status"] == 200]
    correct = [r for r in ok if r.get("correct")]
    report = {
        "base_url": base,
        "probed_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "models_served": served,
        "probe": {"prompt": PROBE_PROMPT, "expected": PROBE_EXPECT},
        "summary": {"probed": len(results), "responded": len(ok), "correct": len(correct)},
        "results": results,
    }
    with open(args.out, "w") as fh:
        json.dump(report, fh, indent=2)

    print(f"\n{len(ok)}/{len(results)} responded, {len(correct)} got the arithmetic right.")
    print(f"Report: {args.out}  (contains no credentials)")
    if ok and len(correct) < len(ok):
        print("Models that responded but answered wrong are listed in the report — "
              "useful for deciding which families to trust with numeric work.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
