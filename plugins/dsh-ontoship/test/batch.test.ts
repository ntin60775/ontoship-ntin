/**
 * К2.6 (Г5): a batch pins the active layout and the file hash at its start; an
 * edit to the file applies to the next batch, not to the run in flight.
 */
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { test } from 'node:test'
import { BatchStore, openBatch } from '../src/batch.ts'
import { OntoshipError } from '../src/errors.ts'
import { LayoutsLoader } from '../src/loader.ts'
import { EXAMPLE, tempDir, validLayouts, writeLayouts } from './helpers.ts'

function loader(dir: string): LayoutsLoader {
  return new LayoutsLoader({ dataDir: dir, examplePath: EXAMPLE })
}

function switchActive(document: Record<string, unknown>, name: string): void {
  for (const layout of document.layouts as Array<Record<string, unknown>>) {
    layout.active = layout.name === name
  }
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

test('an edit applies to the next batch, never to the pinned one', (t) => {
  const dir = tempDir(t)
  const subject = loader(dir)
  const first = subject.load()
  assert.equal(first.ok, true)
  const batchOne = openBatch(first, 1, new Date('2026-12-10T08:00:00+08:00'))

  const document = validLayouts()
  switchActive(document, 'other')
  writeLayouts(dir, document)
  const reloaded = subject.refresh()
  assert.equal(reloaded.ok, true)

  assert.equal(batchOne.layout, 'fresh')
  assert.equal(batchOne.state.ok && batchOne.state.layouts.layouts.find(layout => layout.active)?.name, 'fresh')

  const batchTwo = openBatch(reloaded, 2, new Date('2026-12-10T08:01:00+08:00'))
  assert.equal(batchTwo.layout, 'other')
  assert.equal(batchTwo.hash, reloaded.ok ? reloaded.hash : '')
  assert.notEqual(batchTwo.hash, batchOne.hash)
})

test('the store keeps a session batch until the turn closes it', (t) => {
  const dir = tempDir(t)
  const subject = loader(dir)
  const first = subject.load()
  assert.equal(first.ok, true)
  const store = new BatchStore()
  const pinned = store.open('session-1', first, new Date('2026-12-10T08:00:00+08:00'))

  const document = validLayouts()
  switchActive(document, 'other')
  writeLayouts(dir, document)
  const reloaded = subject.refresh()
  assert.equal(reloaded.ok, true)

  assert.equal(store.getOrOpen('session-1', reloaded, new Date()).id, pinned.id)
  assert.equal(store.get('session-1')?.layout, 'fresh')
  store.close('session-1')
  assert.equal(store.getOrOpen('session-1', reloaded, new Date()).layout, 'other')
  assert.equal(store.get('session-2'), undefined)
})

test('a broken file cannot open a batch', () => {
  assert.throws(
    () => openBatch(
      { ok: false, path: 'memory://broken', error: new OntoshipError('LAYOUTS_INVALID', 'broken') },
      1,
      new Date(),
    ),
    /broken/,
  )
})