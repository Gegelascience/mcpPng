# MCP App PNG Generator

Run the MCP server that exposes a tool to generate PNGs using the existing `PngGenerator` package.

Install dependencies:

```bash
pip install -r requirements.txt
```

Run server:

with stdio
```bash
python mcp_server.py --stdio
```

with http (port 3001)
```bash
python mcp_server.py
```

