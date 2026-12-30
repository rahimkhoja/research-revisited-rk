#!/usr/bin/env python3
"""Check a finished paper against the template it was written from.

Usage: python3 templates/check_paper.py <paper.md> <template.md>
Checks structure and completeness only. It does not check the science.
"""
import re
import sys
from pathlib import Path

OPTIONAL = {"## Nomenclature"}
ABSTRACT_WORDS = {"AEROSPACE": (100, 200), "COMPUTE": (1, 250)}


def read(path):
    return Path(path).read_text(encoding="utf-8-sig")


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def parse(text):
    """Return [(heading, body lines)]. A "#" line in a code block is body text."""
    sections, fenced = [("", [])], False
    for line in strip_comments(text).splitlines():
        line = line.strip()
        if line.startswith("```"):
            fenced = not fenced
        if not fenced and re.match(r"#{1,4} ", line):
            sections.append((line, []))
        else:
            sections[-1][1].append(line)
    return sections


def level(heading):
    return len(heading.split()[0])


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.stdout.reconfigure(errors="replace")
    raw, template_raw = read(sys.argv[1]), read(sys.argv[2])
    template_name = Path(sys.argv[2]).name
    kind = template_name.split("_")[0]
    if kind not in ABSTRACT_WORDS:
        sys.exit(f"unknown template: {template_name}")

    template = parse(template_raw)
    # Lines copied from the template (instructions, blank tables) are not content.
    boilerplate = {line for _, body in template for line in body}
    paper, problems = parse(raw), []
    content = [
        (h, [x for x in body if x not in boilerplate and re.search(r"\w", x)
             and not x.startswith("```")])
        for h, body in paper
    ]
    found = [h for h, _ in paper]

    def text(heading):
        """Return the content under a heading, including its subsections."""
        if heading not in found:
            return ""
        start = found.index(heading)
        lines = list(content[start][1])
        for h, body in content[start + 1:]:
            if level(h) <= level(heading):
                break
            lines += body
        return "\n".join(lines)

    for h, _ in template:
        if h and level(h) > 1 and h not in found and h not in OPTIONAL:
            problems.append(f"missing section: {h}")
    for i, (h, body) in enumerate(content):
        if not h or level(h) == 1 or body:
            continue
        has_subsection = i + 1 < len(found) and level(found[i + 1]) > level(h)
        if not has_subsection:
            problems.append(f"empty section: {h}")

    instructions = {line for line in boilerplate if line.startswith("> ")}
    if "> INSTRUCTIONS:" in raw or any(
        line in instructions for _, body in paper for line in body
    ):
        problems.append("template instructions are still present")
    if "HOW TO USE" in raw and "HOW TO USE" in template_raw:
        problems.append("the template's opening comment is still present")
    for p in ("<Title>", "<Authors and affiliations>"):
        if p in strip_comments(raw):
            problems.append(f"unfilled placeholder: {p}")

    titles = [h[2:] for h in found if h and level(h) == 1]
    if not titles:
        problems.append("missing title")
    low, high = ABSTRACT_WORDS[kind]
    n = len(text("## Abstract").split())
    if not low <= n <= high:
        problems.append(f"abstract has {n} words; expected {low} to {high}")
    if kind == "AEROSPACE":
        if titles and len(titles[0].split()) > 12:
            problems.append("title is longer than 12 words")
        # Matches [3], [4, 5], and [6-8], but not an interval such as [0, 1].
        if re.search(r"\[[1-9]\d*(\s*[,\u2013-]\s*[1-9]\d*)*\]", text("## Conclusions")):
            problems.append("Conclusions cites a reference")

    contributions = set(re.findall(r"\bC\d+\b", text("#### Main Contributions")))
    supported = set(re.findall(r"\bC\d+\b", text("#### Computational Artifacts")))
    if not contributions:
        problems.append("Main Contributions lists no C1, C2, ...")
    for c in sorted(contributions - supported):
        problems.append(f"{c} has no supporting artifact")

    if problems:
        print(f"FAIL: {sys.argv[1]}")
        print("\n".join(f"  - {p}" for p in problems))
        sys.exit(1)
    print(f"PASS: {sys.argv[1]}")


if __name__ == "__main__":
    main()
