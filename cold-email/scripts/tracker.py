#!/usr/bin/env python3
"""Keep a small log of cold emails: duplicates, follow-ups due, replies and opt-outs."""
import argparse
import csv
import datetime as dt
import os
import sys
from pathlib import Path

FIELDS = ["email", "name", "company", "goal", "subject", "sent", "followups", "last", "outcome"]
OUTCOMES = ["positive", "referral", "later", "no", "auto", "stop", "bounce"]
# working days to wait before each follow-up; the length is the maximum number of follow-ups
PLAN = {"job": [5, 5], "internship": [5, 5], "referral": [5, 5], "client": [4, 5], "sales": [4, 5],
        "investor": [5], "advice": [7], "research": [8], "partner": [5, 5], "followup": [5],
        "offer": [3]}
FREE_MAIL = {"gmail.com", "outlook.com", "yahoo.com", "hotmail.com", "proton.me", "icloud.com"}


def default_file():
    return Path(os.environ.get("COLD_EMAIL_HOME", Path.home() / ".cold-email")) / "log.csv"


def read(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    with temp.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(path)


def add_working_days(day, count):
    while count:
        day += dt.timedelta(days=1)
        if day.weekday() < 5:
            count -= 1
    return day


def due_date(row):
    """The date the next follow-up is due, or None if the thread is closed."""
    plan = PLAN.get(row["goal"], [5])
    sent_so_far = int(row["followups"] or 0)
    if row["outcome"] not in ("", "auto") or sent_so_far >= len(plan):
        return None
    return add_working_days(dt.date.fromisoformat(row["last"]), plan[sent_so_far])


def related(rows, email, company):
    email, company = email.lower(), (company or "").strip().lower()
    domain = email.split("@")[-1]
    found = []
    for row in rows:
        other = row["email"].lower()
        if other == email:
            found.append(("same person", row))
        elif (company and row["company"].lower() == company) or (
                domain not in FREE_MAIL and other.endswith("@" + domain)):
            found.append(("same company", row))
    return found


def stats(rows):
    total = len(rows)
    count = {o: sum(r["outcome"] == o for r in rows) for o in OUTCOMES}
    lines = [f"sent {total}"] + [f"{k} {v}" for k, v in count.items() if v]
    if total:
        good = count["positive"] + count["referral"]
        lines.append(f"positive or referral: {good} of {total} ({100 * good / total:.0f}%)")
    if total < 30:
        lines.append("Too few to draw conclusions from.")
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "add", "due", "followed", "reply", "stop", "stats"])
    parser.add_argument("--email")
    parser.add_argument("--name", default="")
    parser.add_argument("--company", default="")
    parser.add_argument("--goal", choices=sorted(PLAN), default="job")
    parser.add_argument("--subject", default="")
    parser.add_argument("--outcome", choices=OUTCOMES)
    parser.add_argument("--date", help="YYYY-MM-DD, default today")
    parser.add_argument("--file", type=Path, default=None)
    args = parser.parse_args(argv)

    path = args.file or default_file()
    today = dt.date.fromisoformat(args.date) if args.date else dt.date.today()
    rows = read(path)

    if args.command == "due":
        waiting = [(due_date(r), r) for r in rows]
        waiting = sorted([(d, r) for d, r in waiting if d and d <= today], key=lambda x: x[0])
        for day, r in waiting:
            print(f"{day}  {r['email']}  {r['company']}  follow-up {int(r['followups']) + 1}  \"{r['subject']}\"")
        if not waiting:
            print("Nothing due.")
        return 0
    if args.command == "stats":
        print("\n".join(stats(rows)))
        return 0

    if not args.email or "@" not in args.email:
        parser.error("--email is required")
    email = args.email.strip().lower()
    mine = [r for r in rows if r["email"].lower() == email]

    if args.command == "check":
        found = related(rows, email, args.company)
        for kind, r in found:
            print(f"{kind}: {r['email']} on {r['sent']}, outcome: {r['outcome'] or 'waiting'}")
        if any(r["outcome"] in ("stop", "bounce") for r in mine):
            print("DO NOT SEND to this address.")
            return 1
        if not found:
            print("No earlier contact.")
        return 0
    if args.command == "add":
        if mine:
            print("Already in the log. Use followed or reply.")
            return 1
        rows.append({"email": email, "name": args.name, "company": args.company, "goal": args.goal,
                     "subject": args.subject, "sent": today.isoformat(), "followups": "0",
                     "last": today.isoformat(), "outcome": ""})
    elif args.command == "stop" and not mine:
        rows.append(dict.fromkeys(FIELDS, "") | {"email": email, "goal": args.goal, "followups": "0",
                    "sent": today.isoformat(), "last": today.isoformat(), "outcome": "stop"})
    else:
        if not mine:
            print("Not in the log.")
            return 1
        row = mine[0]
        if args.command == "followed":
            if not due_date(row):
                print("This thread is closed. Do not send another.")
                return 1
            row["followups"] = str(int(row["followups"]) + 1)
            row["last"] = today.isoformat()
        elif args.command == "stop":
            row["outcome"] = "stop"
        else:
            if not args.outcome:
                parser.error("reply needs --outcome")
            if row["outcome"] != "stop":
                row["outcome"] = args.outcome
    write(path, rows)
    print("Saved.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
