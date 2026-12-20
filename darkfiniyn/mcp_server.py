"""MCP server exposing darkfiniyn detection and gate reading.

Start with `darkfiniyn mcp`.

API compatibility: mcp 2.x renamed ``FastMCP`` to ``MCPServer``. This module
tries the 2.x name first and falls back to the 1.x name, so it runs against
either major version. If neither is importable it reports that instead of
raising an opaque error.
"""


def _server_class():
    """Return the server class for whichever mcp major version is installed."""
    try:
        from mcp.server.mcpserver import MCPServer  # mcp 2.x

        return MCPServer
    except Exception:
        pass
    try:
        from mcp.server.fastmcp import FastMCP  # mcp 1.x

        return FastMCP
    except Exception as exc:
        raise RuntimeError(
            "the `mcp` package is required for `darkfiniyn mcp` "
            "(pip install 'mcp>=1.0'). Neither MCPServer (2.x) nor FastMCP "
            f"(1.x) could be imported: {exc}"
        )


def build():
    """Construct the MCP server."""
    ServerClass = _server_class()

    from .detect import detect
    from .gate import accounting, load_gate
    from . import jacobian_bridge

    mcp = ServerClass("darkfiniyn")

    @mcp.tool()
    def darkfiniyn_detect(path: str) -> dict:
        """Detect the Darkfini-math class of a repository."""
        return detect(path)

    @mcp.tool()
    def darkfiniyn_gate(repo: str, claim: str = "") -> dict:
        """Read gate rows, or a single claim, from a repository."""
        gate = load_gate(repo)
        if gate.get("ok") is False:
            return gate
        rows = gate.get("rows") or {}
        if claim:
            return rows.get(claim, {"reason": "missing", "claim": claim})
        return accounting(gate)

    @mcp.tool()
    def darkfiniyn_jacobian_status() -> dict:
        """Report whether the vendored Jacobian is importable."""
        return jacobian_bridge.status()

    return mcp


def run() -> int:
    import sys

    try:
        mcp = build()
    except RuntimeError as exc:
        print(f"darkfiniyn mcp: {exc}", file=sys.stderr)
        return 1
    mcp.run()
    return 0
