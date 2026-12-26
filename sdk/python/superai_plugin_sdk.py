#!/usr/bin/env python3
"""SuperAI Open-Source Plugin SDK (Python 3.11+, Zero-Dependency, MIT).

Lightweight contract & local development scaffold for building plugins that
work seamlessly across SuperAI Desktop, MCP (Model Context Protocol), and
DSH-compatible runtimes.
"""

from __future__ import annotations

import dataclasses
import inspect
import json
import re
import time
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

OFFICIAL_CATEGORIES: Tuple[str, ...] = (
    "security-permissions",
    "plugin-marketplace",
    "tools-capabilities",
    "workflow-automation",
    "sessions-messaging",
    "memory",
    "skill-packs",
    "dev-runtime",
    "browser-web",
    "models-accounts",
    "identity-comms",
    "vision-multimodal",
    "notifications-integrations",
    "docs-rendering",
    "usage-billing",
    "entertainment",
    "voice-audio",
    "remote-mobile",
    "themes-appearance",
    "agi-architecture",
    "git-code-review",
    "ui-enhancements",
    "wsl-windows-interop",
)

ALLOWED_EXECUTION_MODES = frozenset({"cloud_mcp", "local_bridge", "hybrid", "skill_md"})
ALLOWED_COMPAT = frozenset({"superai", "mcp", "skill_md", "dsh"})
ALLOWED_LICENSES = frozenset({"MIT", "Apache-2.0", "BSD-3-Clause", "BSD-2-Clause", "ISC", "Unlicense"})

_ID_RE = re.compile(r"^superai-([0-9]{2}|[a-z][a-z0-9-]{1,30})$")
_SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_SEMVER_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z.-]+)?$")
_HTTPS_RE = re.compile(r"^https://[A-Za-z0-9.-]+(?:/[^\s]*)?$")
_GH_REPO_RE = re.compile(r"^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


@dataclass(frozen=True)
class PluginManifest:
    """Strongly typed representation of `superai-plugin.json` (Schema v2)."""

    id: str
    slug: str
    name_en: str
    name_zh: str
    version: str
    category: str
    execution_mode: str
    compat: List[str]
    license: str
    intent_tags: List[str]
    summary_en: str
    summary_zh: str
    homepage: str
    repository: str
    zero_trust_verified: bool = True

    def validate(self) -> List[str]:
        """Validate this manifest against SuperAI Plugin Manifest v2 rules."""
        errors: List[str] = []
        if not _ID_RE.match(self.id):
            errors.append(f"invalid id: {self.id!r}")
        if not _SLUG_RE.match(self.slug) or not (2 <= len(self.slug) <= 64):
            errors.append(f"invalid slug: {self.slug!r}")
        if not _SEMVER_RE.match(self.version):
            errors.append(f"invalid semver version: {self.version!r}")
        if self.category not in OFFICIAL_CATEGORIES:
            errors.append(f"category must be one of the 23 official categories (got {self.category!r})")
        if self.execution_mode not in ALLOWED_EXECUTION_MODES:
            errors.append(f"invalid execution_mode: {self.execution_mode!r}")
        if "superai" not in self.compat or any(c not in ALLOWED_COMPAT for c in self.compat):
            errors.append(f"compat must include 'superai' and only valid protocols: {self.compat!r}")
        if self.license not in ALLOWED_LICENSES:
            errors.append(f"license must be strictly permissive: {self.license!r}")
        if not (2 <= len(self.intent_tags) <= 15):
            errors.append("intent_tags must contain 2..15 items")
        if not _HTTPS_RE.match(self.homepage):
            errors.append(f"homepage must be a valid https:// URL: {self.homepage!r}")
        if not _GH_REPO_RE.match(self.repository):
            errors.append(f"repository must be a valid https://github.com/<owner>/<repo> URL: {self.repository!r}")
        return errors

    def to_dict(self) -> Dict[str, Any]:
        return dataclasses.asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    @classmethod
    def from_file(cls, path: Path | str) -> "PluginManifest":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(**data)


@dataclass
class ToolSpec:
    """Registered tool handler metadata."""

    name: str
    description: str
    handler: Callable[..., Any]
    input_schema: Dict[str, Any] = field(default_factory=dict)


class SuperAIPlugin:
    """Zero-dependency plugin host implementing SuperAI / MCP / DSH contracts."""

    def __init__(self, manifest: PluginManifest) -> None:
        errors = manifest.validate()
        if errors:
            raise ValueError(f"Invalid PluginManifest: {'; '.join(errors)}")
        self.manifest = manifest
        self._tools: Dict[str, ToolSpec] = {}
        self._started_at = time.time()

    def tool(
        self,
        name: str,
        *,
        description: str = "",
        input_schema: Optional[Dict[str, Any]] = None,
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator to register an executable tool action."""
        clean_name = name.strip()
        if not re.match(r"^[a-z][a-z0-9_-]{1,63}$", clean_name):
            raise ValueError(f"Invalid tool name {name!r}; use lowercase letters, digits, _ or -.")

        def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
            schema = input_schema or self._infer_input_schema(fn)
            self._tools[clean_name] = ToolSpec(
                name=clean_name,
                description=description or (inspect.getdoc(fn) or "").splitlines()[0] if inspect.getdoc(fn) else description,
                handler=fn,
                input_schema=schema,
            )
            return fn

        return decorator

    @staticmethod
    def _infer_input_schema(fn: Callable[..., Any]) -> Dict[str, Any]:
        sig = inspect.signature(fn)
        props: Dict[str, Any] = {}
        required: List[str] = []
        for param_name, param in sig.parameters.items():
            props[param_name] = {"type": "string"}
            if param.default is inspect.Parameter.empty:
                required.append(param_name)
        return {"type": "object", "properties": props, "required": required}

    def list_tools(self) -> List[Dict[str, Any]]:
        """Return MCP-compatible tool descriptors."""
        return [
            {
                "name": spec.name,
                "description": spec.description,
                "inputSchema": spec.input_schema,
            }
            for spec in self._tools.values()
        ]

    def health(self) -> Dict[str, Any]:
        """Standard SuperAI readiness and metadata probe."""
        return {
            "ok": True,
            "protocol": "superai-plugin-v2",
            "id": self.manifest.id,
            "slug": self.manifest.slug,
            "version": self.manifest.version,
            "category": self.manifest.category,
            "compat": list(self.manifest.compat),
            "tools": sorted(self._tools.keys()),
            "uptime_sec": round(max(0.0, time.time() - self._started_at), 3),
        }

    def invoke(self, action: str, arguments: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute a registered tool action and return a normalized envelope."""
        spec = self._tools.get(action)
        if spec is None:
            return {
                "ok": False,
                "slug": self.manifest.slug,
                "action": action,
                "error": {"code": "UNKNOWN_ACTION", "message": f"Tool {action!r} is not registered."},
            }
        kwargs = dict(arguments or {})
        try:
            result = spec.handler(**kwargs)
            return {
                "ok": True,
                "slug": self.manifest.slug,
                "action": action,
                "result": result,
            }
        except TypeError as exc:
            return {
                "ok": False,
                "slug": self.manifest.slug,
                "action": action,
                "error": {"code": "INVALID_ARGUMENTS", "message": str(exc)},
            }
        except Exception as exc:
            return {
                "ok": False,
                "slug": self.manifest.slug,
                "action": action,
                "error": {"code": "EXECUTION_ERROR", "message": str(exc)},
            }

    def handle_mcp_request(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Minimal JSON-RPC 2.0 handler for MCP (`tools/list`, `tools/call`, `ping`)."""
        req_id = payload.get("id")
        method = payload.get("method", "")
        params = payload.get("params") or {}

        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": self.health()}
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": self.list_tools()}}
        if method == "tools/call":
            tool_name = str(params.get("name") or "")
            tool_args = params.get("arguments") or {}
            outcome = self.invoke(tool_name, tool_args)
            if not outcome["ok"]:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32000, "message": outcome["error"]["message"]},
                }
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(outcome["result"], ensure_ascii=False)}],
                    "structuredContent": outcome["result"],
                },
            }
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}

    def serve_local(self, host: str = "127.0.0.1", port: int = 8765) -> None:
        """Start a lightweight local HTTP bridge (`GET /health`, `GET /manifest`, `POST /invoke`, `POST /mcp`)."""
        plugin_ref = self

        class _Handler(BaseHTTPRequestHandler):
            def _send(self, code: int, obj: Dict[str, Any]) -> None:
                raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def do_GET(self) -> None:  # noqa: N802
                if self.path == "/health":
                    self._send(200, plugin_ref.health())
                elif self.path == "/manifest":
                    self._send(200, plugin_ref.manifest.to_dict())
                elif self.path == "/tools":
                    self._send(200, {"tools": plugin_ref.list_tools()})
                else:
                    self._send(404, {"ok": False, "error": "Not found"})

            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
                if self.path == "/invoke":
                    res = plugin_ref.invoke(str(body.get("action") or ""), body.get("arguments") or {})
                    self._send(200 if res["ok"] else 400, res)
                elif self.path == "/mcp":
                    self._send(200, plugin_ref.handle_mcp_request(body))
                else:
                    self._send(404, {"ok": False, "error": "Not found"})

            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
                return

        server = ThreadingHTTPServer((host, port), _Handler)
        try:
            server.serve_forever()
        finally:
            server.server_close()
