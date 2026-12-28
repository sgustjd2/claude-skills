#!/usr/bin/env python3
"""Install into an empty home and check the guards. Costs nothing: no site is captured."""

import json
import os
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WINDOWS = platform.system() == "Windows"
URL = "https://books.toscrape.com/"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cache = subprocess.run(["uv", "cache", "dir"], capture_output=True, text=True, check=True).stdout.strip()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as home:
        env = {**os.environ, "HOME": home, "USERPROFILE": home, "UV_CACHE_DIR": cache, "FAKE_TOKEN": "leak"}
        subprocess.run([sys.executable, "-B", str(HERE / "install.py")], env=env, check=True)
        script = Path(home) / ".claude" / "skills" / "site-lookup" / "scripts" / "lookup.py"

        def lookup(*args):
            return subprocess.run([sys.executable, "-B", str(script), *args], env=env, capture_output=True, text=True, encoding="utf-8")

        done = lookup("new", "책 제목", URL, "--dry-run")
        print(done.stdout, done.stderr)
        plan = json.loads(done.stdout)
        checks = {check["name"]: check["status"] for check in plan["checks"]}
        assert plan["status"] == "ok" and "error" not in checks.values(), checks
        assert plan["would_run"]["agent_provider"] == "chrome-mcp" and plan["would_run"]["headless"] is True
        assert checks["max_cost"] == "ok" and "books.toscrape.com" in plan["prompt"]
        assert WINDOWS or checks["sandbox"] == "ok"

        # Never without a sandbox by accident. The flag itself is only tried where it is refused.
        refused = lookup("new", "x", URL) if WINDOWS else lookup("new", "x", URL, "--no-sandbox", "--dry-run")
        assert refused.returncode != 0 and "--no-sandbox" in refused.stderr, refused

        client = Path(home) / ".local" / "share" / "site-lookup" / "home" / "runs" / "scripts" / "test"
        client.mkdir(parents=True)
        (client / "api_client.py").write_text(
            "import os, sys, requests\nprint('제목', sys.argv[1:], 'FAKE_TOKEN' in os.environ)\nsys.exit(3)\n", encoding="utf-8")
        (client / "requirements.txt").write_text("requests==2.33.1\n", encoding="utf-8")
        ran = lookup("run", "test", "a b")
        assert ran.returncode == 3 and ran.stdout.strip() == "제목 ['a b'] False", ran

        (client / "requirements.txt").write_text("requests==2.33.1\nunknown-package\n", encoding="utf-8")
        stopped = lookup("run", "test")
        assert stopped.returncode == 1 and "unknown-package" in stopped.stderr, stopped
        kept = lookup("save", "명언 목록", "https://quotes.toscrape.com/", str(client / "api_client.py"))
        assert kept.returncode == 0, kept
        run_id = kept.stdout.strip()
        for search in ("명언", "quotes.toscrape"):
            assert [run["run_id"] for run in json.loads(lookup("list", search).stdout)] == [run_id]
        assert json.loads(lookup("list", "없는 주제").stdout) == []
        assert lookup("run", run_id).stdout.strip() == "제목 [] False"
        assert lookup("run", "../test").returncode == 2
        assert lookup("new", "x", "file:///etc/passwd").returncode == 2
    print("ok")


if __name__ == "__main__":
    main()
