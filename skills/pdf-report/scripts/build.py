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
# Nothing in the page may run script or load anything from the network.
CSP = "default-src 'none'; style-src 'unsafe-inline'; img-src data:"
CSS = """
@page { size: A4; margin: 15mm 14mm; }
* { box-sizing: border-box; }
body { margin: 0; color: #222831; font: 11.5px/1.65 Pretendard, "Apple SD Gothic Neo", "Malgun Gothic", "Noto Sans KR", sans-serif;
  word-break: keep-all; overflow-wrap: anywhere; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
h1 { margin: 0; padding: 18px 20px; font-size: 21px; color: #fff; background: #134e4a; }
h1 + p { margin: 0 0 18px; padding: 9px 20px; background: #ccfbf1; }
h2 { margin: 24px 0 9px; padding-bottom: 4px; font-size: 15px; color: #134e4a; border-bottom: 2px solid #134e4a; break-after: avoid; }
h3 { margin: 16px 0 6px; font-size: 12.5px; break-after: avoid; }
p, ul, ol { margin: 0 0 9px; }
.summary { padding: 12px 16px 4px; background: #f0fdfa; border-top: 3px solid #0d9488; break-inside: avoid; }
.note { padding: 8px 12px; background: #fff7ed; border: 1px solid #fdba74; break-inside: avoid; }
table { width: 100%; margin: 0 0 12px; border-collapse: collapse; font-size: 10.5px; }
th, td { padding: 5px 8px; text-align: left; vertical-align: top; border: 1px solid #d1d5db; }
th { background: #e5e7eb; }
tr:nth-child(odd) td { background: #f9fafb; }
tr { break-inside: avoid; }
pre { padding: 10px 12px; font: 9.5px/1.6 Consolas, "D2Coding", monospace; background: #f3f4f6; white-space: pre-wrap; }
code { font-family: Consolas, "D2Coding", monospace; font-size: .93em; background: #f3f4f6; padding: 0 3px; }
img { display: block; max-width: 100%; margin: 0 auto 10px; }
a { color: #0f766e; }
.keep { break-inside: avoid; }
.newpage { break-before: page; }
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
            f"<style>{CSS}</style></head><body>{inline_images(body, base)}</body></html>")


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
        subprocess.run([browser, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={profile}",
                        f"--print-to-pdf={pdf.resolve()}", page.resolve().as_uri()], check=True, timeout=120, capture_output=True)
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
