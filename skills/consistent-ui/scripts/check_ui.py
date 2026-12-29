#!/usr/bin/env python3
"""Static check for UI consistency: emoji icons, values outside the token file, unloaded fonts.

Usage: python3 check_ui.py <file-or-dir>... [--tokens tokens.css] [--components components.css]
Exit code 1 when there is at least one error. Put `ui-check-ignore` on a line to skip it.
"""

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

CSS_EXT = {".css", ".scss"}
MARKUP_EXT = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", ".svelte-kit", "coverage", "vendor"}
TOKEN_NAMES = ("tokens.css", "tokens.scss", "theme.css", "globals.css")
COMPONENT_NAMES = ("components.css", "components.scss")

EMOJI = re.compile("[\U0001F1E6-\U0001F1FF\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]+")
RAW_COLOR = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|oklch|oklab|lab|lch)\([^)]*\)")
DECL = re.compile(r"(?<![\w-])([a-z-]+)\s*:\s*([^;{}]+)")
TW_RAW = re.compile(r"(?<![\w-])(?:text|bg|border|fill|stroke|rounded|font|shadow|ring|from|to|via|h|p[xytblr]?|gap)-\[[^\]]*(?:#|px|rem|rgb|hsl)[^\]]*\]")
JS_COLOR = re.compile(r"""(?<!href=)(?<!id=)(?<!to=)["'`](#[0-9a-fA-F]{3,8})["'`]""")
CONTROL = re.compile(r"(?:^|[\s,>+~])(?:button|input|select|textarea)\b|\.[\w-]*(?:btn|button|input|select)\b", re.I)
SYSTEM_FONTS = {"system-ui", "-apple-system", "blinkmacsystemfont", "sans-serif", "serif", "monospace",
                "ui-sans-serif", "ui-monospace", "ui-serif", "inherit", "arial", "helvetica", "georgia",
                "apple sd gothic neo", "malgun gothic", "segoe ui", "roboto", "helvetica neue"}
TOKEN_ONLY = {
    "font-size": "글자 크기", "font-weight": "글자 두께", "font-family": "폰트",
    "border-radius": "모서리", "box-shadow": "그림자",
}
KEYWORDS = {"0", "none", "inherit", "initial", "unset", "100%", "50%"}
SPACING = re.compile(r"^(?:margin|padding|gap|row-gap|column-gap)(?:-|$)")


def blank(match):
    return re.sub(r"[^\n]", " ", match.group(0))


def strip_comments(text, ext):
    text = re.sub(r"/\*.*?\*/", blank, text, flags=re.S)
    if ext in MARKUP_EXT:
        text = re.sub(r"<!--.*?-->", blank, text, flags=re.S)
    if ext in {".jsx", ".tsx"}:
        text = re.sub(r"(?<!:)//[^\n]*", blank, text)
    return text


def css_only(text, ext):
    """Keep only CSS (style blocks and style attributes), preserving line numbers."""
    if ext in CSS_EXT:
        return text
    keep = [" " if c != "\n" else "\n" for c in text]
    for pattern in (r"<style[^>]*>(.*?)</style>", r"\sstyle=\"([^\"]*)\"", r"\sstyle='([^']*)'"):
        for m in re.finditer(pattern, text, flags=re.S):
            keep[m.start(1):m.end(1)] = text[m.start(1):m.end(1)]
            if m.end(1) < len(keep) and keep[m.end(1)] == " ":
                keep[m.end(1)] = ";"
    return "".join(keep)


def collect(paths):
    files = []
    for raw in paths:
        p = Path(raw)
        if not p.exists():
            sys.exit(f"error: not found: {p}")
        found = [p] if p.is_file() else p.rglob("*")
        for f in found:
            if f.is_file() and f.suffix in CSS_EXT | MARKUP_EXT and not f.name.endswith(".min.css"):
                if p.is_file() or not SKIP_DIRS & set(f.relative_to(p).parts):
                    files.append(f)
    return sorted(set(files))


def pick(files, explicit, names):
    if explicit:
        return {Path(explicit).resolve()}
    return {f.resolve() for f in files if f.name in names}


def selector_at(css, pos):
    start = css.rfind("{", 0, pos)
    if start < 0 or css.rfind("}", 0, pos) > start:
        return ""
    return css[max(css.rfind("}", 0, start), css.rfind("{", 0, start), css.rfind(";", 0, start)) + 1:start].strip()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--tokens")
    ap.add_argument("--components")
    args = ap.parse_args()

    files = collect(args.paths)
    if not files:
        sys.exit("error: no HTML/CSS/JSX/TSX/Vue/Svelte files found")
    tokens = pick(files, args.tokens, TOKEN_NAMES)
    components = pick(files, args.components, COMPONENT_NAMES)

    errors, warnings = defaultdict(list), defaultdict(list)
    everything, gradients, glass = "", [], []

    for f in files:
        raw = f.read_text(encoding="utf-8", errors="replace")
        ext = f.suffix
        text = strip_comments(raw, ext)
        text = "\n".join("" if "ui-check-ignore" in r else t for r, t in zip(raw.split("\n"), text.split("\n")))
        everything += "\n" + text
        is_token = f.resolve() in tokens
        is_component = f.resolve() in components

        def where(pos):
            return f"{f}:{text.count(chr(10), 0, pos) + 1}"

        for m in EMOJI.finditer(text):
            errors["이모지·기호 글자를 아이콘으로 사용 (SVG 아이콘 세트로 교체)"].append(f"{where(m.start())}  {m.group(0)}")

        css = css_only(text, ext)
        for m in DECL.finditer(css):
            prop, value = m.group(1), m.group(2).strip()
            if "gradient(" in value:
                gradients.append(where(m.start()))
            if prop.endswith("backdrop-filter") and value != "none":
                glass.append(where(m.start()))
            if is_token:
                continue
            at = f"{where(m.start())}  {prop}: {value[:60]}"
            if RAW_COLOR.search(value) and prop != "--swatch":  # product colour, not a design choice
                errors["토큰 파일 밖의 직접 지정 색"].append(at)
            if prop in TOKEN_ONLY and "var(" not in value and value.lower() not in KEYWORDS and not value.endswith("em") \
                    or prop in TOKEN_ONLY and value.endswith("rem") and "var(" not in value:
                errors[f"토큰을 쓰지 않은 {TOKEN_ONLY[prop]}"].append(at)
            if SPACING.match(prop):
                odd = [n for n in re.findall(r"(?<![\w.-])(\d+(?:\.\d+)?)px", value) if float(n) % 4 and float(n) > 2]
                if odd:
                    warnings["4의 배수가 아닌 여백"].append(at)
            if not is_component and prop in {"height", "min-height", "border-radius", "font-size", "font-weight"} \
                    and CONTROL.search(selector_at(css, m.start())):
                errors["공통 컴포넌트 밖에서 버튼·입력창 모양을 다시 정의"].append(at)

        if ext in {".html", ".htm"} and re.search(r"<html\b", text, re.I) and not re.search(r"<meta[^>]+name=[\"']?viewport", text, re.I):
            errors["viewport 메타 태그 없음 (모바일 배치가 적용되지 않음)"].append(str(f))

        if ext in MARKUP_EXT:
            for m in TW_RAW.finditer(text):
                errors["Tailwind 임의값 (토큰 클래스로 교체)"].append(f"{where(m.start())}  {m.group(0)}")
            for m in JS_COLOR.finditer(text):
                if css[m.start(1)] != "#":
                    errors["토큰 파일 밖의 직접 지정 색"].append(f"{where(m.start())}  {m.group(1)}")

    if not tokens:
        errors["토큰 파일 없음"].append(f"{', '.join(TOKEN_NAMES)} 중 하나를 만들거나 --tokens로 지정")
    if len(gradients) > 1:
        warnings[f"그라디언트 {len(gradients)}곳 (강조 1곳만 권장)"] = gradients
    if len(glass) > 1:
        warnings[f"유리 효과 {len(glass)}곳 (떠 있는 바 1곳만 권장)"] = glass
    if re.search("[가-힣]", everything) and not re.search(r"keep-all|break-keep", everything):
        errors["한글 줄바꿈 미설정"].append("word-break: keep-all 이 없음")

    loaded = " ".join(re.findall(r"@font-face\s*{[^}]*}|@import[^;]+;|<link[^>]+>|next/font[^\n]*", everything)).lower()
    loaded = re.sub(r"[\s_+-]", "", loaded)
    for m in re.finditer(r"(?<![\w-])(?:font-family|--[\w-]*font[\w-]*)\s*:\s*([^;}]+)", everything):
        first = m.group(1).split(",")[0].strip().strip("\"'")
        if not first or "(" in first or re.match(r"^[\d.]", first) or first.lower() in SYSTEM_FONTS:
            continue
        key = re.sub(r"[\s_-]", "", first.lower()).replace("variable", "")
        if key not in loaded:
            msg = f"'{first}' 을 불러오는 @font-face·link·@import 가 없음"
            if msg not in errors["불러오지 않은 폰트"]:
                errors["불러오지 않은 폰트"].append(msg)

    for label, groups in (("ERROR", errors), ("WARN ", warnings)):
        for title, items in groups.items():
            if not items:
                continue
            print(f"{label} {title} — {len(items)}건")
            for item in items[:8]:
                print(f"        {item}")
            if len(items) > 8:
                print(f"        … 외 {len(items) - 8}건")
    total = sum(len(v) for v in errors.values())
    print(f"\n파일 {len(files)}개 검사: 오류 {total}건, 경고 {sum(len(v) for v in warnings.values())}건")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
