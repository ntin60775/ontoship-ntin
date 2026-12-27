/**
 * spec: docs/plans/spawn-fresh-layout.md#Г4 — the pool cursor lives in the
 * plugin memory per parent session and the pool list comes from the live file.
 */
import assert from 'node:assert/strict'
import { mkdirSync, rmSync, unlinkSync } from 'node:fs'
import { join } from 'node:path'
import { test } from 'node:test'
import { OntoshipError } from '../src/errors.ts'
import { SPAWN_ROLE_PARAMETERS } from '../src/host.ts'
import {
  tempDir,
  toolHost,
  validLayouts,
  writeLayouts as writeDocument,
  type FakeToolHost,
} from './helpers.ts'

function exec(sessionId: string): unknown {
  return {
    agent: { session: { id: sessionId } },
    signal: new AbortController().signal,
  }
}

function withPool(pool: string[]): Record<string, unknown> {
  const document = validLayouts()
  ;(document.layouts as Array<Record<string, unknown>>)[0]!.pool = pool
  return document
}

function routeOf(result: unknown): string {
  return (result as { route: string }).route
}

function spawnPool(host: FakeToolHost, sessionId = 'parent-session'): Promise<unknown> {
  return host.tool('spawn_role').execute(
    { role: 'curator', prompt: 'do the work', slot: 'pool' },
    exec(sessionId),
  )
}

async function rejection(promise: Promise<unknown>): Promise<OntoshipError> {
  try {
    await promise
  } catch (error) {
    assert.ok(error instanceof OntoshipError, `expected OntoshipError, got ${String(error)}`)
    return error
  }
  assert.fail('expected a refusal')
}

// spec: docs/plans/spawn-fresh-layout.md#Г4 — the live pool is dealt round-robin
test('the live pool is dealt round-robin in the parent session', async (t) => {
  const dir = tempDir(t)
  writeDocument(dir, validLayouts())
  const host = toolHost(dir)
  t.after(() => host.close())

  const routes: string[] = []
  for (let index = 0; index < 5; index++) routes.push(routeOf(await spawnPool(host)))
  assert.deepEqual(routes, ['q38', 'glm-high', 'qmax', 'q38', 'glm-high'])
  assert.equal(host.spawnCalls().length, 5)

  const expected = [
    { provider: 'qwen-token-plan', model: 'qwen3.8-flash', reasoningEffort: 'xhigh' },
    { provider: 'qwen-token-plan-glm', model: 'glm-5.4', reasoningEffort: 'high' },
    { provider: 'qwen-token-plan-max', model: 'qwen4-max', reasoningEffort: 'medium' },
  ]
  host.spawnCalls().forEach((call, index) => {
    assert.deepEqual(call.agentOptions, expected[index % expected.length])
  })
})

// spec: docs/plans/spawn-fresh-layout.md#Г4 — the index is taken modulo the new list length
test('the pool index follows the new pool length after a shrink and an expansion in the live file', async (t) => {
  const dir = tempDir(t)
  writeDocument(dir, validLayouts())
  const host = toolHost(dir)
  t.after(() => host.close())

  const routes: string[] = []
  routes.push(routeOf(await spawnPool(host)))
  routes.push(routeOf(await spawnPool(host)))

  writeDocument(dir, withPool(['glm-high', 'qmax']))
  routes.push(routeOf(await spawnPool(host)))

  writeDocument(dir, withPool(['q38', 'glm-high', 'qmax']))
  routes.push(routeOf(await spawnPool(host)))
  routes.push(routeOf(await spawnPool(host)))

  assert.deepEqual(routes, ['q38', 'glm-high', 'glm-high', 'q38', 'glm-high'])
})

// spec: docs/plans/spawn-fresh-layout.md#Г4 — role slots never touch the pool cursor
test('role slots leave the pool cursor alone', async (t) => {
  const dir = tempDir(t)
  writeDocument(dir, validLayouts())
  const host = toolHost(dir)
  t.after(() => host.close())

  const spawnRole = (slot: string) => host.tool('spawn_role').execute(
    { role: 'curator', prompt: 'do the work', slot },
    exec('parent-session'),
  )

  assert.equal(routeOf(await spawnRole('role')), 'q38')
  assert.equal(routeOf(await spawnRole('pool')), 'q38')
  assert.equal(routeOf(await spawnRole('role')), 'q38')
  assert.equal(routeOf(await spawnRole('pool')), 'glm-high')
})

// spec: docs/plans/spawn-fresh-layout.md#Г4 — a refused activation leaves the pool cursor alone
test('a refused startActivation leaves the pool cursor alone', async (t) => {
  const dir = tempDir(t)
  writeDocument(dir, validLayouts())
  let attempts = 0
  const host = toolHost(dir, {
    startActivation: async () => {
      attempts += 1
      if (attempts === 1) throw new Error('provider refused the child')
      return { childId: `child-${attempts}`, name: `child-${attempts}` }
    },
  })
  t.after(() => host.close())

  const error = await rejection(spawnPool(host))
  assert.equal(error.code, 'SPAWN_FAILED')
  assert.match(error.message, /provider refused the child/)
  assert.equal(host.spawnCalls().length, 1)

  assert.equal(routeOf(await spawnPool(host)), 'q38')
  assert.equal(routeOf(await spawnPool(host)), 'glm-high')
  assert.equal(host.spawnCalls().length, 3)
})

// spec: docs/plans/spawn-fresh-layout.md#Г4 — a live-file refusal leaves the pool cursor alone
test('a live-file refusal leaves the pool cursor alone', async (t) => {
  const dir = tempDir(t)
  writeDocument(dir, validLayouts())
  const host = toolHost(dir)
  t.after(() => host.close())

  assert.equal(routeOf(await spawnPool(host)), 'q38')
  unlinkSync(join(dir, 'layouts.yaml'))

  const error = await rejection(spawnPool(host))
  assert.equal(error.code, 'LAYOUTS_NOT_CONFIGURED')
  assert.equal(host.spawnCalls().length, 1)

  writeDocument(dir, validLayouts())
  assert.equal(routeOf(await spawnPool(host)), 'glm-high')
  assert.equal(host.spawnCalls().length, 2)
})

// spec: docs/plans/spawn-fresh-layout.md#Г4 — a refused journal append does not roll the cursor back
test('a journal refusal after a successful spawn does not roll the pool cursor back', async (t) => {
  const dir = tempDir(t)
  writeDocument(dir, validLayouts())
  const host = toolHost(dir)
  t.after(() => host.close())

  assert.equal(routeOf(await spawnPool(host)), 'q38')
  const journal = join(dir, 'routes.log')
  unlinkSync(journal)
  mkdirSync(journal)

  const error = await rejection(spawnPool(host))
  assert.equal(error.code, 'JOURNAL_FAILED')
  assert.equal(host.spawnCalls().length, 2)

  rmSync(journal, { recursive: true, force: true })
  assert.equal(routeOf(await spawnPool(host)), 'qmax')
  assert.equal(host.spawnCalls().length, 3)
})

// spec: docs/plans/spawn-fresh-layout.md#Г4 — two parent sessions keep two cursors
test('two parent sessions keep independent pool cursors', async (t) => {
  const dir = tempDir(t)
  writeDocument(dir, validLayouts())
  const host = toolHost(dir)
  t.after(() => host.close())

  assert.equal(routeOf(await spawnPool(host, 'parent-a')), 'q38')
  assert.equal(routeOf(await spawnPool(host, 'parent-b')), 'q38')
  assert.equal(routeOf(await spawnPool(host, 'parent-a')), 'glm-high')
  assert.equal(routeOf(await spawnPool(host, 'parent-b')), 'glm-high')
  assert.equal(routeOf(await spawnPool(host, 'parent-a')), 'qmax')
  assert.equal(routeOf(await spawnPool(host, 'parent-b')), 'qmax')
})

test('the skill names the role and the slot, never a provider or a model', () => {
  const properties = Object.keys((SPAWN_ROLE_PARAMETERS as { properties: Record<string, unknown> }).properties).sort()
  assert.deepEqual(properties, ['cwd', 'description', 'name', 'prompt', 'role', 'slot'])
  assert.equal(properties.includes('provider'), false)
  assert.equal(properties.includes('model'), false)
  assert.equal(properties.includes('effort'), false)
  const slot = (SPAWN_ROLE_PARAMETERS as { properties: Record<string, { enum?: string[] }> }).properties.slot
  assert.deepEqual(slot?.enum, ['role', 'pool'])
})
