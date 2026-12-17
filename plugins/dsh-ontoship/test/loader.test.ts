/**
 * spec: docs/plans/layouts-panel-creation.md#Г2 — absent live file — calm "not
 * configured" state, no seed and no journal line; broken YAML, zero active
 * layouts and two active layouts refuse loudly; an external edit is picked up.
 */
import assert from 'node:assert/strict'
import { existsSync, unlinkSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { test } from 'node:test'
import { LayoutsLoader } from '../src/loader.ts'
import type { LayoutsState } from '../src/types.ts'
import { seedFixture, tempDir, validLayouts, waitFor, writeLayouts } from './helpers.ts'

function loader(dir: string): LayoutsLoader {
  return new LayoutsLoader({ dataDir: dir })
}

test('a missing live file is the calm not-configured state: no file and no journal line', (t) => {
  const dir = tempDir(t)
  const subject = loader(dir)
  const state = subject.load()
  assert.equal(state.ok, false)
  assert.equal(state.ok === false && state.configured, false)
  assert.equal(state.path, join(dir, 'layouts.yaml'))
  assert.equal(existsSync(join(dir, 'layouts.yaml')), false)
  assert.equal(existsSync(join(dir, 'routes.log')), false)

  const again = subject.refresh()
  assert.equal(again.ok, false)
  assert.equal(again.ok === false && again.configured, false)
  assert.equal(existsSync(join(dir, 'layouts.yaml')), false)
})

test('the live file is read when it exists', (t) => {
  const dir = tempDir(t)
  seedFixture(dir)
  const state = loader(dir).load()
  assert.equal(state.ok, true)
})

test('broken YAML is a loud refusal', (t) => {
  const dir = tempDir(t)
  writeFileSync(join(dir, 'layouts.yaml'), 'routes: [\n', 'utf8')
  const state = loader(dir).load()
  assert.equal(state.ok, false)
  assert.equal(state.ok === false && state.configured, true)
  assert.equal(state.ok === false && state.configured && state.error.code, 'LAYOUTS_YAML')
  assert.match(state.ok === false && state.configured ? state.error.message : '', /not valid YAML/)
})

test('zero active layouts is a loud refusal', (t) => {
  const dir = tempDir(t)
  const document = validLayouts()
  ;(document.layouts as Array<Record<string, unknown>>)[0]!.active = false
  writeLayouts(dir, document)
  const state = loader(dir).load()
  assert.equal(state.ok, false)
  assert.equal(state.ok === false && state.configured, true)
  assert.match(state.ok === false && state.configured ? state.error.message : '', /exactly one layout must be active, found 0/)
})

test('two active layouts is a loud refusal', (t) => {
  const dir = tempDir(t)
  const document = validLayouts()
  ;(document.layouts as Array<Record<string, unknown>>)[1]!.active = true
  writeLayouts(dir, document)
  const state = loader(dir).load()
  assert.equal(state.ok, false)
  assert.equal(state.ok === false && state.configured, true)
  assert.match(state.ok === false && state.configured ? state.error.message : '', /exactly one layout must be active, found 2/)
})

test('a deleted file returns to not configured and is not re-created', async (t) => {
  const dir = tempDir(t)
  seedFixture(dir)
  const subject = loader(dir)
  assert.equal(subject.load().ok, true)

  const states: LayoutsState[] = []
  const stop = subject.watch((state) => {
    states.push(state)
  })
  t.after(stop)

  unlinkSync(join(dir, 'layouts.yaml'))
  await waitFor(() => states.some(state => !state.ok && !state.configured))
  assert.equal(existsSync(join(dir, 'layouts.yaml')), false)
  assert.equal(subject.requireState().ok, false)
  assert.equal(existsSync(join(dir, 'routes.log')), false)
})

test('an external edit is picked up by the watcher', async (t) => {
  const dir = tempDir(t)
  seedFixture(dir)
  const subject = loader(dir)
  const loadedState = subject.load()
  assert.equal(loadedState.ok, true)
  const changes: string[] = []
  const stop = subject.watch((state) => {
    if (state.ok) {
      changes.push(state.layouts.layouts.find(layout => layout.active)?.name ?? 'none')
    }
  })
  t.after(stop)
  const document = validLayouts()
  ;(document.layouts as Array<Record<string, unknown>>)[0]!.active = false
  ;(document.layouts as Array<Record<string, unknown>>)[1]!.active = true
  writeLayouts(dir, document)
  await waitFor(() => changes.includes('other'))
  assert.equal(changes.at(-1), 'other')
})

test('an edit that breaks the file leaves the loader in a loud failure state', async (t) => {
  const dir = tempDir(t)
  seedFixture(dir)
  const subject = loader(dir)
  subject.load()
  const states: Array<{ ok: boolean; code?: string }> = []
  const stop = subject.watch((state) => {
    states.push(state.ok ? { ok: true } : { ok: false, code: state.configured ? state.error.code : 'NOT_CONFIGURED' })
  })
  t.after(stop)
  writeFileSync(join(dir, 'layouts.yaml'), 'layouts:\n', 'utf8')
  await waitFor(() => states.some(state => state.ok === false))
  const failure = states.find(state => state.ok === false)
  assert.equal(failure?.code, 'LAYOUTS_INVALID')
})
