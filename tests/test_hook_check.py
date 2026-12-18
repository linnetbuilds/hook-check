import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import hook_check  # noqa: E402


def run(*args):
    out = io.StringIO()
    with redirect_stdout(out):
        code = hook_check.main(list(args))
    return code, out.getvalue()


class HookTests(unittest.TestCase):
    def test_good_hook_passes(self):
        code, out = run("hook", "My dashboard found $300 I lost every week")
        self.assertEqual(code, 0, out)

    def test_too_long(self):
        code, out = run("hook", "This is a very long hook that keeps going and going on")
        self.assertEqual(code, 1)
        self.assertIn("words (max 8)", out)

    def test_slow_opener(self):
        code, out = run("hook", "Today my app saves time")
        self.assertEqual(code, 1)
        self.assertIn("slow opener", out)

    def test_em_dash(self):
        code, out = run("hook", "My app — it works")
        self.assertIn("em dash", out)
        self.assertEqual(code, 1)

    def test_question_warns_only(self):
        code, out = run("hook", "Is your checkout eating your budget?")
        self.assertEqual(code, 0)
        self.assertIn("question", out)

    def test_banned_phrase_and_quoted_mention(self):
        code, out = run("hook", "You won't believe my app")
        self.assertEqual(code, 1)
        self.assertIn("banned phrase", out)
        code, out = run("text", 'I stopped writing "you won\'t believe" in my posts.')
        self.assertEqual(code, 0, out)

    def test_ai_words_warn(self):
        code, out = run("text", "This pivotal tool will unlock your workflow.")
        self.assertEqual(code, 0)
        self.assertIn("AI-sounding words", out)


class CaptionTests(unittest.TestCase):
    def test_hashtags_and_link(self):
        text = "My shop reads prices from a sheet.\nSave this.\nhttps://example.com\n#a #b #c #d #e #f"
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "c.txt"
            p.write_text(text, encoding="utf-8")
            code, out = run("caption", "--file", str(p))
        self.assertEqual(code, 1)
        self.assertIn("6 hashtags", out)
        self.assertIn("link in the caption", out)

    def test_config_require_cost_and_highlight(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = Path(d) / "cfg.json"
            cfg.write_text(json.dumps({"require_cost": True, "highlight": "*"}), encoding="utf-8")
            code, out = run("caption", "My shop reads prices from a sheet. Save this.", "--config", str(cfg))
            self.assertIn("no cost shown", out)
            code, out = run("hook", "My shop runs on a *sheet*", "--config", str(cfg))
            self.assertEqual(code, 0, out)
            code, out = run("hook", "My shop runs on a sheet", "--config", str(cfg))
            self.assertIn("highlighted", out)


if __name__ == "__main__":
    unittest.main()
