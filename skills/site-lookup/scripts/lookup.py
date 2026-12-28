#!/usr/bin/env python3
"""Run reverse-api-engineer with the safety options this skill promises, whatever the caller passes."""

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path
from urllib.parse import urlsplit

BASE = Path.home() / ".local" / "share" / "site-lookup"
WINDOWS = platform.system() == "Windows"
BIN = BASE / "venv" / ("Scripts" if WINDOWS else "bin")
CLIENTS = BASE / "home" / "runs" / "scripts"
SUFFIX = ".exe" if WINDOWS else ""
RAE = BIN / f"reverse-api-engineer{SUFFIX}"
PYTHON = BIN / f"python{SUFFIX}"
DEFAULT_MAX_COST = 0.50
CREDENTIAL = re.compile(r"TOKEN|SECRET|PASSW|CREDENTIAL|AUTH|PRIVATE|(^|_)(PAT|KEY|APIKEY)(_|$)|^(AWS|AZURE|GOOGLE)_", re.IGNORECASE)
CLIENT_ENV = ("PATH", "HOME", "LANG", "TMPDIR", "SYSTEMROOT", "USERPROFILE", "TEMP", "TMP")


def safe_env():
    # A home of its own keeps rae on its defaults: Claude login, and with --headless a separate Chrome.
    # API keys and cloud switches are dropped so a run can only use the Claude Code login.
    blocked = ("RAE_", "ANTHROPIC_", "CLAUDE_CODE_USE_")
    env = {k: v for k, v in os.environ.items() if not k.startswith(blocked)}
    if WINDOWS:
        # Elsewhere the sandbox keeps these from the agent's commands.
        env = {k: v for k, v in env.items() if k == "CLAUDE_CODE_OAUTH_TOKEN" or not CREDENTIAL.search(k)}
    env["RAE_HOME"] = str(BASE / "home")
    return env


def unreviewed_packages(requirements):
    """Lines of a client's requirements.txt that are not an exact pin from requirements.lock."""
    if not requirements.is_file():
        return []
    lock = Path(__file__).resolve().with_name("requirements.lock").read_text(encoding="utf-8")
    reviewed = {line.split()[0] for line in lock.splitlines() if re.match(r"[a-z0-9]", line)}
    wanted = (line.split("#")[0].strip() for line in requirements.read_text(encoding="utf-8").splitlines())
    return [line for line in wanted if line and line not in reviewed]


def save(goal, url, source):
    """Keep a client written from an ego lite session next to rae's, so list and run find it."""
    run_id = f"ego-{uuid.uuid4().hex[:8]}"
    folder = CLIENTS / run_id
    folder.mkdir(parents=True)
    shutil.copyfile(source, folder / "api_client.py")
    (folder / "lookup.json").write_text(json.dumps({"run_id": run_id, "prompt": goal, "url": url}, ensure_ascii=False), encoding="utf-8")
    print(run_id)


def saved(search):
    found = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(CLIENTS.glob("ego-*/lookup.json"))]
    return [run for run in found if search.casefold() in f"{run['prompt']} {run['url']}".casefold()]


def launch(command, env, cwd=None):
    """Replace this process, so stopping it stops the run. Windows has no real exec: wait for the child there."""
    if WINDOWS:
        sys.exit(subprocess.run(command, env=env, cwd=cwd).returncode)
    if cwd:
        os.chdir(cwd)
    os.execve(command[0], command, env)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new", help="사이트를 새로 조회해 클라이언트를 만든다")
    new.add_argument("goal")
    new.add_argument("url")
    new.add_argument("--max-cost", type=float, default=DEFAULT_MAX_COST)
    new.add_argument("--dry-run", action="store_true")
    new.add_argument("--no-sandbox", action="store_true", help="Windows 전용. 사용자가 이번 조회의 위험을 승인했을 때만 쓴다")
    find = commands.add_parser("list", help="예전 조회를 찾는다")
    find.add_argument("search")
    keep = commands.add_parser("save", help="ego lite로 만든 클라이언트를 보관한다")
    keep.add_argument("goal")
    keep.add_argument("url")
    keep.add_argument("file", type=Path)
    again = commands.add_parser("run", help="만들어 둔 클라이언트를 다시 실행한다")
    again.add_argument("--allow-install", action="store_true", help="requirements.txt의 패키지 설치를 허용한다")
    again.add_argument("run_id")
    again.add_argument("args", nargs=argparse.REMAINDER)
    given = parser.parse_args()

    if not RAE.is_file():
        sys.exit("도구가 없습니다. scripts/install.py를 먼저 실행하세요.")

    if given.command in ("new", "save") and not given.url.startswith(("https://", "http://")):
        parser.error("url은 http:// 또는 https://로 시작해야 합니다")
    if given.command == "save":
        if not given.file.is_file():
            parser.error(f"파일이 없습니다: {given.file}")
        return save(given.goal, given.url, given.file)
    if given.command == "new":
        if not 0 < given.max_cost < float("inf"):
            parser.error("--max-cost는 0보다 커야 합니다")
        if given.no_sandbox and not WINDOWS:
            parser.error("--no-sandbox는 Windows에서만 쓸 수 있습니다")
        if WINDOWS and not given.no_sandbox and not given.dry_run:
            sys.exit("Windows에는 샌드박스가 없어 AI가 내 계정 권한으로 명령을 실행합니다.\n"
                     "사용자에게 위험을 알리고 승인받은 뒤 --no-sandbox를 붙이세요.")
        # list searches the goal only, so the goal carries the site name.
        goal = f"{given.goal} ({urlsplit(given.url).hostname})"
        command = ["agent", "-p", goal, "-u", given.url, "--headless", "--max-cost", str(given.max_cost)]
        if not WINDOWS:
            command.append("--sandbox")
        command.append("--dry-run" if given.dry_run else "--json")
    elif given.command == "list":
        listed = subprocess.run([str(RAE), "list", "--search", given.search, "--json"], env=safe_env(), stdout=subprocess.PIPE, check=True)
        print(json.dumps(saved(given.search) + json.loads(listed.stdout), ensure_ascii=False, indent=2))
        return None
    else:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", given.run_id):
            parser.error("run_id가 올바르지 않습니다")
        folder = CLIENTS / given.run_id
        extra = unreviewed_packages(folder / "requirements.txt")
        if not extra:
            # The reviewed environment already has everything, so nothing is installed. No tokens are passed on.
            script = folder / "api_client.py"
            if not script.is_file():
                sys.exit(f"만들어 둔 코드가 없습니다: {script}")
            env = {k: os.environ[k] for k in CLIENT_ENV if k in os.environ}
            env["PYTHONIOENCODING"] = "utf-8"
            launch([str(PYTHON), "-B", str(script), *given.args], env, folder)
        # rae installs a client's requirements.txt without asking, and a model wrote that file.
        if not given.allow_install:
            sys.exit(f"검토하지 않은 패키지가 필요합니다: {', '.join(extra)}\n승인받은 뒤 --allow-install을 붙이세요.")
        command = ["run", given.run_id, "--json", *given.args]
    launch([str(RAE), *command], safe_env())


if __name__ == "__main__":
    main()
