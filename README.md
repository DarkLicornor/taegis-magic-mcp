# taegis-magic-mcp

An [MCP](https://modelcontextprotocol.io/) server that wraps [taegis-magic](https://github.com/secureworks/taegis-magic) to expose Secureworks Taegis XDR operations as MCP tools — alerts, investigations, threat detection queries, and more.

## Requirements

- Python ≥ 3.11
- [uv](https://docs.astral.sh/uv/)
- `taegis-magic` installed and on `PATH` (or available via `uv`)

## Authentication

Set the following environment variables before starting your MCP client:

```bash
export TAEGIS_CLIENT_ID=<your-oauth-client-id>
export TAEGIS_CLIENT_SECRET=<your-oauth-client-secret>
export TAEGIS_ENVIRONMENT=<region>   # e.g. charlie, delta, us1, us2, eu
```

Alternatively, authenticate interactively once with:

```bash
taegis auth login
```

The cached token (`~/.taegis_sdk_python/config`) will be reused automatically.

## Usage

### With opencode

Add to your `opencode.jsonc`:

```jsonc
"taegis": {
  "type": "local",
  "command": ["uv", "run", "--project", "/path/to/taegis-magic-mcp", "taegis-mcp"],
  "environment": {
    "TAEGIS_CLIENT_ID": "${TAEGIS_CLIENT_ID}",
    "TAEGIS_CLIENT_SECRET": "${TAEGIS_CLIENT_SECRET}",
    "TAEGIS_ENVIRONMENT": "${TAEGIS_ENVIRONMENT}"
  },
  "enabled": false
}
```

### Standalone

```bash
uv run taegis-mcp
```

## Development

```bash
uv sync
uv run taegis-mcp
```

## License

MIT
