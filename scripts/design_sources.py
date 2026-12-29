#!/usr/bin/env python3
"""Collect new posts from the design channels behind skills/consistent-ui.

  python3 scripts/design_sources.py fetch --out DIR   # new transcripts and captions -> DIR
  python3 scripts/design_sources.py mark --out DIR    # record DIR as reviewed

Needs yt-dlp for YouTube and ego-browser (signed in) for Instagram. Transcripts and
captions belong to their authors: keep DIR outside the repository.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "sources" / "design" / "state.json"
MAX_TRIES = 3

INSTAGRAM_JS = """
const task = await createTaskSpace(%(space)s);
try {
  const page = task.page("p1");
  await page.goto(%(url)s);
  await page.waitForSelector('a[href*="/p/"], a[href*="/reel/"]', { timeout: 20000 });
  const seen = new Set(%(seen)s);
  const found = new Map();
  for (let i = 0; i < 25; i++) {
    const items = await page.evaluate(() => [...document.querySelectorAll('a[href*="/p/"], a[href*="/reel/"]')]
      .map((a) => ({ id: a.getAttribute("href").split("/").filter(Boolean).pop(), text: a.querySelector("img")?.alt || "" })));
    items.forEach((x) => found.set(x.id, x));
    if (items.filter((x) => seen.has(x.id)).length >= 6) break;
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await new Promise((r) => setTimeout(r, 1200));
  }
  console.log("RESULT" + JSON.stringify([...found.values()].filter((x) => !seen.has(x.id))));
} finally {
  await task.finish({ keep: [] });
}
"""


def load():
    return json.loads(STATE.read_text(encoding="utf-8"))


def run(cmd, **kwargs):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=600, **kwargs)


def youtube_new(source, seen):
    items, reached = [], False
    for tab in source["tabs"]:
        r = run(["yt-dlp", "--flat-playlist", "--playlist-end", "300", "--print", "%(id)s\t%(title)s", f"{source['url']}/{tab}"])
        if r.returncode == 0:
            reached = True
        for line in r.stdout.splitlines():
            vid, _, title = line.partition("\t")
            if vid and vid not in seen:
                items.append({"id": vid, "title": title, "url": f"https://www.youtube.com/watch?v={vid}"})
    if not reached:
        raise RuntimeError(f"cannot list {source['url']}")
    return items


class RateLimited(Exception):
    pass


def transcript(vid, tmp):
    r = run(["yt-dlp", "--skip-download", "--ignore-no-formats-error", "--write-auto-subs", "--write-subs",
         "--sub-langs", "ko-orig,ko", "--sub-format", "json3", "--no-progress",
         "--extractor-args", "youtube:player_skip=js", "-o", str(tmp / "%(id)s.%(ext)s"),
         f"https://www.youtube.com/watch?v={vid}"])
    files = sorted(tmp.glob(f"{vid}.*.json3"))
    if not files:
        if "HTTP Error 429" in r.stderr:
            raise RateLimited
        print(f"  no transcript {vid}: {(r.stderr.strip().splitlines() or ['no subtitles'])[-1][:200]}")
        return ""
    out, last = [], -99
    for event in json.loads(files[0].read_text(encoding="utf-8")).get("events", []):
        text = "".join(seg.get("utf8", "") for seg in event.get("segs", [])).strip()
        if not text:
            continue
        sec = event["tStartMs"] // 1000
        if sec - last >= 60:
            out.append(f"\n[{sec // 60}:{sec % 60:02d}]")
            last = sec
        out.append(text)
    return re.sub(" +", " ", " ".join(out)).strip()


def instagram_new(source, seen):
    script = INSTAGRAM_JS % {
        "space": json.dumps(f"design sources {source['name']}"),
        "url": json.dumps(source["url"]),
        "seen": json.dumps(sorted(seen)),
    }
    r = run(["ego-browser", "nodejs"], input=script)
    match = re.search(r"^RESULT(\[.*\])$", r.stdout, flags=re.M)
    if not match:
        raise RuntimeError(f"cannot read {source['url']}: {(r.stderr or r.stdout).strip()[-200:]}")
    return json.loads(match.group(1))


def fetch(out, limit):
    if ROOT in out.resolve().parents or out.resolve() == ROOT:
        sys.exit("error: --out must be outside the repository")
    out.mkdir(parents=True, exist_ok=True)
    tmp = out / "raw"
    tmp.mkdir(exist_ok=True)
    state = load()
    report, failed, limited = [], False, False
    for source in state["sources"]:
        seen = set(source["seen"])
        try:
            items = (youtube_new if source["type"] == "youtube" else instagram_new)(source, seen)
        except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
            print(f"FAIL {source['name']}: {exc}")
            failed = True
            continue
        print(f"{source['name']}: new {len(items)}, taking {min(len(items), limit)}")
        for item in items[:limit]:
            text = item.pop("text", None)
            if text is None:
                if limited:
                    break
                try:
                    text = transcript(item["id"], tmp)
                except RateLimited:
                    # Left out of new.json, so mark() neither counts a try nor records it as seen.
                    print("  LIMIT YouTube returned HTTP 429: skipping the remaining videos until the next run")
                    limited = True
                    break
            path = out / f"{source['name']}_{item['id']}.txt"
            if text:
                path.write_text(text, encoding="utf-8")
            report.append({**item, "source": source["name"], "file": str(path) if text else None})
    (out / "new.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"total {len(report)}, with text {sum(1 for r in report if r['file'])}")
    return 1 if failed else 0


def mark(out):
    state = load()
    by_name = {s["name"]: s for s in state["sources"]}
    for item in json.loads((out / "new.json").read_text(encoding="utf-8")):
        source = by_name[item["source"]]
        tries = source.setdefault("no_text_yet", {})
        if not item["file"]:
            tries[item["id"]] = tries.get(item["id"], 0) + 1
            if tries[item["id"]] < MAX_TRIES:
                continue
        tries.pop(item["id"], None)
        if item["id"] not in source["seen"]:
            source["seen"].append(item["id"])
    save(state)
    return 0


def save(state):
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["fetch", "mark"])
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--limit", type=int, default=15, help="max new posts per source")
    args = ap.parse_args()
    return fetch(args.out, args.limit) if args.command == "fetch" else mark(args.out)


if __name__ == "__main__":
    sys.exit(main())
