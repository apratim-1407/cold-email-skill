#!/usr/bin/env python3
"""Pick subject lines from references/subject-lines.md without loading all 1,000.

Examples
  python find_subjects.py --list
  python find_subjects.py --goal job --fill company=Acme role="data analyst" project="a churn dashboard"
  python find_subjects.py --goal followup --angle "easy to answer"
  python find_subjects.py --goal sales --contains leads --limit 30

With --fill, only lines whose blanks you can truthfully fill are returned.
Lines without blanks always qualify, so check that they are true too.
"""
import argparse
import re
import sys
from pathlib import Path

LIBRARY = Path(__file__).resolve().parent.parent / "references" / "subject-lines.md"
SLOT = re.compile(r"\{([a-z_]+)\}")
# Blanks that say what the email is about. A company name or season alone says little.
SPECIFIC = {"problem", "project", "result", "feature", "page", "topic", "process", "deliverable",
            "metric", "mutual", "idea", "post", "paper", "episode", "portfolio_company", "peer_company"}


def load(path=LIBRARY):
    rows, goal, title, angle, needs = [], None, None, None, ""
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("## "):
            match = re.match(r"## (.+) \(`([a-z]+)`\)$", line)
            goal, title = (match.group(2), match.group(1)) if match else (None, None)
        elif line.startswith("### ") and goal:
            angle, needs = line[4:], ""
        elif line.startswith("Use when:") and goal:
            needs = line[len("Use when:"):].strip().rstrip(".")
        elif line.startswith("- ") and goal and angle:
            rows.append({"goal": goal, "title": title, "angle": angle,
                         "needs": needs, "line": line[2:]})
    return rows


def render(line, values):
    return SLOT.sub(lambda m: values.get(m.group(1), m.group(0)), line)


def score(row, values):
    """Prefer lines that use your specifics and stay at two to four words."""
    text = render(row["line"], values)
    words = len(text.split())
    slots = set(SLOT.findall(row["line"])) & set(values)
    used = 0.5 * len(slots) + len(slots & SPECIFIC)
    length = 0 if 2 <= words <= 4 else (1 if words in (5, 6) else 3)
    return (length - 1.5 * min(used, 2), len(text))


def pick(rows, values, limit):
    """Rank inside each angle, then take turns so the result is varied."""
    by_angle = {}
    for row in rows:
        by_angle.setdefault((row["goal"], row["angle"]), []).append(row)
    for group in by_angle.values():
        group.sort(key=lambda r: score(r, values))
    out = []
    while len(out) < limit and any(by_angle.values()):
        for group in by_angle.values():
            if group and len(out) < limit:
                out.append(group.pop(0))
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--list", action="store_true", help="show goals, angles and counts")
    parser.add_argument("--goal", help="one goal, or several with commas: internship,job")
    parser.add_argument("--angle", help="part of an angle name")
    parser.add_argument("--contains", help="text the line must contain")
    parser.add_argument("--fill", nargs="*", default=[], metavar="KEY=VALUE")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--max-words", type=int, default=6, help="limit after filling")
    args = parser.parse_args(argv)

    rows = load()
    if args.list:
        counts = {}
        for r in rows:
            counts[(r["goal"], r["angle"])] = counts.get((r["goal"], r["angle"]), 0) + 1
        for (goal, angle), n in counts.items():
            print(f"{goal:<11} {n:>4}  {angle}")
        print(f"{'total':<11} {len(rows):>4}")
        return 0

    values = {}
    for item in args.fill:
        if "=" not in item:
            parser.error(f"--fill needs KEY=VALUE, got {item!r}")
        key, value = item.split("=", 1)
        values[key.strip().lower()] = value.strip()

    goals = {r["goal"] for r in rows}
    if args.goal:
        wanted = {g.strip() for g in args.goal.split(",") if g.strip()}
        if wanted - goals:
            parser.error(f"unknown goal {', '.join(sorted(wanted - goals))}. "
                         f"Choose from: {', '.join(sorted(goals))}")
        rows = [r for r in rows if r["goal"] in wanted]
    if args.angle:
        rows = [r for r in rows if args.angle.lower() in r["angle"].lower()]
    if args.contains:
        rows = [r for r in rows if args.contains.lower() in r["line"].lower()]
    if values:
        rows = [r for r in rows if set(SLOT.findall(r["line"])) <= set(values)]
        rows = [r for r in rows if len(render(r["line"], values).split()) <= args.max_words]

    chosen = pick(rows, values, args.limit)
    if not chosen:
        print("No match. Drop a filter, or fill more blanks.")
        return 1
    for r in chosen:
        text = render(r["line"], values)
        print(f"{text}  [{len(text)} chars | {r['angle']} | only when: {r['needs']}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
