/**
 * spec: docs/plans/layouts-panel-creation.md#Г4 — while the live file is
 * absent, `roles_check`, `spawn_role` and `spawn_batch_begin` refuse with the
 * named reason and the panel pointer; no child starts, no journal line is
 * written and no batch opens.
 */
import assert from 'node:assert/strict'
import { existsSync } from 'node:fs'
import { join } from 'node:path'
import { test } from 'node:test'
import { OntoshipError } from '../src/errors.ts'
import { apply } from '../src/host.ts'
import { tempDir, validLayouts, writeLayouts as writeDocument } from './helpers.ts'

interface ToolDefinition {
  readonly name: string
  execute(args: unknown, exec: unknown): Promise<unknown>
}

interface FakeToolHost {
  tool(name: string): ToolDefinition
  spawnCalls(): number
  close(): void
}

function toolHost(dir: string): FakeToolHost {
  const tools = new Map<string, ToolDefinition>()
  let spawnCalls = 0
  const disposers: Array<() => void> = []
  const ctx = {
    tools: {
      register(definition: ToolDefinition) {
        tools.set(definition.name, definition)
        return () => tools.delete(definition.name)
      },
    },
    subagents: {
      async startActivation() {
        spawnCalls += 1
        return { childId: 'child', name: 'child' }
      },
    },
    get(service: string) {
      if (service === 'profileContext') return { name: 'test' }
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
    spawnCalls: () => spawnCalls,
    close() {
      for (const dispose of disposers) dispose()
    },
  }
}

function exec(): unknown {
  return {
    agent: { session: { id: 'parent-session' } },
    signal: new AbortController().signal,
  }
}

function refusalOf(error: unknown): OntoshipError {
  assert.ok(error instanceof OntoshipError, `expected OntoshipError, got ${String(error)}`)
  return error
}

test('tools refuse with the named not-configured reason and spawn nothing', async (t) => {
  const dir = tempDir(t)
  const host = toolHost(dir)
  t.after(() => host.close())

  const calls: Array<[string, Record<string, unknown>]> = [
    ['roles_check', {}],
    ['spawn_batch_begin', {}],
    ['spawn_role', { role: 'some-role', prompt: 'do the work' }],
  ]
  for (const [name, args] of calls) {
    let caught: unknown
    try {
      await host.tool(name).execute(args, exec())
    } catch (error) {
      caught = error
    }
    const refusal = refusalOf(caught)
    assert.equal(refusal.code, 'LAYOUTS_NOT_CONFIGURED', name)
    assert.match(refusal.message, /раскладка не настроена/, name)
    assert.match(refusal.message, /панел/, name)
  }

  assert.equal(host.spawnCalls(), 0, 'no child may start before the layout exists')
  assert.equal(existsSync(join(dir, 'layouts.yaml')), false)
  assert.equal(existsSync(join(dir, 'routes.log')), false)
})

test('a refused begin does not leave a batch open', async (t) => {
  const dir = tempDir(t)
  const host = toolHost(dir)
  t.after(() => host.close())
  const batchBegin = host.tool('spawn_batch_begin')

  let refused: unknown
  try {
    await batchBegin.execute({}, exec())
  } catch (error) {
    refused = error
  }
  assert.equal(refusalOf(refused).code, 'LAYOUTS_NOT_CONFIGURED')

  writeDocument(dir, validLayouts())
  const deadline = Date.now() + 3000
  let opened: unknown
  let last: unknown
  while (Date.now() < deadline) {
    try {
      opened = await batchBegin.execute({}, exec())
      break
    } catch (error) {
      last = error
      if (error instanceof OntoshipError && error.code !== 'LAYOUTS_NOT_CONFIGURED') throw error
      await new Promise(resolve => setTimeout(resolve, 20))
    }
  }
  assert.ok(opened !== undefined, `the batch never opened after the layout appeared: ${String(last)}`)
  assert.equal((opened as { kind: string }).kind, 'batch_begin')
})
