#!/usr/bin/env python3
"""Install the reviewed reverse-api-engineer build and copy this skill to ~/.claude/skills."""

import platform
import shutil
import subprocess
import sys
from pathlib import Path

WINDOWS = platform.system() == "Windows"
SKILL = Path(__file__).resolve().parent.parent
TARGET = Path.home() / ".claude" / "skills" / "site-lookup"
VENV = Path.home() / ".local" / "share" / "site-lookup" / "venv"
PYTHON = VENV / ("Scripts/python.exe" if WINDOWS else "bin/python")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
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
        ["uv", "pip", "install", "--python", str(PYTHON), "--require-hashes",
         "--only-binary", ":all:", "-r", str(SKILL / "scripts" / "requirements.lock")],
        check=True,
    )
    if SKILL != TARGET.resolve():
        shutil.copytree(SKILL, TARGET, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    print(f"설치 완료: {TARGET}")
    if WINDOWS:
        print("주의: Windows에는 샌드박스가 없습니다. 새 조회는 승인받은 뒤 --no-sandbox를 붙여야 실행됩니다.")


if __name__ == "__main__":
    main()
