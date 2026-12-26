"""Automated test suite for SuperAI Plugin SDK (Python & TypeScript contracts) and example plugin."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SDK_PY_DIR = REPO_ROOT / "sdk" / "python"
SDK_TS_PATH = REPO_ROOT / "sdk" / "typescript" / "superai-plugin-sdk.ts"
EXAMPLE_DIR = REPO_ROOT / "examples" / "hello-ecommerce-plugin"

if str(SDK_PY_DIR) not in sys.path:
    sys.path.insert(0, str(SDK_PY_DIR))

import superai_plugin_sdk as sdk  # noqa: E402


def _load_example_module():
    spec = importlib.util.spec_from_file_location("hello_ecommerce_plugin", EXAMPLE_DIR / "plugin.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_official_23_categories_match_between_python_and_typescript() -> None:
    assert len(sdk.OFFICIAL_CATEGORIES) == 23
    ts_text = SDK_TS_PATH.read_text(encoding="utf-8")
    for cat in sdk.OFFICIAL_CATEGORIES:
        assert f'"{cat}"' in ts_text, f"Category {cat!r} missing from TypeScript SDK"


def test_example_plugin_manifest_health_and_invoke() -> None:
    mod = _load_example_module()
    plugin = mod.plugin

    assert plugin.manifest.validate() == []
    health = plugin.health()
    assert health["ok"] is True
    assert health["protocol"] == "superai-plugin-v2"
    assert health["slug"] == "hello-ecommerce-plugin"
    assert "generate_listing" in health["tools"]

    res = plugin.invoke("generate_listing", {"product": "Titanium Travel Mug", "audience": "remote workers"})
    assert res["ok"] is True
    assert "Titanium Travel Mug" in res["result"]["title_en"]
    assert "Titanium Travel Mug" in res["result"]["title_zh"]
    assert len(res["result"]["selling_points"]) == 3


def test_mcp_jsonrpc_compatibility() -> None:
    mod = _load_example_module()
    plugin = mod.plugin

    ping_resp = plugin.handle_mcp_request({"jsonrpc": "2.0", "id": 1, "method": "ping"})
    assert ping_resp["result"]["ok"] is True

    list_resp = plugin.handle_mcp_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    tools = list_resp["result"]["tools"]
    assert len(tools) == 1
    assert tools[0]["name"] == "generate_listing"

    call_resp = plugin.handle_mcp_request({
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {"name": "generate_listing", "arguments": {"product": "USB-C Dock"}},
    })
    structured = call_resp["result"]["structuredContent"]
    assert "USB-C Dock" in structured["title_en"]
    assert json.loads(call_resp["result"]["content"][0]["text"]) == structured


def test_invoke_error_handling_and_manifest_rejection() -> None:
    mod = _load_example_module()
    plugin = mod.plugin

    missing = plugin.invoke("nonexistent_tool", {})
    assert missing["ok"] is False
    assert missing["error"]["code"] == "UNKNOWN_ACTION"

    bad_manifest = sdk.PluginManifest(
        id="invalid-id",
        slug="Bad_Slug",
        name_en="Bad",
        name_zh="错误",
        version="not-semver",
        category="unknown-category",
        execution_mode="local_bridge",
        compat=["mcp"],
        license="GPL-3.0",
        intent_tags=["only-one"],
        summary_en="Invalid test manifest.",
        summary_zh="非法清单测试。",
        homepage="http://insecure.example",
        repository="https://example.com/not-github",
    )
    errs = bad_manifest.validate()
    assert len(errs) >= 7
    with pytest.raises(ValueError):
        sdk.SuperAIPlugin(bad_manifest)
