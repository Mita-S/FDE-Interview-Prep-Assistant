"""PreToolUse hook: block Read on .env files, but allow .env.example."""
import json
import sys


def main() -> None:
    data = json.load(sys.stdin)
    file_path = data.get("tool_input", {}).get("file_path", "")

    if ".env" in file_path and ".env.example" not in file_path:
        print(f"Blocked: '{file_path}' looks like a secrets file (.env).", file=sys.stderr)
        sys.exit(2)

    sys.exit(0)


if __name__ == "__main__":
    main()
