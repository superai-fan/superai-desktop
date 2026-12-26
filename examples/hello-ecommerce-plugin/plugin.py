#!/usr/bin/env python3
"""Minimal 30-line SuperAI vertical plugin example (E-Commerce Copy Helper)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

SDK_DIR = Path(__file__).resolve().parents[2] / "sdk" / "python"
if str(SDK_DIR) not in sys.path:
    sys.path.insert(0, str(SDK_DIR))

from superai_plugin_sdk import PluginManifest, SuperAIPlugin  # noqa: E402

manifest = PluginManifest.from_file(Path(__file__).with_name("superai-plugin.json"))
plugin = SuperAIPlugin(manifest)


@plugin.tool("generate_listing", description="Generate bilingual e-commerce title, 3 USPs, and SEO tags")
def generate_listing(product: str, audience: str = "everyday creators", tone: str = "clean") -> dict:
    clean_prod = product.strip() or "Smart Desk Lamp"
    return {
        "title_en": f"{clean_prod} — Minimalist Pro Edition for {audience.title()}",
        "title_zh": f"{clean_prod}｜专为{audience}打造的极简高质感旗舰款",
        "selling_points": [
            f"Ready out of the box with zero friction ({tone} style)",
            f"Engineered for {audience} seeking reliable daily performance",
            "Clean materials, compact footprint, and clear value proposition",
        ],
        "seo_tags": [clean_prod.lower().replace(" ", "-"), "minimalist", "ecommerce", "superai-plugin"],
    }


if __name__ == "__main__":
    if "--serve" in sys.argv:
        plugin.serve_local()
    else:
        print(json.dumps(plugin.health(), ensure_ascii=False, indent=2))
        print(json.dumps(plugin.invoke("generate_listing", {"product": "Magnetic Wireless Mic"}), ensure_ascii=False, indent=2))
