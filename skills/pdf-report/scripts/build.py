"""Turn a body-only HTML fragment into a styled A4 report: HTML, PDF and optional page PNGs.

  python build.py body.html -o report.html [--png preview]

PDF needs Edge, Chrome or Chromium. PNG previews need pypdfium2 and Pillow.
"""
import argparse
import base64
import html
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

IMAGE_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
               ".gif": "image/gif", ".webp": "image/webp", ".svg": "image/svg+xml"}
# Reports get passed around, so refuse values that should not leave the machine.
SENSITIVE = {
    "private IP address": r"\b(?:10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2})\b",
    "user home path": r"(?:[A-Za-z]:\\Users\\|/home/|/Users/)[^\s<>\"'\\/]+",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "access token": r"\b(?:ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20,})",
}
# Scripts stay blocked; the only network access allowed is the web font.
CSP = ("default-src 'none'; style-src 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src https://fonts.gstatic.com; img-src data:")
FONTS = ("https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;600"
         "&family=IBM+Plex+Mono:wght@400;500&display=swap")
CSS = """
:root { --ink: #20282e; --dim: #67707a; --rule: #dde1e5; --wash: #f0f2f3; --accent: #2f5d96; --accent-wash: #e9f0f9;
  --good: #1f7561; --good-wash: #e5f3ee; --warn: #94363d;
  --sans: "IBM Plex Sans KR", "Pretendard", "Malgun Gothic", "Apple SD Gothic Neo", sans-serif;
  --mono: "IBM Plex Mono", Consolas, "Malgun Gothic", monospace; }
@page { size: A4; margin: 14mm; }
* { box-sizing: border-box; }
body { margin: 0; color: var(--ink); font: 12px/1.62 var(--sans); word-break: keep-all; overflow-wrap: anywhere;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }
h1 { margin: 0 0 6px; font-size: 22px; font-weight: 600; }
h2 { margin: 24px 0 9px; font-size: 16px; font-weight: 600; break-after: avoid; }
h3 { margin: 20px 0 8px; font-size: 13.5px; font-weight: 600; break-after: avoid; }
h4 { margin: 0 0 7px; font-size: 12.5px; font-weight: 600; }
b, strong, th { font-weight: 600; }
p { margin: 0 0 10px; }
p.sub, p.lead { color: var(--dim); break-after: avoid; }
a { color: var(--accent); }
code { padding: 1px 5px; font: 10.5px var(--mono); background: var(--wash); border-radius: 4px; }

.panel { margin: 0 0 12px; padding: 6px 14px 8px; border: 1px solid var(--rule); border-radius: 10px; }
table { width: 100%; border-collapse: collapse; font-size: 11px; }
th, td { padding: 6px; text-align: left; vertical-align: top; border-bottom: 1px solid var(--rule); }
th { padding-top: 9px; font-size: 10.5px; color: var(--dim); }
tr { break-inside: avoid; }
tr:last-child td { border-bottom: 0; }

ol.numbered { margin: 0; padding: 6px 0 0; list-style: none; counter-reset: item; }
ol.numbered > li { position: relative; margin-bottom: 15px; padding-left: 30px; counter-increment: item; break-inside: avoid; }
ol.numbered > li:last-child { margin-bottom: 4px; }
ol.numbered > li::before { content: counter(item); position: absolute; left: 2px; font: 500 14px var(--mono); color: var(--accent); }
ol.numbered b { display: block; margin-bottom: 2px; font-size: 12.5px; }
ol.numbered small { display: block; margin-top: 3px; font-size: 11px; color: var(--dim); }

ol.flow { margin: 0; padding: 0; list-style: none; counter-reset: step; }
ol.flow > li { position: relative; padding: 9px 0 9px 38px; border-bottom: 1px solid var(--rule); counter-increment: step; break-inside: avoid; }
ol.flow > li:last-child { border-bottom: 0; }
ol.flow > li::before { content: counter(step); position: absolute; left: 16px; font-family: var(--mono); color: var(--dim); }
.pill { display: inline-block; margin-left: 6px; padding: 0 9px; font-size: 11px; color: var(--dim); background: var(--wash); border-radius: 10px; }
.pill.blue { color: var(--accent); background: var(--accent-wash); }
.pill.green { color: var(--good); background: var(--good-wash); }

blockquote { margin: 0 0 10px; padding: 0 0 0 13px; border-left: 3px solid var(--rule); break-inside: avoid; }
blockquote.limit { border-left-color: var(--warn); }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin: 0 0 12px; }
.cell { padding: 13px 15px; border: 1px solid var(--rule); border-radius: 10px; break-inside: avoid; }
.cell p { margin: 0; }

.shots { display: flex; gap: 6px; padding: 8px 0 4px; }
.shots img { flex: 1; min-width: 0; }
img { display: block; max-width: 100%; height: auto; margin: 0 auto; }
.caption { margin: 6px 0 2px; font-size: 11px; color: var(--dim); }
.source { margin: 0 0 9px; overflow: hidden; border: 1px solid var(--rule); border-radius: 10px; }
.source > div { padding: 11px 14px; border-bottom: 1px solid var(--rule); color: var(--dim); break-after: avoid; }
.source > div code { margin-right: 9px; padding: 0; font-size: 13px; color: var(--ink); background: none; }
.source pre { margin: 0; padding: 12px 14px; font: 9.5px/1.8 var(--mono); background: var(--wash); white-space: pre-wrap; }
.keep { break-inside: avoid; }
.newpage { margin-top: 0; break-before: page; }
"""


class ReportError(Exception):
    pass


def check(text, where):
    found = [f"{where}: looks like a {label}" for label, pattern in SENSITIVE.items() if re.search(pattern, text)]
    if found:
        raise ReportError("\n".join(found))


def inline_images(body, base):
    """Embed local images; only files inside the body's folder are allowed."""
    def embed(match):
        source = html.unescape(match.group(3))
        if source.startswith("data:"):
            return match.group(0)
        path = (base / source).resolve()
        if not path.is_relative_to(base.resolve()):
            raise ReportError(f"image outside the report folder: {source}")
        kind = IMAGE_TYPES.get(path.suffix.lower())
        if not kind or not path.is_file():
            raise ReportError(f"missing or unsupported image: {source}")
        if kind == "image/svg+xml":
            check(path.read_text(encoding="utf-8-sig"), source)
        return f"{match.group(1)}data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}{match.group(2)}"

    return re.sub(r"""(<img\b[^>]*?\bsrc=(["']))(.*?)\2""", embed, body)


def render(body, base):
    check(body, "body")
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)  # examples inside comments are not content
    title = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
    if not title:
        raise ReportError("the body needs an <h1> title")
    left = sorted(set(re.findall(r"\{\{[^{}]*\}\}", body)))
    if left:
        raise ReportError("unfilled placeholders: " + ", ".join(left[:5]))
    name = html.escape(html.unescape(re.sub(r"<[^>]+>", "", title.group(1))).strip())
    return (f"<!doctype html><html lang='ko'><head><meta charset='utf-8'>"
            f'<meta http-equiv="Content-Security-Policy" content="{CSP}"><title>{name}</title>'
            f'<link rel="stylesheet" href="{html.escape(FONTS)}"><style>{CSS}</style></head><body>{inline_images(body, base)}</body></html>')


def find_browser():
    candidates = [shutil.which(n) for n in ("msedge", "chrome", "google-chrome", "chromium", "chromium-browser")]
    for root in (r"C:\Program Files (x86)", r"C:\Program Files"):
        candidates += [rf"{root}\Microsoft\Edge\Application\msedge.exe", rf"{root}\Google\Chrome\Application\chrome.exe"]
    candidates.append("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    return next((c for c in candidates if c and Path(c).is_file()), None)


def to_pdf(page, pdf):
    browser = find_browser()
    if not browser:
        raise ReportError("no Edge or Chrome found; open the HTML and print it to PDF")
    pdf.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        subprocess.run([browser, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=10000",
                        f"--user-data-dir={profile}", f"--print-to-pdf={pdf.resolve()}", page.resolve().as_uri()],
                       check=True, timeout=120, capture_output=True)  # the time budget lets the web font load
        previous = -1
        for _ in range(60):  # on Windows the launcher can exit before the file is finished
            size = pdf.stat().st_size if pdf.is_file() else -1
            if size > 0 and size == previous:
                return
            previous = size
            time.sleep(0.5)
    raise ReportError("the browser finished without writing a PDF")


def to_png(pdf, folder):
    try:
        import pypdfium2
    except ImportError:
        print("PNG skipped: pip install pypdfium2 Pillow")
        return
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("page[0-9][0-9].png"):
        old.unlink()
    document = pypdfium2.PdfDocument(pdf)
    try:
        for index in range(len(document)):
            document[index].render(scale=1.4).to_pil().save(folder / f"page{index + 1:02d}.png")
        print(f"PNG: {folder} ({len(document)} pages)")
    finally:
        document.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("body", type=Path)
    parser.add_argument("-o", "--out", type=Path, required=True, help="output HTML file")
    parser.add_argument("--png", type=Path, help="folder for page previews")
    args = parser.parse_args(argv)
    try:
        args.out.write_text(render(args.body.read_text(encoding="utf-8-sig"), args.body.parent), encoding="utf-8")
        print(f"HTML: {args.out}")
        pdf = args.out.with_suffix(".pdf")
        to_pdf(args.out, pdf)
        print(f"PDF: {pdf}")
        if args.png:
            to_png(pdf, args.png)
    except (ReportError, OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"[failed] {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
