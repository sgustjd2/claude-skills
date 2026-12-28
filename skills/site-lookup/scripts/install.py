#!/usr/bin/env python3
"""Install the reviewed reverse-api-engineer build and copy this skill to ~/.claude/skills."""

import platform
import shutil
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TARGET = Path.home() / ".claude" / "skills" / "site-lookup"
VENV = Path.home() / ".local" / "share" / "site-lookup" / "venv"


def main():
    if platform.system() == "Windows":
        sys.exit("Windows에서는 안전 격리(sandbox)가 동작하지 않습니다. WSL 안에서 다시 실행하세요.")
    needed = ["uv", "node", "npx"]
    if platform.system() == "Linux":
        needed += ["bwrap", "socat"]
    missing = [name for name in needed if shutil.which(name) is None]
    if missing:
        sys.exit(f"먼저 설치가 필요합니다: {', '.join(missing)}")
    if TARGET.is_symlink():
        sys.exit(f"{TARGET} 가 링크입니다. 확인 후 직접 지우고 다시 실행하세요.")

    subprocess.run(["uv", "venv", "--clear", "--python", "3.12", str(VENV)], check=True)
    subprocess.run(
        ["uv", "pip", "install", "--python", str(VENV / "bin" / "python"), "--require-hashes",
         "--only-binary", ":all:", "-r", str(SKILL / "scripts" / "requirements.lock")],
        check=True,
    )
    if SKILL != TARGET.resolve():
        shutil.copytree(SKILL, TARGET, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    print(f"설치 완료: {TARGET}")


if __name__ == "__main__":
    main()
