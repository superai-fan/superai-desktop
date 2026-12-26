/**
 * SuperAI Open-Source Plugin SDK (TypeScript, Zero-Dependency, MIT).
 *
 * Unified contract & local development scaffold for building SuperAI Desktop,
 * MCP (Model Context Protocol), and DSH-compatible plugins.
 */

export const OFFICIAL_CATEGORIES = [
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
] as const;

export type OfficialCategory = (typeof OFFICIAL_CATEGORIES)[number];
export type ExecutionMode = "cloud_mcp" | "local_bridge" | "hybrid" | "skill_md";
export type CompatProtocol = "superai" | "mcp" | "skill_md" | "dsh";
export type PermissiveLicense = "MIT" | "Apache-2.0" | "BSD-3-Clause" | "BSD-2-Clause" | "ISC" | "Unlicense";

export interface PluginManifest {
  id: string;
  slug: string;
  name_en: string;
  name_zh: string;
  version: string;
  category: OfficialCategory;
  execution_mode: ExecutionMode;
  compat: CompatProtocol[];
  license: PermissiveLicense;
  intent_tags: string[];
  summary_en: string;
  summary_zh: string;
  homepage: string;
  repository: string;
  zero_trust_verified: boolean;
}

export interface ToolDescriptor {
  name: string;
  description: string;
  inputSchema: Record<string, unknown>;
}

export interface HealthResponse {
  ok: true;
  protocol: "superai-plugin-v2";
  id: string;
  slug: string;
  version: string;
  category: OfficialCategory;
  compat: CompatProtocol[];
  tools: string[];
  uptime_sec: number;
}

export interface InvokeSuccess<T = unknown> {
  ok: true;
  slug: string;
  action: string;
  result: T;
}

export interface InvokeFailure {
  ok: false;
  slug: string;
  action: string;
  error: {
    code: "UNKNOWN_ACTION" | "INVALID_ARGUMENTS" | "EXECUTION_ERROR";
    message: string;
  };
}

export type InvokeResponse<T = unknown> = InvokeSuccess<T> | InvokeFailure;
export type ToolHandler<TArgs = Record<string, unknown>, TRes = unknown> = (
  args: TArgs,
) => Promise<TRes> | TRes;

const ID_RE = /^superai-([0-9]{2}|[a-z][a-z0-9-]{1,30})$/;
const SLUG_RE = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const SEMVER_RE = /^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z.-]+)?$/;
const HTTPS_RE = /^https:\/\/[A-Za-z0-9.-]+(?:\/[^\s]*)?$/;
const GH_REPO_RE = /^https:\/\/github\.com\/[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/;

export function validateManifest(manifest: PluginManifest): string[] {
  const errors: string[] = [];
  if (!ID_RE.test(manifest.id)) errors.push(`invalid id: ${manifest.id}`);
  if (!SLUG_RE.test(manifest.slug)) errors.push(`invalid slug: ${manifest.slug}`);
  if (!SEMVER_RE.test(manifest.version)) errors.push(`invalid semver: ${manifest.version}`);
  if (!OFFICIAL_CATEGORIES.includes(manifest.category)) {
    errors.push(`category must be one of the 23 official categories: ${manifest.category}`);
  }
  if (!manifest.compat.includes("superai")) {
    errors.push("compat must include 'superai'");
  }
  if (manifest.intent_tags.length < 2 || manifest.intent_tags.length > 15) {
    errors.push("intent_tags must contain 2..15 items");
  }
  if (!HTTPS_RE.test(manifest.homepage)) errors.push(`invalid homepage URL: ${manifest.homepage}`);
  if (!GH_REPO_RE.test(manifest.repository)) errors.push(`invalid GitHub repository URL: ${manifest.repository}`);
  return errors;
}

export class SuperAIPlugin {
  readonly manifest: PluginManifest;
  private readonly startedAtMs: number;
  private readonly tools = new Map<string, { descriptor: ToolDescriptor; handler: ToolHandler }>();

  constructor(manifest: PluginManifest) {
    const errors = validateManifest(manifest);
    if (errors.length > 0) {
      throw new Error(`Invalid PluginManifest: ${errors.join("; ")}`);
    }
    this.manifest = manifest;
    this.startedAtMs = Date.now();
  }

  registerTool<TArgs = Record<string, unknown>, TRes = unknown>(
    name: string,
    description: string,
    inputSchema: Record<string, unknown>,
    handler: ToolHandler<TArgs, TRes>,
  ): this {
    if (!/^[a-z][a-z0-9_-]{1,63}$/.test(name)) {
      throw new Error(`Invalid tool name: ${name}`);
    }
    this.tools.set(name, {
      descriptor: { name, description, inputSchema },
      handler: handler as ToolHandler,
    });
    return this;
  }

  listTools(): ToolDescriptor[] {
    return Array.from(this.tools.values(), (entry) => entry.descriptor);
  }

  health(): HealthResponse {
    return {
      ok: true,
      protocol: "superai-plugin-v2",
      id: this.manifest.id,
      slug: this.manifest.slug,
      version: this.manifest.version,
      category: this.manifest.category,
      compat: [...this.manifest.compat],
      tools: Array.from(this.tools.keys()).sort(),
      uptime_sec: Number(((Date.now() - this.startedAtMs) / 1000).toFixed(3)),
    };
  }

  async invoke<T = unknown>(
    action: string,
    args: Record<string, unknown> = {},
  ): Promise<InvokeResponse<T>> {
    const entry = this.tools.get(action);
    if (!entry) {
      return {
        ok: false,
        slug: this.manifest.slug,
        action,
        error: { code: "UNKNOWN_ACTION", message: `Tool '${action}' is not registered.` },
      };
    }
    try {
      const result = (await entry.handler(args)) as T;
      return { ok: true, slug: this.manifest.slug, action, result };
    } catch (err) {
      const message = err instanceof Error ? err.message : String(err);
      return {
        ok: false,
        slug: this.manifest.slug,
        action,
        error: { code: "EXECUTION_ERROR", message },
      };
    }
  }
}
