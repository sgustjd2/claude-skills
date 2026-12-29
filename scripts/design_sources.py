#!/usr/bin/env python3
"""Collect new posts from the design channels behind skills/consistent-ui.

  python3 scripts/design_sources.py fetch --out DIR   # new posts as text and video frames -> DIR
  python3 scripts/design_sources.py mark --out DIR    # record DIR as reviewed

Needs yt-dlp to list YouTube videos and ego-browser to watch them and to read Instagram
(signed in). Transcripts, captions and frames belong to their authors: keep DIR outside
the repository.
"""

import argparse
import base64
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

YOUTUBE_JS = """
const task = await createTaskSpace(%(space)s);
try {
  const page = task.page("p1");
  for (const id of %(ids)s) {
    let v;
    try {
      await page.goto("https://www.youtube.com/watch?v=" + id);
      v = await page.evaluate(() => {
        const r = window.ytInitialPlayerResponse || {};
        return { status: r.playabilityStatus?.status || "UNKNOWN", reason: r.playabilityStatus?.reason || "",
          length: +(r.videoDetails?.lengthSeconds || 0), description: r.videoDetails?.shortDescription || "",
          captions: !!r.captions?.playerCaptionsTracklistRenderer?.captionTracks?.length };
      });
      if (v.status === "UNKNOWN" || /bot|봇/i.test(v.reason)) { console.log("STOP " + (v.reason || "no player on the page")); break; }
      v.id = id; v.segments = []; v.sheet = ""; v.frames = 0;
      if (v.status === "OK" && v.captions) {
        const lines = "ytd-transcript-segment-renderer, transcript-segment-view-model";
        const button = "ytd-video-description-transcript-section-renderer button";
        try {
          await page.waitForFunction((b) => document.querySelector(b), button, { timeout: 15000 });
          await page.evaluate((b) => document.querySelector(b).click(), button);
          await page.waitForFunction((l) => document.querySelector(l), lines, { timeout: 15000 });
          v.segments = await page.evaluate((l) => [...document.querySelectorAll(l)].map((e) => e.innerText.replace(/\\s+/g, " ").trim()), lines);
        } catch {}
      }
      if (v.status === "OK" && v.length) {
        try { await page.waitForFunction(() => { const m = document.querySelector("video.html5-main-video"); if (m) m.muted = true; return m?.videoWidth && !document.querySelector(".ad-showing"); }, undefined, { timeout: 45000 }); } catch {}
        const count = Math.min(12, Math.max(4, Math.round(v.length / 5)));
        Object.assign(v, await page.evaluate(async ({ count, length }) => {
          const m = document.querySelector("video.html5-main-video");
          if (!m?.videoWidth || document.querySelector(".ad-showing")) return {};
          m.pause();
          const w = 480, h = Math.round(w * m.videoHeight / m.videoWidth), cols = 4;
          const c = document.createElement("canvas");
          c.width = w * cols; c.height = h * Math.ceil(count / cols);
          const g = c.getContext("2d");
          let frames = 0;
          for (let i = 0; i < count; i++) {
            m.currentTime = length * (i + 0.5) / count;
            for (let n = 0; n < 60 && (m.seeking || m.readyState < 2); n++) await new Promise((r) => setTimeout(r, 100));
            if (m.seeking || m.readyState < 2) continue;
            g.drawImage(m, (frames %% cols) * w, Math.floor(frames / cols) * h, w, h);
            frames++;
          }
          return { frames, sheet: frames ? c.toDataURL("image/jpeg", 0.8) : "" };
        }, { count, length: v.length }));
      }
    } catch (e) { console.log("SKIP " + id + " " + String(e).slice(0, 200)); continue; }
    console.log("VIDEO" + JSON.stringify(v));
  }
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


def watch(items, out, space):
    """Description, transcript and a frame sheet per video. Videos missing from the result were not seen."""
    script = YOUTUBE_JS % {"space": json.dumps(space), "ids": json.dumps([i["id"] for i in items])}
    try:
        r = run(["ego-browser", "nodejs"], input=script)
        stdout = r.stdout
        if "VIDEO" not in stdout and "STOP" not in stdout:
            print(f"  FAIL ego lite opened no video: {(r.stderr or stdout).strip()[-200:]}")
    except subprocess.TimeoutExpired as exc:
        stdout = (exc.stdout or b"").decode("utf-8", "replace")
    results = {}
    for line in stdout.splitlines():
        if line.startswith("SKIP"):
            print(f"  {line}")
        if line.startswith("STOP"):
            print(f"  {line}: the remaining videos wait for the next run")
        if not line.startswith("VIDEO"):
            continue
        v = json.loads(line[5:])
        frames = None
        if v["sheet"]:
            frames = out / f"{space.split()[-1]}_{v['id']}.jpg"
            frames.write_bytes(base64.b64decode(v["sheet"].partition(",")[2]))
        lost = v["captions"] and not v["segments"]
        text = ""
        if v["status"] == "OK" and not lost and (v["segments"] or v["description"] or frames):
            text = f"[length] {v['length']}s\n\n[description]\n{v['description']}\n\n[transcript]\n" + "\n".join(v["segments"])
        print(f"  {v['id']}: {v['status']}, {v['length']}s, transcript {len(v['segments'])} lines, frames {v['frames']}")
        locked = v["status"] == "UNPLAYABLE" and bool(re.search("회원|member", v["reason"]))
        results[v["id"]] = (text, frames, locked)
    return results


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
    state = load()
    report, failed = [], False
    for source in state["sources"]:
        seen = set(source["seen"])
        try:
            items = (youtube_new if source["type"] == "youtube" else instagram_new)(source, seen)
        except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
            print(f"FAIL {source['name']}: {exc}")
            failed = True
            continue
        print(f"{source['name']}: new {len(items)}, taking {min(len(items), limit)}")
        items = items[:limit]
        if source["type"] == "youtube":
            seen_now = watch(items, out, f"design sources {source['name']}") if items else {}
            # A video that was not opened stays out of new.json, so mark() neither counts a try nor records it.
            items = [i for i in items if i["id"] in seen_now]
        for item in items:
            text, frames, locked = (item.pop("text"), None, False) if "text" in item else seen_now[item["id"]]
            path = out / f"{source['name']}_{item['id']}.txt"
            if text:
                path.write_text(text, encoding="utf-8")
            report.append({**item, "source": source["name"], "file": str(path) if text else None, "frames": str(frames) if frames else None, "locked": locked})
    (out / "new.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"total {len(report)}, with text {sum(1 for r in report if r['file'])}, members only {sum(1 for r in report if r['locked'])}")
    return 1 if failed else 0


def mark(out):
    state = load()
    by_name = {s["name"]: s for s in state["sources"]}
    for item in json.loads((out / "new.json").read_text(encoding="utf-8")):
        source = by_name[item["source"]]
        tries = source.setdefault("no_text_yet", {})
        # Members-only videos cannot be read later either, so they are recorded at once.
        if not item["file"] and not item["locked"]:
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
