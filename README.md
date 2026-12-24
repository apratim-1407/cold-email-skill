# Cold email skill

Writing to someone who doesn't know you? This skill helps Claude write that email with you.

Use it to ask for a job, an internship, a referral, a client, an investor meeting or advice.

No tool can promise a reply. This one helps you send an email worth replying to.

## What it does

1. Asks you a few simple questions.
2. Writes a short email using only facts you gave or that it checked.
3. Suggests a subject line.
4. Checks the draft for common mistakes.
5. Tells you when and how to follow up.

It does not send anything without your approval.

## Example

Before:

> I hope this email finds you well. I am a passionate computer science student looking for any opportunities. Can we schedule a 30-minute call?

After:

> Subject: stuck at your address screen
>
> Hi Ravi,
>
> On a small Android phone, the keyboard covers the save button on your address screen. I had to rotate my phone to finish signing up.
>
> Here's a recording, and a small fix you can try in the browser: [link]
>
> I'm a third-year CS student in Dehradun, free from May to July. Do you take interns?
>
> Meera

The people in this example are made up.

## How to install

### In the Claude app

1. Download [cold-email.skill](cold-email.skill) (open the link, then press the download button).
2. In Claude, go to the place where you manage skills in settings.
3. Upload the file.

Uploading skills may depend on your plan or your organisation's settings.

### In Claude Code

```bash
git clone https://github.com/apratim-1407/cold-email-skill.git
mkdir -p ~/.claude/skills
cp -r cold-email-skill/cold-email ~/.claude/skills/
```

## How to use it

Just ask in your own words:

- "Write a cold email to the head of data at this company. Here's my portfolio."
- "Nobody replied. What do I send now?"
- "Fix this email before I send it to a professor."
- "Give me a longer version."
- "Write a LinkedIn message instead."

Tip: share one thing you have made or done that the reader would care about.

## What's inside

- 1,000 subject lines, sorted by goal
- Guides for jobs, clients, investors, partners, professors, press and more
- Help finding the right person and spotting job scams
- Follow-ups and replies to "we're not hiring"
- A log so you don't email the same person twice by mistake
- [The research behind the advice](cold-email/references/evidence.md)

## Optional: run the tools yourself

You need Python 3.8 or later.

```bash
cd cold-email
python scripts/find_subjects.py --list
python scripts/check_email.py draft.txt --mode short --goal job
python scripts/tracker.py due
```

If you save a profile or a send log, they stay in `~/.cold-email/` on the machine where the skill runs.

## Help improve it

Open an issue and share what you sent and what happened, including emails that got no reply. Remove names and private details first.

## Author

Apratim Saxena

## License

MIT. Free to use and change.
