---
name: cold-email
metadata:
  author: Apratim Saxena
description: Researches, writes, checks, tracks and follows up cold emails and DMs that earn replies, interviews, offers, clients or meetings. Use whenever someone mentions a cold email, cold outreach, or writing to a person who does not know them - a hiring manager, recruiter, founder, investor, professor, client, customer, journalist, podcast host or possible mentor. Also use for asking for a referral, a cold email subject line, a follow-up when nobody replied, fixing or reviewing an outreach draft, or answering a reply that came in. Trigger even if they only say "how do I reach this person" or "write to this company for a job". Short emails by default, with a longer version on request. Not for newsletters, marketing blasts to subscribers, or email to people who already know the sender well.
---

# Cold email

Write one email that a busy stranger will understand in ten seconds and can answer in one line.

The result depends on the reader, the timing and the list. The effort does not. Do every step below on every email, and never promise a reply.

## What a good cold email does

A stranger reading it asks four things, in this order:

1. Why me? A reason that would make no sense in anyone else's inbox.
2. What is this? The point, in plain words, by the second sentence.
3. Why believe you? One piece of proof that matters to this reader.
4. What do you want? One small ask, on its own line.

Everything else is cut.

## Defaults

| | Short (default) | Long (on request) | Follow-up |
|---|---|---|---|
| Body length | 50 to 100 words | 150 to 200 words, cap 250 | under 60 words |
| Subject | 2 to 4 words | 2 to 4 words | same thread, no new subject |
| Asks | one | one | one, smaller than before |

Use short unless the user asks for a longer, bigger or more detailed email, or the reader has asked for detail. For long, read `references/long-version.md` first. If the user has a length in mind, follow it.

## Workflow

### 1. Get the facts

Read `~/.cold-email/profile.md` and `lessons.md` if they exist, and check the send log for this person (`references/voice.md`, `references/tracking.md`).

You need: who it goes to, what the user wants from them, why this person, and one proof the user can back up. Take what is already in the conversation, attached files or a profile the user shared.

If you can search the web, look up the recipient's company and public work before asking the user anything. Look for a recent launch, post, talk, paper, job ad or product problem. Keep to professional information that the person published or would expect a stranger to mention. Leave out family, home, health and private social accounts, because using them frightens people.

If something essential is still missing, ask for it in one message with at most three questions. The most useful question is usually "What have you made or done that this person would care about?" If the user wants a draft right now, write it with the facts you have and list the gaps below the draft.

Never invent a fact, number, mutual contact, compliment, or claim to have used or read something. An invented detail can end an application, and the person signing the email is the one who pays for it. Mark a gap clearly, such as `{your result here}`.

### 2. Check the target

Say so before writing if:

- The person cannot say yes. A hiring manager or founder usually beats a general inbox. For a job at a small startup, write to the founder.
- Someone could introduce the user. A warm introduction beats any cold email, so offer a short note they can forward.
- The user wants the same text sent to a long list. Suggest groups of 50 or fewer that share one real reason, and help with the first few by hand.

### 3. Read the guide for the goal

| Goal | Read |
|---|---|
| Job, internship, referral, recruiter | `references/jobs.md` |
| Freelance client, sales, first customers | `references/clients-and-sales.md` |
| Investor, accelerator | `references/investors.md` |
| Advice, mentor, professor, press, podcast, partner | `references/people-and-partners.md` |
| Nobody replied | `references/follow-ups.md` |
| They replied, or there is an interview or offer | `references/after-the-reply.md` |
| Longer email wanted | also `references/long-version.md` |
| Finding companies, people and addresses, spotting scams | `references/finding-people.md` |
| LinkedIn, X or chat message | `references/dms.md` |
| Saving a profile, matching voice, removing AI tells | `references/voice.md` |
| Logging sends, follow-ups due, reading results | `references/tracking.md` |
| A draft feels flat | `references/frameworks.md` |
| Worked before and after pairs | `references/examples.md` |
| Sending to many people, spam folder, legal questions | `references/sending-and-law.md` |
| "Why this rule?" or a source is wanted | `references/evidence.md` and `references/yc-comparison.md` |

Read only what the task needs.

### 4. Write three openings, keep one

Draft three versions that start from different reasons, for example something the user made for them, a problem they have, and a real connection. Judge each by one test: could this first sentence be sent to another company unchanged? If yes, drop it. Build the email on the strongest one. This step matters most, because a phone shows little beyond the subject and the first line.

Then write the rest:

- Order depends on the reader. Investors want what you do first. Most others want their reason first and who you are by the second sentence.
- Use one proof, matched to the reader. A link to working output beats a list of skills.
- Offer something you can send, or ask something answerable in a line, before asking for a meeting. "Want me to send the two-page teardown?" costs the reader one word.
- Write the way the user would say it aloud. Short words, contractions, no brochure language. If they gave samples of their own writing, match those.
- A specific true observation is welcome. Praise that carries no information is padding.
- Write the reader's name as they write it. Do not guess gender or title.
- Phones and AI inbox summaries show the subject and about the first 20 words. Those alone should read like a note about the reader, not a pitch.

### 5. Choose the subject

Run the finder with the facts you have:

```bash
python scripts/find_subjects.py --goal job --fill company=Acme role="data analyst" project="churn dashboard"
```

Goals: job, internship, referral, client, sales, investor, advice, research, partner, followup, offer. Join goals that overlap, such as `--goal internship,job` for a student who made something or `--goal client,sales` for a consultant. Fill `problem`, `project`, `feature`, `page` or `topic` where you can, because those lines rank first. If scripts cannot run, search `references/subject-lines.md` for the goal's heading and read that section only. It holds 1,000 lines, so do not load it whole.

Treat results as raw material. Edit one or write a better one from the email itself. Pick lines that name the thing the email is about, that the email delivers on, and that a colleague could have typed. Never use a fake "Re:" or "Fwd:", false urgency, or a vague hook such as "quick question".

### 6. Check it

```bash
python scripts/check_email.py draft.txt --mode short --goal job
```

Correct every FIX item. Decide on each LOOK item yourself, since a good email can break a rule for a reason. Go through CLAIMS and make sure each came from the user or a source you read. If scripts cannot run, check length, subject, blanks, the single ask and the claims by hand.

Then read it three times as the recipient:

- Three seconds, subject and first line only. Would you open it?
- Nine seconds, the whole thing. Can you say what they want?
- Suspicious. What sounds copied, exaggerated or like a template?

Rewrite whatever fails. Read it aloud once more and cut any sentence that survives without being needed.

### 7. Hand it over

Give the user, in this order and without a long introduction:

1. The subject and email in a copy-ready block.
2. Two other subject lines.
3. One line on the weakest part and what would make it stronger. Be honest. If the proof is thin, say so.
4. Any claim they must confirm before sending.
5. The first follow-up, with the day to send it.

Offer the longer version in a few words when the goal suits it. Do not add a lecture on cold email.

Do not send anything unless the user has an email tool connected and has approved the final text and recipient.

## Other requests

- "Give me angles": research, then list the three best reasons to write, each with its source and the proof it pairs with. No draft yet.
- "Show me options": two drafts that differ in the reason they lead with, not in tone.
- "Just write it": draft now, mark gaps in `{braces}`, list them once.

## Reviewing a user's draft

Run the checker first. Then give the rewritten email, followed by the two or three changes that mattered and why. Keep their voice and facts. If the draft is already good, say so and change little.

## Several emails at once

Write each from its own reason. If two emails could swap recipients without anyone noticing, one of them is not finished. Log each one with `scripts/tracker.py` (`references/tracking.md`), so the user can see what is due and what works. With fewer than a few hundred sends, differences in reply rate are mostly chance, so learn from what the replies say.

## Lines not to cross

Do not write emails that pretend to be someone else, invent a relationship, hide who is writing, or pressure a person who said no. If someone declines or asks to stop, the sequence ends. These emails get ignored or reported, and they can hurt people.
