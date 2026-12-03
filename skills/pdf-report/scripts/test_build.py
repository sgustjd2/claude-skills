import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "templates" / "body.html"


def filled():
    return re.sub(r"\{\{[^{}]*\}\}", "value", TEMPLATE.read_text(encoding="utf-8"))


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.mkdtemp())

    def test_filled_template_renders_without_script_access(self):
        page = build.render(filled(), self.base)
        self.assertIn("default-src 'none'", page)

    def test_unfilled_template_is_refused(self):
        with self.assertRaisesRegex(build.ReportError, "placeholders"):
            build.render(TEMPLATE.read_text(encoding="utf-8"), self.base)

    def test_sensitive_values_are_refused(self):
        for value in ("server 192.168." + "0.7", "C:\\Users\\" + "someone", "/home/" + "someone/run.log"):
            with self.subTest(value=value), self.assertRaises(build.ReportError):
                build.render(f"<h1>t</h1><p>{value}</p>", self.base)

    def test_image_example_in_a_comment_is_ignored(self):
        self.assertNotIn("shot.png", build.render('<h1>t</h1><!-- <img src="shot.png"> -->', self.base))

    def test_local_image_is_embedded_and_outside_file_is_refused(self):
        (self.base / "a.png").write_bytes(b"\x89PNG")
        self.assertIn("data:image/png;base64,", build.render('<h1>t</h1><img src="a.png">', self.base))
        self.assertIn("data:image/png;base64,", build.render("<h1>t</h1><img src='a.png'>", self.base))
        with self.assertRaisesRegex(build.ReportError, "outside"):
            build.render('<h1>t</h1><img src="../a.png">', self.base)


if __name__ == "__main__":
    unittest.main()
