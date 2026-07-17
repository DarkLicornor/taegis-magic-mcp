"""Taegis MCP Server — exposes Secureworks Taegis XDR operations as MCP tools.

Authentication
--------------
Set the following environment variables before starting opencode:

    TAEGIS_CLIENT_ID=<your-oauth-client-id>
    TAEGIS_CLIENT_SECRET=<your-oauth-client-secret>
    TAEGIS_ENVIRONMENT=<region>   # e.g. charlie, delta, us1, us2, eu

The server maps TAEGIS_CLIENT_ID/SECRET to the CLIENT_ID/CLIENT_SECRET names
the underlying taegis-sdk-python reads from the environment.  TAEGIS_ENVIRONMENT
is passed as --region to every CLI call and can be overridden per tool call.

Alternatively, authenticate interactively once with:

    taegis auth login

and the cached token (~/.taegis_sdk_python/config) will be reused.
"""

from __future__ import annotations

import json
import os
import subprocess
from typing import Optional

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("taegis")

_FALLBACK_REGION = "charlie"


def _default_region() -> str:
    """Return the region from TAEGIS_ENVIRONMENT or the fallback."""
    return os.environ.get("TAEGIS_ENVIRONMENT", _FALLBACK_REGION)


def _build_env() -> dict[str, str]:
    """Return an env dict suitable for a taegis CLI subprocess.

    Maps TAEGIS_CLIENT_ID / TAEGIS_CLIENT_SECRET to the CLIENT_ID / CLIENT_SECRET
    names that taegis-sdk-python reads, without overwriting values the caller
    has already set under those names.
    """
    env = os.environ.copy()
    if "TAEGIS_CLIENT_ID" in env and "CLIENT_ID" not in env:
        env["CLIENT_ID"] = env["TAEGIS_CLIENT_ID"]
    if "TAEGIS_CLIENT_SECRET" in env and "CLIENT_SECRET" not in env:
        env["CLIENT_SECRET"] = env["TAEGIS_CLIENT_SECRET"]
    return env


def _run(args: list[str]) -> str:
    """Execute ``taegis <args>`` and return the raw JSON output string.

    Raises RuntimeError on non-zero exit, including the CLI's error payload.
    """
    proc = subprocess.run(
        ["taegis", *args],
        capture_output=True,
        text=True,
        env=_build_env(),
    )
    stdout = proc.stdout.strip()
    if proc.returncode != 0:
        detail = stdout or proc.stderr.strip() or "(no output)"
        raise RuntimeError(
            f"`taegis {' '.join(args)}` exited {proc.returncode}: {detail}"
        )
    return stdout


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------


@mcp.tool()
def search_alerts(
    query: str,
    region: Optional[str] = None,
    limit: int = 100,
) -> str:
    """Search Taegis alerts using OCSF query syntax.

    Args:
        query: OCSF query string, e.g. ``"FROM alert EARLIEST=-1d WHERE severity='High'"``
        region: Taegis environment/region (charlie, delta, us1, us2, eu …).
                Defaults to the TAEGIS_ENVIRONMENT env var, then "charlie".
        limit: Maximum number of results to return (default 100, max 10 000).

    Returns:
        JSON array of alert objects.
    """
    return _run(
        [
            "alerts",
            "search",
            "--cell",
            query,
            "--region",
            region or _default_region(),
            "--limit",
            str(limit),
        ]
    )


@mcp.tool()
def search_events(
    query: str,
    region: Optional[str] = None,
    limit: int = 100,
) -> str:
    """Search Taegis security events.

    Args:
        query: Event query string.
        region: Taegis environment/region. Defaults to TAEGIS_ENVIRONMENT or "charlie".
        limit: Maximum number of results (default 100).

    Returns:
        JSON array of event objects.
    """
    return _run(
        [
            "events",
            "search",
            "--cell",
            query,
            "--region",
            region or _default_region(),
            "--limit",
            str(limit),
        ]
    )


@mcp.tool()
def search_investigations(
    region: Optional[str] = None,
    limit: int = 25,
) -> str:
    """List and search open security investigations in Taegis.

    Args:
        region: Taegis environment/region. Defaults to TAEGIS_ENVIRONMENT or "charlie".
        limit: Maximum number of investigations to return (default 25).

    Returns:
        JSON array of investigation objects.
    """
    return _run(
        [
            "investigations",
            "search",
            "--region",
            region or _default_region(),
            "--limit",
            str(limit),
        ]
    )


@mcp.tool()
def list_tenants() -> str:
    """List all Taegis tenants visible to the authenticated user.

    Returns:
        JSON array of tenant objects.
    """
    return _run(["tenants", "search"])


@mcp.tool()
def search_threat_intel(
    query: str,
    region: Optional[str] = None,
) -> str:
    """Search Taegis threat intelligence (IOCs, hashes, IPs, domains …).

    Args:
        query: Search query — indicator value or free-text search.
        region: Taegis environment/region. Defaults to TAEGIS_ENVIRONMENT or "charlie".

    Returns:
        JSON array of threat intelligence objects.
    """
    return _run(
        [
            "threat",
            "intel",
            "search",
            "--cell",
            query,
            "--region",
            region or _default_region(),
        ]
    )


@mcp.tool()
def run_taegis_command(args: str) -> str:
    """Run an arbitrary taegis CLI command and return JSON output.

    Use this as an escape hatch for commands not yet wrapped as dedicated tools
    (e.g. ``"rules search --region charlie"``).

    Args:
        args: Space-separated CLI arguments after the ``taegis`` binary,
              e.g. ``"audits search --region charlie --limit 10"``.

    Returns:
        Raw JSON output from the taegis CLI.
    """
    return _run(args.split())


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
