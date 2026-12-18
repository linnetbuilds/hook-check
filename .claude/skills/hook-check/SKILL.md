---
name: hook-check
description: Check a hook, caption or post before it goes out. Runs hook_check.py for the mechanical rules, then judges whether the first line says something worth stopping for, and offers up to three rewrites that also pass the script. Use when the user asks to check, score or improve a hook, caption, title or first line.
---

# hook-check

Two layers: a script for what a script can check, then your judgment for the rest.

## 1. Run the script

From the folder that holds `hook_check.py`:

```
python hook_check.py hook "the hook"
python hook_check.py caption --file caption.txt
python hook_check.py text --file post.md
```

ERROR lines must be fixed. WARN lines need a reason to stay. Settings are in `hook-check.json`;
the user's own banned phrases are in `banned_words.txt`.

## 2. Judge what the script cannot

Score each from 0 to 2 and say why in one line:

1. **Result first.** The hook states the outcome or the surprising point, not the topic.
   "I built a sales dashboard" is a topic. "My dashboard found $300 I was losing every week" is a result.
2. **Concrete.** A number, a name of a thing, a time, a price. Something a reader can picture.
3. **For the reader.** Someone who does not know the poster still understands it and sees why
   it matters to them. Read it as a stranger scrolling past.
4. **Honest.** Every number comes from something measured. No "10x", no "everyone is wrong".
   If it was measured once, it says so.
5. **One idea.** If the hook needs "and", it is probably two posts.

## 3. Report

- The text, PASS or FAIL from the script, the five scores.
- If the total is under 8 or the script fails: **up to three rewrites**. Each rewrite must pass
  the script (run it on each one). Keep the poster's voice; do not add hype, caps or emoji.
- Mark the one you recommend and say why in one line.
- Never invent a number for a rewrite. If a stronger hook needs a number you do not have, say
  which number to measure.
