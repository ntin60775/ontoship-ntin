/** Shared fixtures for the plugin tests: one valid document and temp trees. */
import { copyFileSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { stringify } from 'yaml'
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

/** A validated in-memory state, for resolve/roles/batch tests. */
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