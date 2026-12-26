# Hello E-Commerce Plugin Example

A clean 30-line vertical example showing how to build a **SuperAI / MCP / DSH** compatible plugin using `sdk/python/superai_plugin_sdk.py`.

## Run Demo

```bash
python examples/hello-ecommerce-plugin/plugin.py --demo
```

## Start Local Bridge Server

```bash
python examples/hello-ecommerce-plugin/plugin.py --serve
# GET  http://127.0.0.1:8765/health
# GET  http://127.0.0.1:8765/manifest
# POST http://127.0.0.1:8765/invoke  {"action": "generate_listing", "arguments": {"product": "Studio Light"}}
# POST http://127.0.0.1:8765/mcp     {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
```
