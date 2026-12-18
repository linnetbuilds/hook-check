#!/usr/bin/env python3
"""hook-check: catch the boring mistakes in a hook or caption before you post it.

    python hook_check.py hook "Your checkout may be eating your ad budget"
    python hook_check.py caption --file caption.txt
    python hook_check.py text --file post.md

Exit 0 = no errors (warnings may remain), 1 = errors. Python 3.8+, standard library only.
Settings come from hook-check.json next to this file (or --config PATH); every key is optional.
A script can only check what a script can check. Whether the hook says something surprising
is a judgment call: the Claude Code skill in .claude/skills/hook-check/ does that part.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULTS = {
    "hook_max_words": 8,          # most people read about 8 words before deciding
    "caption_preview_chars": 125,  # what Instagram shows before "more"
    "max_hashtags": 5,
    "max_emoji": 3,
    "reading_grade": 8.0,          # Flesch-Kincaid grade for English prose
    "require_cost": False,         # true: a caption must state a price, "free" or a number with a currency
    "highlight": None,             # e.g. "*" to require exactly one *highlighted* word in a hook
    "forbid_dashes": True,         # em and en dashes read as AI-written to many people
    "banned_words_file": "banned_words.txt",
}
DASHES = {"—": "em dash", "–": "en dash", "―": "horizontal bar"}
CTA = re.compile(r"\b(comment|save|send|share|follow|reply|tell me|comenta|guarda|envía|comparte|sigue)\b", re.I)
COST = re.compile(r"[$€£]\s?\d|\bfree\b|\bgratis\b|\b\d+\s?(usd|eur|dollars|euros)\b", re.I)
HASHTAG = re.compile(r"#[\wáéíóúñü]+", re.I)
SLOW_OPENERS = re.compile(r"^(so|hey|hi|hello|today|in this (video|post)|let me|i want to|i'm going to|"
                          r"welcome|did you know|have you ever)\b", re.I)

# Words and patterns that read as AI-written. Warnings only: a person decides.
AI_WORDS = ["tapestry", "testament to", "pivotal", "crucial", "robust", "realm", "underscore", "showcase",
            "foster", "vibrant", "intricate", "meticulous", "embark", "elevate", "unlock", "empower",
            "harness", "ever-evolving", "landscape of", "plays a vital role", "it's worth noting",
            "in conclusion", "in summary", "whether you're", "game changer", "game-changer",
            "revolutionize", "supercharge", "delve"]
AI_REGEX = [
    (r"\bnot (just|only|merely) [^.?!]{1,40}[,;]\s*(it's|but)\b", "'not just X, but Y'"),
    (r",\s+(highlighting|emphasizing|underscoring|showcasing|ensuring|fostering)\b", "trailing ', highlighting...' clause"),
    (r"\b(let's|let us) (dive|delve|explore|unpack)\b", "'let's dive in' opener"),
]


def load_config(argv):
    path = Path(argv[argv.index("--config") + 1]) if "--config" in argv else HERE / "hook-check.json"
    cfg = dict(DEFAULTS)
    if path.exists():
        cfg.update(json.loads(path.read_text("utf-8")))
    bw = Path(cfg["banned_words_file"])
    bw = bw if bw.is_absolute() else path.parent / bw
    try:
        lines = bw.read_text("utf-8").splitlines()
    except OSError:
        lines = []
    cfg["banned"] = [l.strip().lower() for l in lines if l.strip() and not l.lstrip().startswith("#")]
    return cfg


def words(s):
    return [w for w in re.sub(r"[*_]", "", s).split() if re.search(r"\w", w)]


def always(text, cfg, errs, warns):
    if cfg["forbid_dashes"]:
        for ch, name in DASHES.items():
            if ch in text:
                errs.append(f"{name} found ({text.count(ch)}x): rewrite with a comma, colon or period")
    # A phrase inside double quotes is a mention, not a use.
    low = re.sub(r'"[^"\n]*"', "", text.lower())
    for w in cfg["banned"]:
        if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", low):
            errs.append(f"banned phrase '{w}' (from your banned words list)")
    for m in ("TODO", "TBD", "XXX"):
        if re.search(rf"\b{m}\b", text):
            errs.append(f"{m} marker still in the text")
    hits = [w for w in AI_WORDS if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", low)]
    if hits:
        warns.append(f"AI-sounding words: {', '.join(hits)} (say it plainly)")
    for rx, name in AI_REGEX:
        m = re.search(rx, low)
        if m:
            warns.append(f"AI pattern {name}: '{m.group(0)[:60]}'")
    reading_level(text, cfg["reading_grade"], warns)


def syllables(w):
    w = w.lower().strip("'")
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def reading_level(text, target, warns):
    prose = re.sub(r"https?://\S+|#\w+|`[^`]*`|\*", " ", text)
    ws = re.findall(r"[A-Za-z][A-Za-z']*", prose)
    common = sum(w.lower() in ("the", "and", "is", "it", "to", "of", "you", "my", "a", "in") for w in ws)
    if len(ws) < 30 or common < len(ws) * 0.08:   # too short to score, or not English
        return
    sents = [s for s in re.split(r"[.!?:\n]+", prose) if re.search(r"[A-Za-z]", s)]
    grade = 0.39 * len(ws) / len(sents) + 11.8 * sum(map(syllables, ws)) / len(ws) - 15.59
    if grade > target:
        warns.append(f"reading grade {grade:.1f} (aim for {target:.0f} or lower): shorter sentences, plainer words")
    long = [s.strip() for s in sents if len(s.split()) > 25]
    if long:
        warns.append(f"{len(long)} sentence(s) over 25 words, e.g. '{long[0][:60]}...'")


def check_hook(text, cfg, errs, warns):
    n = len(words(text))
    if n > cfg["hook_max_words"]:
        errs.append(f"hook has {n} words (max {cfg['hook_max_words']}): cut to the result")
    if SLOW_OPENERS.match(text.strip()):
        errs.append("slow opener: start with the result or the problem, not a greeting or 'today'")
    if text.rstrip().endswith("?"):
        warns.append("hook is a question: a plain statement of the result usually stops the scroll better")
    if not re.search(r"\d|\b(you|your|my|i)\b", text, re.I):
        warns.append("no number and no person (you / my): concrete hooks beat abstract ones")
    h = cfg["highlight"]
    if h:
        marks = re.findall(rf"{re.escape(h)}[^{re.escape(h)}]+{re.escape(h)}", text)
        if len(marks) != 1:
            errs.append(f"{len(marks)} highlighted words (exactly 1, like {h}this{h})")
    always(text, cfg, errs, warns)


def check_caption(text, cfg, errs, warns):
    body = text.strip()
    cut = cfg["caption_preview_chars"]
    first = body.splitlines()[0] if body else ""
    print(f"Before 'more' ({cut} chars): {body[:cut]!r}")
    if len(first) > cut:
        warns.append(f"line 1 runs past the 'more' cut: the point must land in the first {cut} characters")
    if SLOW_OPENERS.match(first):
        errs.append("slow first line: start with the result or the problem")
    tags = HASHTAG.findall(text)
    if len(tags) > cfg["max_hashtags"]:
        errs.append(f"{len(tags)} hashtags (max {cfg['max_hashtags']})")
    ctas = len(CTA.findall(text))
    if ctas == 0:
        warns.append("no call to action (comment / save / send / follow)")
    elif ctas > 2:
        warns.append(f"{ctas} calls to action: pick one")
    if cfg["require_cost"] and not COST.search(text):
        errs.append("no cost shown (a price, 'free', or a number with a currency)")
    if re.search(r"https?://|www\.", text):
        warns.append("link in the caption: on Instagram it is not clickable; point to your bio")
    emoji = len(re.findall(r"[\U0001F300-\U0001FAFF☀-➿]", text))
    if emoji > cfg["max_emoji"]:
        warns.append(f"{emoji} emoji (your limit is {cfg['max_emoji']})")
    always(text, cfg, errs, warns)


def main(argv):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    if len(argv) < 2 or argv[0] not in ("hook", "caption", "text"):
        print(__doc__)
        return 2
    mode = argv[0]
    text = Path(argv[argv.index("--file") + 1]).read_text("utf-8") if "--file" in argv else argv[1]
    cfg = load_config(argv)
    errs, warns = [], []
    {"hook": check_hook, "caption": check_caption, "text": always}[mode](text, cfg, errs, warns)
    for e in errs:
        print(f"ERROR  {e}")
    for w in warns:
        print(f"WARN   {w}")
    print("PASS" if not errs else "FAIL", f"({len(errs)} errors, {len(warns)} warnings)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
