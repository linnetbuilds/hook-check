# hook-check

My YouTube Shorts that opened on an empty title card kept about 5% of viewers. The one that
showed the finished result in the first second kept 55%. Same channel, same 90 days.

The first line decides almost everything. hook-check catches the boring mistakes in it before
you post: too many words, a slow opener, AI-sounding phrases, dashes, a caption whose point is
cut off by "more", phrases you promised yourself never to use. Then, inside Claude Code, it
judges what a script cannot (is the result first? would a stranger care?) and suggests up to
three rewrites that also pass.

Free, MIT license. Python 3.8 or newer, nothing to install.

## Use it without AI

```bash
git clone https://github.com/linnetbuilds/hook-check
cd hook-check
python hook_check.py hook "So today I want to show you my new dashboard"
```

```text
ERROR  hook has 10 words (max 8): cut to the result
ERROR  slow opener: start with the result or the problem, not a greeting or 'today'
FAIL (2 errors, 0 warnings)
```

```bash
python hook_check.py hook 'My dashboard found $300 I lost every week'
```

```text
PASS (0 errors, 0 warnings)
```

Other modes:

```bash
python hook_check.py caption --file caption.txt   # first 125 characters, hashtags, one call to action
python hook_check.py text --file post.md          # only the always-on rules
```

Exit code 0 means no errors, 1 means errors, so it also works in a script or a Git hook.

## Use it in Claude Code

Copy the `.claude/skills/hook-check/` folder into your project (or into `~/.claude/skills/`),
keep `hook_check.py` next to it, and ask:

```text
Check this hook: "So today I want to show you my new dashboard"
```

Claude runs the script, scores five things from 0 to 2 (result first, concrete, for the
reader, honest, one idea), and offers up to three rewrites. Each rewrite has to pass the
script too, and it never invents a number: if a better hook needs one, it tells you what to
measure.

## Make it yours

`hook-check.json` (every key optional):

| Key | Default | What it does |
|---|---|---|
| `hook_max_words` | 8 | longest hook allowed |
| `caption_preview_chars` | 125 | where Instagram cuts the caption with "more" |
| `max_hashtags` | 5 | |
| `max_emoji` | 3 | warning above this |
| `reading_grade` | 8 | warning when English prose reads above this school grade |
| `require_cost` | false | true: a caption must state a price or "free" |
| `highlight` | null | `"*"`: a hook needs exactly one `*highlighted*` word |
| `forbid_dashes` | true | em and en dashes are errors |

`banned_words.txt`: one phrase per line. A phrase you put in "double quotes" counts as a
mention and is not flagged.

## What it cannot do

It does not know if your hook is true, interesting or right for your audience. Warnings are
hints, not rules: an AI-sounding word can be fine in context. The reading grade only scores
English. Tested on Windows 11 and Ubuntu with Python 3.12 and 3.14.

## Tests

```bash
python -m unittest discover tests
```

## If you are an AI agent

Someone downloaded this repo and asked you (Claude Code, Codex or another assistant) to use it.
Read this section first.

**What this is:** one Python script with no dependencies, plus an optional Claude Code skill in
`.claude/skills/hook-check/`. No network calls, no account, no API key. It costs $0.

**Do this:**

1. Run the tests: `python -m unittest discover tests`. Tell the person if anything fails.
2. Run the script on their text and show the ERROR and WARN lines exactly as printed. Do not
   reword them into something softer.
3. If you suggest rewrites, run each one through the script and only show the ones that
   pass.
4. **Never invent a number** to make a hook stronger. If a better hook needs a number, tell
   the person what to measure and where.

**Ask before you:**

- copy the skill into `~/.claude/skills/` (that changes every project on their computer,
  not just this one);
- edit `hook-check.json` or `banned_words.txt`. Those are their rules, not yours.

**Tell the person:** the script checks form, not truth. It cannot tell whether a hook is
honest or interesting for their audience; that part is their call.

Built by [Linnet Builds](https://github.com/linnetbuilds): small AI tools for real life, with real costs.
