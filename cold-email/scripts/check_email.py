#!/usr/bin/env python3
"""Check a cold email draft for the faults that can be counted.

  python check_email.py draft.txt --mode short --goal job
  cat draft.txt | python check_email.py - --mode long --goal client

The draft starts with "Subject: ..." followed by the body. FIX items should be
corrected before sending (exit code 1). LOOK items need a judgment. CLAIMS lists
sentences a person must confirm are true. This does not predict replies.
"""
import argparse
import re
import sys
from pathlib import Path

GOALS = ["job", "internship", "referral", "client", "sales", "investor",
         "advice", "research", "partner", "followup", "offer"]
# (thin below, aim up to, hard cap), counted without greeting and sign-off
LIMITS = {"short": (30, 100, 125), "long": (120, 200, 250), "followup": (8, 60, 90), "dm": (8, 60, 80)}
AI_TELLS = ["delve", "resonates", "resonated", "aligns with", "i was impressed", "i'd love to", "i would love to",
            "tailored", "showcase", "robust", "in today's", "fast-paced", "thrilled"]
CONTRAST = re.compile(r"\bnot (just|only|merely)\b[^.?!]*\bbut\b|\bit['’]s not\b[^.?!]*[,;] it['’]s\b", re.I)
SPAM_WORDS = ["free", "guaranteed", "risk-free", "act now", "limited time", "click here", "100%"]

STOCK = [
    "i hope this email finds you well", "hope you are doing well", "hope you're doing well",
    "hope this finds you", "i know you're busy", "i know you are busy", "just following up",
    "just checking in", "bumping this", "circling back", "touching base", "touch base",
    "pick your brain", "to whom it may concern", "dear sir", "dear madam", "dear hiring manager",
    "i am writing to", "i'm writing to", "i wanted to reach out", "i came across your profile",
    "perfect fit", "passionate about", "hard-working", "team player", "fast learner",
    "take your company to the next level", "game-changer", "game changer", "cutting-edge",
    "revolutionary", "world-class", "best-in-class", "industry-leading", "synergy", "leverage",
    "seamless", "10x", "skyrocket", "any opportunities", "any suitable role",
    "at your earliest convenience", "looking forward to hearing from you",
]
FLATTERY = ["big fan", "huge fan", "long-time admirer", "deeply admire", "truly inspiring",
            "incredible work", "amazing work", "love what you're doing", "love what you are doing",
            "blown away", "genius", "visionary"]
GUILT = ["haven't heard back", "have not heard back", "didn't reply", "did not reply",
         "ignoring", "third time", "please respond", "still waiting for your"]
SUBJECT_HYPE = ["urgent", "asap", "act now", "limited time", "exclusive offer", "guarantee",
                "free money", "100%", "10x", "don't miss", "last chance", "invoice attached",
                "payment due"]
SUBJECT_WEAK = ["quick question", "hello", "hi", "hi there", "introduction", "opportunity",
                "job application", "touching base", "following up", "collaboration"]
MEETING = re.compile(r"\b(15|20|30|45|fifteen|twenty|thirty)[- ]?min(ute)?s?\b.*\b(call|chat|meeting|zoom)\b"
                     r"|\b(book|schedule|set up|hop on|jump on|get on)\b.*\b(call|meeting|demo|zoom|time)\b"
                     r"|\bcalendly\b", re.I)
ASK = re.compile(r"\?|\b(reply|tell me|let me know|say (yes|the word)|send me|point me)\b", re.I)
OPTOUT = re.compile(r"\b(unsubscribe|opt out|no more emails|not email (you )?again|won't email|"
                    r"will not email|won't write again|stop (writing|emailing)|say no and)\b", re.I)
GREETING = re.compile(r"^(hi|hey|hello|dear|good (morning|afternoon|evening))\b[^.?!]{0,40}[,!:]?$", re.I)
SIGNOFF = re.compile(r"^(best|best regards|regards|kind regards|warm regards|many thanks|thanks|thank you|"
                     r"thanks again|cheers|sincerely|yours|all the best|warmly)[,.!]?$", re.I)
PLACEHOLDER = re.compile(r"\{[^}\n]+\}|\[[A-Za-z][^\]\n]{1,60}\](?!\()|<[A-Za-z][a-z _]+>|\bX{2,}\b|\bTODO\b")


def split_draft(text):
    lines = text.replace("\r\n", "\n").strip().split("\n")
    subject = ""
    if lines and lines[0].lower().startswith("subject:"):
        subject = lines.pop(0)[8:].strip()
    return subject, "\n".join(lines).strip()


def is_footer(line):
    """A blank, a name, an address or an opt-out line at the very end."""
    if not line or (OPTOUT.search(line) and len(line.split()) <= 16):
        return True
    return len(line.split()) <= 8 and not re.search(r"[.?!]$|https?://|^[-*]", line)


def subject_of(text):
    return split_draft(text)[0]


def core(body):
    """Remove the greeting and everything from the sign-off, but keep a PS."""
    kept, closed = [], False
    for line in body.split("\n"):
        text = line.strip()
        if not kept and (not text or GREETING.match(text)):
            continue
        if SIGNOFF.match(text):
            closed = True
        if not closed or re.match(r"^p\.?s\b", text, re.I):
            kept.append(text)
    if not closed:  # a bare name as sign-off
        while kept and is_footer(kept[-1]):
            kept.pop()
    return "\n".join(kept).strip()


def sentences(text):
    flat = re.sub(r"https?://\S+", "link", text)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", flat) if re.search(r"\w", s)]


def words(text):
    return re.findall(r"[A-Za-z0-9$€£₹%][\w'’.,%/-]*", re.sub(r"https?://\S+", "link", text))


def syllables(word):
    word = re.sub(r"[^a-z]", "", word.lower())
    if len(word) <= 3:
        return 1
    word = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", word)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", word)))


def grade(text):
    sents, tokens = sentences(text), [w for w in words(text) if re.search("[A-Za-z]", w)]
    if not sents or not tokens:
        return 0.0
    return round(0.39 * len(tokens) / len(sents)
                 + 11.8 * sum(map(syllables, tokens)) / len(tokens) - 15.59, 1)


def has(phrases, text):
    low = text.lower().replace("’", "'")
    return [p for p in phrases if re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", low)]


def check(text, mode="short", goal=None, same_thread=False):
    fix, look = [], []
    subject, body = split_draft(text)
    main = core(body)
    count, sents = len(words(main)), sentences(main)
    paras = [p.strip() for p in re.split(r"\n\s*\n|\n(?=[-*] )", main) if p.strip()]
    thin, aim, cap = LIMITS[mode]

    # Subject
    n = len(subject.split())
    if not subject and not same_thread and mode != "dm":
        fix.append("No subject line.")
    if re.match(r"^(re|fwd?):", subject, re.I) and not same_thread:
        fix.append("Subject fakes a reply or forward. Remove Re:/Fwd:.")
    if n > 7:
        fix.append(f"Subject has {n} words. Cut it to about 2 to 4.")
    elif n > 5:
        look.append(f"Subject has {n} words. 2 to 4 is the usual best range; keep more only if each word is needed.")
    if len(subject) > 50:
        look.append(f"Subject is {len(subject)} characters and may be cut off on a phone.")
    if len(re.findall(r"\b[A-Z]{4,}\b", subject)) > 1:
        fix.append("Subject is shouting in capitals.")
    if has(SUBJECT_HYPE, subject):
        fix.append(f"Subject uses hype or false urgency: {', '.join(has(SUBJECT_HYPE, subject))}.")
    if subject.lower().strip("?!. ") in SUBJECT_WEAK:
        look.append("Subject could sit on anyone's email. Name the thing this email is about.")
    if "!" in subject:
        look.append("Drop the exclamation mark from the subject.")

    # Body
    blanks = [m.group(0) for m in PLACEHOLDER.finditer(subject + "\n" + body)]
    if blanks:
        fix.append(f"Unfilled blanks: {', '.join(dict.fromkeys(blanks))}.")
    if count > cap:
        fix.append(f"{count} words. The {mode} cap is {cap}.")
    elif count > aim:
        look.append(f"{count} words. Aim for {aim} or fewer in {mode} mode.")
    elif count < thin:
        look.append(f"{count} words. Check that the reason, proof and ask are all there.")
    if mode == "long" and paras:
        lead = len(words(" ".join(paras[:2])))
        if lead > 90:
            look.append(f"The first two paragraphs take {lead} words. A reader who stops there should already know the point.")

    if not ASK.search(main):
        fix.append("No clear ask.")
    else:
        if main.count("?") > 1:
            look.append(f"{main.count('?')} questions. Keep the one you most want answered.")
        closing = [p for p in paras if not re.match(r"^p\.?s\b", p, re.I) and not (OPTOUT.search(p) and "?" not in p)]
        if closing and not ASK.search(closing[-1]):
            look.append("The ask is not in the last paragraph. Give it its own line before the sign-off.")
        elif closing and len(sentences(closing[-1])) > 2:
            look.append("The ask is buried in a longer paragraph. Give it its own line.")
    if MEETING.search(main) and goal not in ("offer",):
        look.append("Asks for a call or meeting. A question or an offer to send something is easier to accept first.")

    for phrases, label in ((STOCK, "Stock phrases"), (FLATTERY, "Flattery")):
        hits = has(phrases, body)
        if hits:
            look.append(f"{label}: {', '.join(hits)}.")
    if has(GUILT, main):
        fix.append(f"Guilt about not replying: {', '.join(has(GUILT, main))}.")

    selfish = [s for s in sents if re.match(r"^(I|I'm|I’m|I've|I’ve|We|We're|We’re|We've|My|Our)\b", s)]
    if len(sents) >= 4 and len(selfish) / len(sents) > 0.6:
        look.append(f"{len(selfish)} of {len(sents)} sentences start with I, we, my or our.")
    if sents and re.match(r"^(my name is|i am a|i'm a|we are a|we're a)\b", sents[0], re.I) and goal != "investor":
        look.append("Opens with who you are. Open with the reason you are writing to this person.")
    long_sents = [s for s in sents if len(words(s)) > 28]
    if long_sents:
        look.append(f"{len(long_sents)} sentence(s) over 28 words.")
    if any(len(words(p)) > 65 for p in paras):
        look.append("A paragraph is over 65 words. Split it so it reads well on a phone.")
    level = grade(main)
    if level > 9:
        look.append(f"Reading grade {level}. Use shorter words and sentences.")
    links = len(re.findall(r"https?://|www\.", main))
    if links > 2:
        look.append(f"{links} links. Keep the one that proves the most.")
    if goal in ("sales", "client") and not OPTOUT.search(body):
        look.append("Commercial email with no way to opt out. See references/sending-and-law.md.")

    if has(AI_TELLS, body):
        look.append(f"Reads machine-written: {', '.join(has(AI_TELLS, body))}.")
    if CONTRAST.search(body):
        look.append("'Not X but Y' phrasing reads machine-written. Say the Y.")
    if "—" in body:
        look.append("Long dash in the body. Use a full stop or comma.")
    if goal in ("sales", "client") and has(SPAM_WORDS, subject + " " + main):
        look.append(f"Words that can read as spam: {', '.join(has(SPAM_WORDS, subject + ' ' + main))}.")

    claims = [s for s in sents if re.search(r"\d", s)
              or re.search(r"\b(only|first|best|most|every|always|used|built|led|met|spoke|told|suggested|read|watched|tried)\b", s, re.I)]
    preview = " ".join(main.split()[:20])
    return {"preview": preview, "subject_words": n, "body_words": count, "reading_grade": level,
            "fix": fix, "look": look, "claims": claims}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("draft", help="path to the draft, or - for standard input")
    parser.add_argument("--mode", choices=sorted(LIMITS), default="short")
    parser.add_argument("--goal", choices=GOALS)
    parser.add_argument("--same-thread", action="store_true",
                        help="a follow-up sent as a real reply, so no new subject is needed")
    args = parser.parse_args(argv)
    text = sys.stdin.read() if args.draft == "-" else Path(args.draft).read_text(encoding="utf-8")
    r = check(text, args.mode, args.goal, args.same_thread)
    print(f"Subject {r['subject_words']} words | body {r['body_words']} words | reading grade {r['reading_grade']}")
    print(f"Inbox preview: {subject_of(text) or '(no subject)'} | {r['preview']}")
    for key, label in (("fix", "FIX"), ("look", "LOOK"), ("claims", "CLAIMS to confirm")):
        if r[key]:
            print(f"\n{label}")
            for item in r[key]:
                print(f"- {item.lstrip('- ')}")
    if not r["fix"] and not r["look"]:
        print("\nNo countable faults. Now read it as the recipient would.")
    return 1 if r["fix"] else 0


if __name__ == "__main__":
    sys.exit(main())
