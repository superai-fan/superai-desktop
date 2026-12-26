<div align="center">

# SuperAI Desktop

**Official Download Portal & Open-Source Plugin SDK for the SuperAI Desktop Suite**

**SuperAI 桌面工作站官方下载门户 · 开放式插件开发套件（SuperAI / MCP / DSH 统一协议）**

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg?style=flat-square)](./LICENSE)
[![CI: SDK & Examples](https://img.shields.io/badge/CI-Automated%20Tests-111111.svg?style=flat-square)](./.github/workflows/ci.yml)
[![Plugin Registry](https://img.shields.io/badge/Plugins-55%2B%20Verified%20%7C%2023%20Categories-222222.svg?style=flat-square)](https://github.com/superai-fan/superai-plugin-registry)
[![Download](https://img.shields.io/badge/Download-superai.fan%2F%23clients-000000.svg?style=flat-square)](https://superai.fan/#clients)

<br/>

**[Download Official Desktop Clients / 官方高速下载](https://superai.fan/#clients)** · **[Official Plugin Registry / 23 大分类插件市场](https://github.com/superai-fan/superai-plugin-registry)** · **[Write a Plugin in 5 Min / 5 分钟开发插件](#5-minute-plugin-quickstart--5-分钟编写你的第一个插件)** · **[Changelog](./CHANGELOG.md)**

</div>

---

## Official Desktop Clients / 六大官方桌面工作站矩阵

> **Official High-Speed Downloads (Windows / macOS / Linux)** -> **[https://superai.fan/#clients](https://superai.fan/#clients)**

| Client / 客户端 | Positioning / 定位 | Core Capabilities / 核心能力 | Best For / 适用场景 | Official Download / 官方下载 |
| :--- | :--- | :--- | :--- | :--- |
| **SuperAI HARNESS** | Multi-Agent Orchestration Hub<br/>多智能体编排中枢 | Dynamic 2-step plugin routing, sandboxed tool execution, workflow scheduling & audit trails | Power users, teams & automated multi-tool pipelines | [Download](https://superai.fan/#clients) |
| **SuperAI CODE** | Local-First AI Coding Workstation<br/>本地优先 AI 编程工作站 | Repository-scale code intelligence, Git review workflows, terminal sandboxing & MCP dev tools | Software engineers, indie hackers & DevOps | [Download](https://superai.fan/#clients) |
| **SuperAI LOCAL** | Privacy-First Offline AI Hub<br/>隐私优先离线本地端 | Local model runtimes, offline RAG memory, local audio/image bridges with zero cloud dependency | Privacy-sensitive workflows & air-gapped setups | [Download](https://superai.fan/#clients) |
| **SuperAI DOCS** | Knowledge & Document Studio<br/>知识库与长文档工坊 | Academic PDF translation, slide synthesis, mind maps, clause diffing & structured knowledge bases | Researchers, writers, legal & office teams | [Download](https://superai.fan/#clients) |
| **SuperAI AGENT** | Autonomous Personal Assistant<br/>个人自主效率代理 | Cross-app GUI/workflow assistance, daily briefings, spaced memory & notification integrations | Daily productivity & personal knowledge workflows | [Download](https://superai.fan/#clients) |
| **SuperAI STUDIO** | Multimodal Creative Workstation<br/>多模态音视频创意工坊 | Conversational video editing, TTS dubbing, storyboards, 3D previews & creator matrix publishing | Video creators, e-commerce sellers & media studios | [Download](https://superai.fan/#clients) |

---

## Open Architecture / 开放插件架构全景

SuperAI separates **dynamic tool discovery** from **sandboxed execution** across **23 official plugin categories**—keeping agent prompts ultra-lean while supporting `SuperAI`, `MCP`, `SKILL.md`, and `DSH` ecosystems through one unified contract:

```mermaid
flowchart LR
    U["User Intent<br/>自然语言任务意图"] --> R1

    subgraph R1["Step 1 & 2: Two-Step Dynamic Cloud Plugin Routing<br/>两步式动态云端插件路由"]
        direction TB
        M["1. search_superai_tools(scene)<br/>Match Top-K across 23 Official Categories"] --> I["2. invoke_superai_tool(slug, action, args)<br/>Dispatch Strictly Matched Tool"]
    end

    subgraph S1["Local Isolated Sandbox<br/>本地隔离沙盒执行层"]
        direction TB
        H["health() Readiness Probe"] --> E["invoke(action, arguments)<br/>Zero-Trust Policy & Least-Privilege Runtime"]
    end

    subgraph P1["23 Official Categories Plugin Marketplace<br/>superai-fan/superai-plugin-registry"]
        direction TB
        C1["55+ Zero-Trust Verified Open Plugins"]
        C2["Compatible: SuperAI · MCP · SKILL.md · DSH"]
    end

    R1 --> S1
    P1 -.-> R1
```

Browse all **55+ verified open-source plugins across 23 official categories** in [`superai-fan/superai-plugin-registry`](https://github.com/superai-fan/superai-plugin-registry).

---

## What Is In This Repository / 本仓库内容

This repository is the **public download portal and MIT-licensed Plugin SDK** for third-party developers building extensions for the SuperAI Desktop ecosystem:

- `sdk/python/superai_plugin_sdk.py` — Zero-dependency Python 3.11+ Plugin SDK (`health`, `invoke`, manifest validation, MCP/DSH JSON-RPC adapter).
- `sdk/typescript/superai-plugin-sdk.ts` — Zero-dependency TypeScript Plugin SDK with full type definitions for all 23 official categories.
- `examples/hello-ecommerce-plugin/` — Complete 30-line vertical scene plugin example ready to copy and customize.
- `tests/test_sdk.py` — Automated pytest suite verifying manifest contracts, tool dispatch, health probes, and MCP compatibility.

---

## 5-Minute Plugin Quickstart / 5 分钟编写你的第一个插件

### 1. Define Your Plugin & Tools (Python)

```python
from superai_plugin_sdk import PluginManifest, SuperAIPlugin

manifest = PluginManifest(
    id="superai-demo-ecom",
    slug="hello-ecommerce-plugin",
    name_en="Hello E-Commerce Copy Helper",
    name_zh="电商卖点文案示例插件",
    version="1.0.0",
    category="tools-capabilities",
    execution_mode="local_bridge",
    compat=["superai", "mcp", "dsh"],
    license="MIT",
    intent_tags=["ecommerce", "copywriting", "电商", "卖点文案"],
    summary_en="Generates concise bilingual product titles and selling points.",
    summary_zh="一键生成双语商品标题与核心卖点清单的轻量示例插件。",
    homepage="https://superai.fan/plugins/hello-ecommerce-plugin",
    repository="https://github.com/superai-fan/superai-desktop",
    zero_trust_verified=True,
)

plugin = SuperAIPlugin(manifest)

@plugin.tool("generate_copy", description="Draft product title & 3 bullet USPs")
def generate_copy(product: str, audience: str = "global shoppers") -> dict:
    return {
        "title": f"{product} — Built for {audience}",
        "bullets": [f"Fast setup for {product}", "Clean minimalist design", "Verified quality"],
    }
```

### 2. Test Locally / 本地一键测试

```bash
git clone https://github.com/superai-fan/superai-desktop.git
cd superai-desktop
pytest -v
python examples/hello-ecommerce-plugin/plugin.py --demo
```

### 3. Submit to the Official Plugin Registry / 社区投稿上架

1. Publish your open-source plugin repository with a valid `superai-plugin.json` and permissive license (`MIT` / `Apache-2.0` / `BSD` / `ISC`).
2. Fork [`superai-fan/superai-plugin-registry`](https://github.com/superai-fan/superai-plugin-registry), add your entry to `registry/registry.json`, and open a Pull Request.
3. Once automated Zero-Trust CI turns green, your plugin becomes discoverable across all six SuperAI Desktop workstations.

---

## Community & Support / 社区与反馈

- **Download Clients / 客户端下载**: [https://superai.fan/#clients](https://superai.fan/#clients)
- **Plugin Marketplace / 插件注册中心**: [https://github.com/superai-fan/superai-plugin-registry](https://github.com/superai-fan/superai-plugin-registry)
- **Report a Bug / 问题反馈**: [Open a Bug Report](./.github/ISSUE_TEMPLATE/bug_report.yml)
- **Request a Feature / 需求建议**: [Open a Feature Request](./.github/ISSUE_TEMPLATE/feature_request.yml)

## License / 许可证

The **SuperAI Plugin SDK**, examples, and documentation in this repository are released under the [MIT License](./LICENSE).
Official SuperAI Desktop client installers are distributed separately via [https://superai.fan/#clients](https://superai.fan/#clients).
