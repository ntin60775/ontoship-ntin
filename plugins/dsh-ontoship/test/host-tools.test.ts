/**
 * spec: docs/plans/layouts-panel-creation.md#Г4 — while the live file is
 * absent, `roles_check` and `spawn_role` refuse with the named reason and the
 * panel pointer; no child starts and no journal line is written.
 * spec: docs/plans/spawn-fresh-layout.md#Г1 — `spawn_role` reads the live file on every call
 * spec: docs/plans/spawn-fresh-layout.md#Г2 — live-file refusals are loud and leave the pool counter alone
 * spec: docs/plans/spawn-fresh-layout.md#Г3 — the plugin exposes exactly `roles_check` and `spawn_role`
 */
import assert from 'node:assert/strict'
import { existsSync, mkdirSync, readFileSync, rmSync, unlinkSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { test } from 'node:test'
import { OntoshipError } from '../src/errors.ts'
import {
  tempDir,
  toolHost,
  validLayouts,
  writeLayouts as writeDocument,
  type FakeToolHost,
} from './helpers.ts'

function exec(sessionId = 'parent-session'): unknown {
  return {
    agent: { session: { id: sessionId } },
    signal: new AbortController().signal,
  }
}

function refusalOf(error: unknown): OntoshipError {
  assert.ok(error instanceof OntoshipError, `expected OntoshipError, got ${String(error)}`)
  return error
}

async function rejection(promise: Promise<unknown>): Promise<OntoshipError> {
  try {
    await promise
  } catch (error) {
    return refusalOf(error)
  }
  assert.fail('expected a refusal')
}

function routeOf(result: unknown): string {
  return (result as { route: string }).route
}

function spawnRole(host: FakeToolHost, args: Record<string, unknown>, sessionId = 'parent-session'): Promise<unknown> {
  return host.tool('spawn_role').execute(args, exec(sessionId))
}

function spawnPool(host: FakeToolHost): Promise<unknown> {
  return spawnRole(host, { role: 'curator', prompt: 'do the work', slot: 'pool' })
}

/** The G1 document: three normal routes and two layouts over the same role set. */
function freshDocument(): Record<string, unknown> {
  return {
    version: 1,
    peak_windows: [],
    routes: [
      { name: 'route-m1', provider: 'provider-m1', model: 'model-m1', effort: 'high', family: 'family-m1', peak: 'normal' },
      { name: 'route-m2', provider: 'provider-m2', model: 'model-m2', effort: 'low', family: 'family-m2', peak: 'normal' },
      { name: 'route-m3', provider: 'provider-m3', model: 'model-m3', effort: 'max', family: 'family-m3', peak: 'normal' },
    ],
    layouts: [
      {
        name: 'alpha',
        active: true,
        pool: ['route-m1', 'route-m2'],
        roles: { chairman: 'route-m1', curator: 'route-m1' },
      },
      {
        name: 'beta',
        active: false,
        pool: ['route-m1', 'route-m2'],
        roles: { chairman: 'route-m1', curator: 'route-m3' },
      },
    ],
  }
}

function invalidPoolDocument(): Record<string, unknown> {
  const document = validLayouts()
  ;(document.layouts as Array<Record<string, unknown>>)[0]!.pool = ['q38']
  return document
}

async function refusalScenario(
  t: { after(callback: () => void): void },
  breakLiveFile: (path: string) => void,
  expectedCode: string,
  restoreLiveFile: (dir: string, path: string) => void = (dir) => {
    writeDocument(dir, validLayouts())
  },
): Promise<void> {
  const dir = tempDir(t)
  const path = join(dir, 'layouts.yaml')
  writeDocument(dir, validLayouts())
  const host = toolHost(dir)
  t.after(() => host.close())

  assert.equal(routeOf(await spawnPool(host)), 'q38')
  assert.equal(host.spawnCalls().length, 1)

  breakLiveFile(path)
  const error = await rejection(spawnPool(host))
  assert.equal(error.code, expectedCode)
  assert.ok(error.message.trim().length > 0, 'a refusal must carry its reason')
  assert.equal(host.spawnCalls().length, 1, 'the refused call must not start a child')

  restoreLiveFile(dir, path)
  assert.equal(routeOf(await spawnPool(host)), 'glm-high')
  assert.equal(host.spawnCalls().length, 2)
  assert.equal(host.spawnCalls()[1]!.agentOptions.model, 'glm-5.4')
}

test('tools refuse with the named not-configured reason and spawn nothing', async (t) => {
  const dir = tempDir(t)
  const host = toolHost(dir)
  t.after(() => host.close())

  const calls: Array<[string, Record<string, unknown>]> = [
    ['roles_check', {}],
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

  assert.equal(host.spawnCalls().length, 0, 'no child may start before the layout exists')
  assert.equal(existsSync(join(dir, 'layouts.yaml')), false)
  assert.equal(existsSync(join(dir, 'routes.log')), false)
})

// spec: docs/plans/spawn-fresh-layout.md#Г1 — the route comes from the live file on every call
test('spawn_role picks fresh route and active layout from disk on each call', async (t) => {
  const dir = tempDir(t)
  writeDocument(dir, freshDocument())
  const host = toolHost(dir, {
    models: {
      'provider-m1': ['model-m1'],
      'provider-m2': ['model-m2'],
      'provider-m3': ['model-m3'],
    },
  })
  t.after(() => host.close())

  const spawn = () => spawnRole(host, { role: 'curator', prompt: 'do the work' })

  const first = await spawn()
  assert.equal(routeOf(first), 'route-m1')

  const edited = freshDocument()
  const editedAlpha = (edited.layouts as Array<Record<string, unknown>>)[0]!
  ;(editedAlpha.roles as Record<string, unknown>).curator = 'route-m2'
  writeDocument(dir, edited)
  const second = await spawn()
  assert.equal(routeOf(second), 'route-m2')

  const switched = freshDocument()
  const switchedLayouts = switched.layouts as Array<Record<string, unknown>>
  switchedLayouts[0]!.active = false
  switchedLayouts[1]!.active = true
  writeDocument(dir, switched)
  const third = await spawn()
  assert.equal(routeOf(third), 'route-m3')

  const options = host.spawnCalls().map(call => call.agentOptions)
  assert.deepEqual(options, [
    { provider: 'provider-m1', model: 'model-m1', reasoningEffort: 'high' },
    { provider: 'provider-m2', model: 'model-m2', reasoningEffort: 'low' },
    { provider: 'provider-m3', model: 'model-m3', reasoningEffort: 'max' },
  ])
  assert.equal(new Set(options.map(option => JSON.stringify(option))).size, 3, 'M1, M2 and M3 must be pairwise distinct')
  t.diagnostic(
    `agentOptions: M1=${JSON.stringify(options[0])} M2=${JSON.stringify(options[1])} M3=${JSON.stringify(options[2])}`,
  )
})

// spec: docs/plans/spawn-fresh-layout.md#Г2 — a missing live file refuses loudly
test('a missing live file refuses spawn_role with LAYOUTS_NOT_CONFIGURED and keeps the pool counter', async (t) => {
  await refusalScenario(t, path => {
    unlinkSync(path)
  }, 'LAYOUTS_NOT_CONFIGURED')
})

// spec: docs/plans/spawn-fresh-layout.md#Г2 — an unreadable live file refuses loudly
test('a directory in place of the live file refuses with LAYOUTS_UNREADABLE and keeps the pool counter', async (t) => {
  await refusalScenario(
    t,
    path => {
      unlinkSync(path)
      mkdirSync(path)
    },
    'LAYOUTS_UNREADABLE',
    (dir, path) => {
      rmSync(path, { recursive: true, force: true })
      writeDocument(dir, validLayouts())
    },
  )
})

// spec: docs/plans/spawn-fresh-layout.md#Г2 — a YAML syntax error refuses loudly
test('a broken YAML live file refuses with LAYOUTS_YAML and keeps the pool counter', async (t) => {
  await refusalScenario(t, path => {
    writeFileSync(path, 'routes: [unclosed\n', 'utf8')
  }, 'LAYOUTS_YAML')
})

// spec: docs/plans/spawn-fresh-layout.md#Г2 — an invalid schema refuses loudly
test('an invalid pool in the live file refuses with LAYOUTS_INVALID and keeps the pool counter', async (t) => {
  await refusalScenario(t, path => {
    const document = invalidPoolDocument()
    writeDocument(join(path, '..'), document)
  }, 'LAYOUTS_INVALID')
})

// spec: docs/plans/spawn-fresh-layout.md#Г3 — the registered tool set is exactly two tools
test('the plugin registers exactly roles_check and spawn_role', (t) => {
  const dir = tempDir(t)
  const host = toolHost(dir)
  t.after(() => host.close())

  assert.deepEqual([...host.toolNames()].sort(), ['roles_check', 'spawn_role'])
})

// spec: docs/plans/spawn-fresh-layout.md#Г3 — no earlier tool call is needed before a spawn
test('spawn_role starts a child without calling any other tool first', async (t) => {
  const dir = tempDir(t)
  writeDocument(dir, validLayouts())
  const host = toolHost(dir)
  t.after(() => host.close())

  const started = await spawnRole(host, { role: 'curator', prompt: 'do the work' })
  assert.equal((started as { kind: string }).kind, 'activation')
  assert.equal(routeOf(started), 'q38')
  assert.equal(host.spawnCalls().length, 1)
  assert.deepEqual(host.spawnCalls()[0]!.agentOptions, {
    provider: 'qwen-token-plan',
    model: 'qwen3.8-flash',
    reasoningEffort: 'xhigh',
  })

  const lines = readFileSync(join(dir, 'routes.log'), 'utf8').trim().split('\n')
  assert.equal(lines.length, 1)
  const entry = JSON.parse(lines[0]!) as Record<string, unknown>
  assert.deepEqual(Object.keys(entry).sort(), ['role', 'route', 'session', 'time'])
  assert.equal(entry.role, 'curator')
  assert.equal(entry.route, 'q38')
  assert.equal(entry.session, 'child-1')
  assert.equal(Number.isNaN(Date.parse(String(entry.time))), false)
})

// spec: docs/plans/spawn-fresh-layout.md#Г4 — the tool definition declares no isConcurrencySafe
test('the spawn_role definition declares no isConcurrencySafe', (t) => {
  const dir = tempDir(t)
  const host = toolHost(dir)
  t.after(() => host.close())

  const definition = host.tool('spawn_role')
  assert.equal(Object.hasOwn(definition, 'isConcurrencySafe'), false)
  assert.equal('isConcurrencySafe' in definition, false)
})
