/**
 * spec: docs/plans/delegation-presets.md#Г5 — a spawn batch pins the active layout and file hash
 * К2.6 (Г5): a batch is an explicit run — `spawn_batch_begin` pins the active
 * layout and the file hash, `spawn_batch_end` closes it. An edit between them
 * changes neither a role route nor a pool slot; the next batch applies it.
 * A second begin, a close without a begin and a spawn without a begin refuse.
 */
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { test } from 'node:test'
import { BatchStore, openBatch } from '../src/batch.ts'
import { OntoshipError } from '../src/errors.ts'
import { LayoutsLoader } from '../src/loader.ts'
import { resolveRole } from '../src/resolve.ts'
import type { LayoutsState } from '../src/types.ts'
import { seedFixture, tempDir, validLayouts, writeLayouts } from './helpers.ts'

const ALIVE = (): boolean => true

function loader(dir: string): LayoutsLoader {
  seedFixture(dir)
  return new LayoutsLoader({ dataDir: dir })
}

function refusal(action: () => unknown): OntoshipError {
  try {
    action()
  } catch (error) {
    assert.ok(error instanceof OntoshipError, `expected OntoshipError, got ${String(error)}`)
    return error
  }
  assert.fail('expected a refusal')
}

async function roleRoute(state: LayoutsState, role: string): Promise<string> {
  const resolved = await resolveRole({ state, role, now: new Date('2026-12-10T08:00:00+08:00'), isAlive: ALIVE })
  return resolved.route.name
}

test('a batch records the layout identifier and the file hash', (t) => {
  const dir = tempDir(t)
  const subject = loader(dir)
  const state = subject.load()
  assert.equal(state.ok, true)
  const now = new Date('2026-12-10T08:00:00+08:00')
  const batch = openBatch(state, 1, now)
  const bytes = readFileSync(join(dir, 'layouts.yaml'))
  assert.equal(batch.hash, createHash('sha256').update(bytes).digest('hex'))
  assert.equal(state.ok && state.hash, batch.hash)
  assert.equal(batch.layout, 'fresh')
  assert.equal(batch.id, `fresh@${batch.hash.slice(0, 12)}#1`)
  assert.equal(batch.openedAt, now.toISOString())
})

test('begin over an open batch, end without one and spawn without one refuse', (t) => {
  const dir = tempDir(t)
  const subject = loader(dir)
  const state = subject.load()
  assert.equal(state.ok, true)
  const store = new BatchStore()
  const opened = store.open('session-1', state, new Date('2026-12-10T08:00:00+08:00'))
  const second = refusal(() => store.open('session-1', state, new Date()))
  assert.equal(second.code, 'BATCH_ALREADY_OPEN')
  assert.match(second.message, new RegExp(`batch "${opened.id}" is already open`))
  const missingEnd = refusal(() => store.close('session-2'))
  assert.equal(missingEnd.code, 'BATCH_NOT_OPEN')
  assert.match(missingEnd.message, /spawn_batch_end requires spawn_batch_begin/)
  const missingSpawn = refusal(() => store.require('session-2'))
  assert.equal(missingSpawn.code, 'BATCH_NOT_OPEN')
  assert.match(missingSpawn.message, /call spawn_batch_begin before spawn_role/)
  assert.equal(store.close('session-1').id, opened.id)
})

test('an edit between begin and end changes neither the route nor the pool slot', async (t) => {
  const dir = tempDir(t)
  const subject = loader(dir)
  const first = subject.load()
  assert.equal(first.ok, true)
  const store = new BatchStore()
  const batch = store.open('session-1', first, new Date('2026-12-10T08:00:00+08:00'))
  assert.equal(await roleRoute(batch.state, 'curator'), 'q38')
  assert.equal(batch.peekPoolRoute(), 'q38')

  const document = validLayouts()
  const fresh = (document.layouts as Array<Record<string, unknown>>)[0]!
  ;(fresh.roles as Record<string, unknown>).curator = 'qmax'
  fresh.pool = ['glm-high', 'qmax']
  writeLayouts(dir, document)
  const reloaded = subject.refresh()
  assert.equal(reloaded.ok, true)

  // The open batch still answers from the document pinned at begin.
  assert.equal(batch.hash, first.ok ? first.hash : '')
  assert.equal(await roleRoute(batch.state, 'curator'), 'q38')
  assert.equal(batch.peekPoolRoute(), 'q38')

  store.close('session-1')
  const next = store.open('session-1', reloaded, new Date('2026-12-10T08:01:00+08:00'))
  assert.notEqual(next.hash, batch.hash)
  assert.equal(await roleRoute(next.state, 'curator'), 'qmax')
  assert.equal(next.peekPoolRoute(), 'glm-high')
})

test('the next batch restarts the pool counter', (t) => {
  const dir = tempDir(t)
  const subject = loader(dir)
  const state = subject.load()
  assert.equal(state.ok, true)
  const store = new BatchStore()
  const first = store.open('session-1', state, new Date('2026-12-10T08:00:00+08:00'))
  first.peekPoolRoute()
  first.commitPoolSlot()
  assert.equal(first.peekPoolRoute(), 'glm-high')
  store.close('session-1')
  const second = store.open('session-1', state, new Date('2026-12-10T08:01:00+08:00'))
  assert.equal(second.peekPoolRoute(), 'q38')
  assert.equal(second.dealt, 0)
})

test('a broken file cannot open a batch', () => {
  assert.throws(
    () => openBatch(
      { ok: false, configured: true, path: 'memory://broken', error: new OntoshipError('LAYOUTS_INVALID', 'broken') },
      1,
      new Date(),
    ),
    /broken/,
  )
})