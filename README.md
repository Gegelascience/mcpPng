# MCP App PNG Generator

Run the MCP server that exposes a tool to generate PNGs and showing preview

![example of rendering on VS code Copilot Chat.](/assets/example_rendering.png)


## Installation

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

