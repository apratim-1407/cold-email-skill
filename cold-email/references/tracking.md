# Tracking, replies and learning

## The log

```bash
python scripts/tracker.py check --email ravi@acme.com --company Acme
python scripts/tracker.py add --email ravi@acme.com --name Ravi --company Acme --goal job --subject "stuck at your address screen"
python scripts/tracker.py due
python scripts/tracker.py followed --email ravi@acme.com
python scripts/tracker.py reply --email ravi@acme.com --outcome positive
python scripts/tracker.py stop --email ravi@acme.com
python scripts/tracker.py stats
```

The log is `~/.cold-email/log.csv`; `--file` changes that. Run `check` before every draft and `add` only after the user says it was sent. Where scripts cannot run, keep the same columns in a sheet.

## Outcomes

positive (interested, asks a question, offers a call), referral, later, no, auto (out of office), stop, bounce. Count positives, not all replies. `after-the-reply.md` covers what to write back.

## Reading results honestly

- With 20 sends, the difference between 2 and 4 replies is noise.
- To compare two versions, change one thing, send both in the same weeks to similar people, and wait until follow-ups have gone.
- No replies after 30 well-aimed sends: check in this order. Do they bounce or land in spam? Are these the right people? Is the proof strong enough for them? Is the ask too big? Only then the wording.
- Report counts beside any percentage.
