# Changelog

All notable releases of the **SuperAI Desktop Portal & Open-Source Plugin SDK** are documented here.

## [1.0.0] - 2026-12-26

### Added
- Official bilingual download portal for the six SuperAI Desktop workstations (**HARNESS / CODE / LOCAL / DOCS / AGENT / STUDIO**) linking [https://superai.fan/#clients](https://superai.fan/#clients).
- Zero-dependency MIT **Python Plugin SDK** (`sdk/python/superai_plugin_sdk.py`) with `PluginManifest` v2 validation (23 official categories), `health()`, `invoke()`, local HTTP bridge, and MCP JSON-RPC 2.0 adapter.
- Zero-dependency MIT **TypeScript Plugin SDK** (`sdk/typescript/superai-plugin-sdk.ts`) with full strict types across all 23 official plugin categories.
- Minimal 30-line vertical example plugin (`examples/hello-ecommerce-plugin/`) with `superai-plugin.json` manifest and runnable demo.
- Automated `pytest` suite (`tests/test_sdk.py`), GitHub Actions CI (`.github/workflows/ci.yml`), and structured Bug/Feature Issue templates.
