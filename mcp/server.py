"""MCP server exposing the interview prep guides in resources/ as tools.

Run it:
    fastmcp run mcp/server.py
"""
from __future__ import annotations

import sys
from pathlib import Path

# Run as a script (not `-m`), so the project root isn't on sys.path by
# default. Add it so `app.config` -- the one place RESOURCES_DIR is defined
# -- can be imported regardless of how this file is invoked.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastmcp import FastMCP  # noqa: E402
from fastmcp.exceptions import ToolError  # noqa: E402

from app.config import RESOURCES_DIR  # noqa: E402

mcp = FastMCP("interview-guides")


def _guide_names() -> list[str]:
    return sorted(path.stem for path in RESOURCES_DIR.glob("*.md"))


@mcp.tool
def list_guides() -> list[str]:
    """List the available interview guide names."""
    return _guide_names()


@mcp.tool
def get_guide(name: str) -> str:
    """Return the full markdown content of one guide, by name (no .md extension)."""
    if name not in _guide_names():
        available = ", ".join(_guide_names())
        raise ToolError(f"No guide named '{name}'. Available guides: {available}")
    return (RESOURCES_DIR / f"{name}.md").read_text(encoding="utf-8")


if __name__ == "__main__":
    mcp.run()
