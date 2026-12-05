"""MCP server exposing the interview prep guides in resources/ as tools.

Run it:
    fastmcp run mcp/server.py
"""
from __future__ import annotations

from pathlib import Path

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

RESOURCES_DIR = Path(__file__).resolve().parent.parent / "resources"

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
    path = RESOURCES_DIR / f"{name}.md"
    if not path.is_file():
        available = ", ".join(_guide_names())
        raise ToolError(f"No guide named '{name}'. Available guides: {available}")
    return path.read_text(encoding="utf-8")


if __name__ == "__main__":
    mcp.run()
