"""PostToolUse hook: run ruff and mypy after Edit/Write/MultiEdit, fail loud on issues."""
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
VENV_BIN = PROJECT_ROOT / ".venv" / ("Scripts" if sys.platform == "win32" else "bin")
EXE_SUFFIX = ".exe" if sys.platform == "win32" else ""

CHECKS = [
    [str(VENV_BIN / f"ruff{EXE_SUFFIX}"), "check", "app", "tests"],
    [str(VENV_BIN / f"mypy{EXE_SUFFIX}"), "app"],
]


def main() -> None:
    failed = False
    for cmd in CHECKS:
        try:
            result = subprocess.run(cmd, cwd=PROJECT_ROOT, capture_output=True, text=True)
        except FileNotFoundError:
            failed = True
            print(f"$ {' '.join(cmd)}", file=sys.stderr)
            print(f"Not found: {cmd[0]}. Run 'pip install -r requirements.txt' into .venv first.", file=sys.stderr)
            continue
        if result.returncode != 0:
            failed = True
            print(f"$ {' '.join(cmd)}", file=sys.stderr)
            print(result.stdout, file=sys.stderr)
            print(result.stderr, file=sys.stderr)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
