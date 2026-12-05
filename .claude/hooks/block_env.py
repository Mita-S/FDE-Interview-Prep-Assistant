"""PreToolUse hook: block reading .env files (via Read or Bash), but allow .env.example."""
import json
import re
import sys


def _is_env_file(path: str) -> bool:
    """True for a path whose filename is `.env` or `.env.<anything>` except `.env.example`."""
    name = path.replace("\\", "/").rsplit("/", 1)[-1]
    if name == ".env.example":
        return False
    return name == ".env" or name.startswith(".env.")


def main() -> None:
    data = json.load(sys.stdin)
    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {})

    if tool_name == "Bash":
        command = tool_input.get("command", "")
        hit = next((tok for tok in re.split(r"[\s|;&><]+", command) if _is_env_file(tok)), None)
    else:
        file_path = tool_input.get("file_path", "")
        hit = file_path if _is_env_file(file_path) else None

    if hit:
        print(f"Blocked: '{hit}' looks like a secrets file (.env).", file=sys.stderr)
        sys.exit(2)

    sys.exit(0)


if __name__ == "__main__":
    main()
