/** Shared fixtures for the plugin tests: one valid document and temp trees. */
import assert from 'node:assert/strict'
import { copyFileSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { stringify } from 'yaml'
import { apply } from '../src/host.ts'
import { validateLayouts } from '../src/schema.ts'
import type { LayoutsFile, LayoutsState } from '../src/types.ts'

export const PLUGIN_ROOT = join(dirname(fileURLToPath(import.meta.url)), '..')
export const FIXTURE = join(PLUGIN_ROOT, 'test', 'fixtures', 'layouts.yaml')

/** A fresh, valid document; every test mutates its own copy. */
export function validLayouts(): Record<string, unknown> {
  return {
    version: 1,
    peak_windows: [
      {
        name: 'morning',
        timezone: 'Asia/Shanghai',
        weekdays: ['mon', 'tue', 'wed', 'thu', 'fri'],
        start: '09:00',
        end: '12:00',
      },
      {
        name: 'afternoon',
        timezone: 'Asia/Shanghai',
        weekdays: ['mon', 'tue', 'wed', 'thu', 'fri'],
        start: '14:00',
        end: '18:00',
      },
      {
        // Deliberately outside the DeepSeek price list: a window is data, not
        // a constant. Sunday 10:00-11:00 is peak only because this entry says so.
        name: 'custom',
        timezone: 'Asia/Shanghai',
        weekdays: ['sun'],
        start: '10:00',
        end: '11:00',
      },
    ],
    routes: [
      { name: 'q38', provider: 'qwen-token-plan', model: 'qwen3.8-flash', effort: 'xhigh', family: 'qwen3.8-flash', peak: 'normal' },
      { name: 'glm-high', provider: 'qwen-token-plan-glm', model: 'glm-5.4', effort: 'high', family: 'glm-5.4', peak: 'normal' },
      { name: 'qmax', provider: 'qwen-token-plan-max', model: 'qwen4-max', effort: 'medium', family: 'qwen4-max', peak: 'normal' },
      { name: 'cash', provider: 'deepseek-account', model: 'deepseek-flash', effort: 'max', family: 'deepseek-flash', peak: 'route', peak_target: 'cash-plan' },
      { name: 'cash-plan', provider: 'qwen-token-plan-deepseek', model: 'deepseek-v4.1-flash-1017', effort: 'max', family: 'deepseek-flash', peak: 'normal' },
      { name: 'cash-wait', provider: 'deepseek-account', model: 'deepseek-flash', effort: 'max', family: 'deepseek-flash', peak: 'wait' },
    ],
    layouts: [
      {
        name: 'fresh',
        active: true,
        pool: ['q38', 'glm-high', 'qmax'],
        roles: {
          'reviewer-spec': 'qmax',
          'reviewer-tests': 'glm-high',
          'reviewer-code': 'cash',
          'reviewer-kb': 'q38',
          critic: 'glm-high',
          chairman: 'glm-high',
          curator: 'q38',
        },
      },
      {
        name: 'other',
        active: false,
        pool: ['q38', 'glm-high'],
        // The role-set invariant: every layout declares the same roles as `fresh`.
        roles: {
          'reviewer-spec': 'qmax',
          'reviewer-tests': 'glm-high',
          'reviewer-code': 'cash',
          'reviewer-kb': 'q38',
          critic: 'glm-high',
          chairman: 'glm-high',
          curator: 'q38',
        },
      },
    ],
  }
}

/** A validated in-memory state, for resolve and roles tests. */
export function memoryState(document: Record<string, unknown> = validLayouts(), hash = 'a'.repeat(64)): LayoutsState {
  const layouts: LayoutsFile = validateLayouts(document)
  return { ok: true, path: 'memory://layouts.yaml', hash, layouts }
}

/** A temp directory removed when the test ends. */
export function tempDir(t: { after(callback: () => void): void }): string {
  const dir = mkdtempSync(join(tmpdir(), 'ontoship-test-'))
  t.after(() => rmSync(dir, { recursive: true, force: true }))
  return dir
}

/** Write a YAML document into a temp directory. */
export function writeLayouts(dir: string, document: Record<string, unknown>): string {
  const path = join(dir, 'layouts.yaml')
  writeFileSync(path, stringify(document), 'utf8')
  return path
}

/** Put the test document at the live layouts path of a temp data directory. */
export function seedFixture(dir: string): string {
  const path = join(dir, 'layouts.yaml')
  copyFileSync(FIXTURE, path)
  return path
}

/** Poll a condition until it holds or the deadline passes. */
export async function waitFor(predicate: () => boolean, timeoutMs = 3000): Promise<void> {
  const deadline = Date.now() + timeoutMs
  while (Date.now() < deadline) {
    if (predicate()) return
    await new Promise(resolve => setTimeout(resolve, 20))
  }
  throw new Error(`condition did not hold within ${timeoutMs}ms`)
}

/** One `ctx.subagents.startActivation` argument set captured by {@link toolHost}. */
export interface SpawnActivationSpec {
  readonly provider: string
  readonly label: string
  readonly name?: string
  readonly cwd?: string
  readonly prompt: readonly { type: 'text'; text: string }[]
  readonly parent: { readonly session: { readonly id: unknown } }
  readonly agentOptions: {
    readonly provider: string
    readonly model: string
    readonly reasoningEffort: string
  }
  readonly signal: AbortSignal
  readonly delivery: 'parent' | 'caller'
}

/** A tool definition registered through the fake host context. */
export interface FakeToolDefinition {
  readonly name: string
  readonly description: string
  readonly parameters: Record<string, unknown>
  readonly output: unknown
  execute(args: unknown, exec: unknown): Promise<unknown>
}

/** The fake host context: registered tools, captured spawns and cleanup. */
export interface FakeToolHost {
  tool(name: string): FakeToolDefinition
  toolNames(): readonly string[]
  spawnCalls(): readonly SpawnActivationSpec[]
  close(): void
}

/** Options of {@link toolHost}. */
export interface ToolHostOptions {
  /** Model ids advertised per provider; fixtures route through this catalog. */
  readonly models?: Readonly<Record<string, readonly string[]>>
  /** Replace the successful startActivation result, or throw to refuse the spawn. */
  readonly startActivation?: (
    spec: SpawnActivationSpec,
  ) => Promise<{ readonly childId: unknown; readonly name: string }>
}

/** The live catalog of the fixture routes, all with `peak: normal`. */
const FIXTURE_MODELS: Readonly<Record<string, readonly string[]>> = {
  'qwen-token-plan': ['qwen3.8-flash'],
  'qwen-token-plan-glm': ['glm-5.4'],
  'qwen-token-plan-max': ['qwen4-max'],
  'deepseek-account': ['deepseek-flash'],
  'qwen-token-plan-deepseek': ['deepseek-v4.1-flash-1017'],
}

/**
 * Mount the real host adapter over a temporary data directory and a fake host
 * context. The fake serves `llm.listModels` from the fixture catalog, and
 * captures every `ctx.subagents.startActivation` argument set.
 */
export function toolHost(dir: string, options: ToolHostOptions = {}): FakeToolHost {
  const tools = new Map<string, FakeToolDefinition>()
  const calls: SpawnActivationSpec[] = []
  const disposers: Array<() => void> = []
  const ctx = {
    tools: {
      register(definition: FakeToolDefinition) {
        tools.set(definition.name, definition)
        return () => tools.delete(definition.name)
      },
    },
    subagents: {
      async startActivation(spec: SpawnActivationSpec) {
        calls.push(spec)
        if (options.startActivation !== undefined) return options.startActivation(spec)
        const name = `child-${calls.length}`
        return { childId: name, name }
      },
    },
    get(service: string) {
      if (service === 'profileContext') return { name: 'test' }
      if (service === 'llm') {
        return {
          async listModels(provider: string) {
            const models = options.models?.[provider] ?? FIXTURE_MODELS[provider] ?? []
            return models.map(id => ({ id }))
          },
        }
      }
      return undefined
    },
    inject(_services: readonly string[], callback: (scope: unknown) => void) {
      callback(ctx)
    },
    on(_event: string, _listener: unknown) {
      return () => undefined
    },
    effect(callback: () => (() => void) | void) {
      const dispose = callback()
      if (typeof dispose === 'function') disposers.push(dispose)
      return () => undefined
    },
    logger: { info: () => undefined, warn: () => undefined, error: () => undefined },
  }
  apply(ctx as never, { dataDir: dir })
  return {
    tool(name) {
      const definition = tools.get(name)
      assert.ok(definition, `tool ${name} was not registered`)
      return definition
    },
    toolNames: () => [...tools.keys()],
    spawnCalls: () => calls,
    close() {
      for (const dispose of disposers) dispose()
    },
  }
}
