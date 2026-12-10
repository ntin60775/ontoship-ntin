/**
 * К2.2 (Г4): the first start seeds `layouts.yaml` from the shipped example and
 * records it in the journal; broken YAML, zero active layouts and two active
 * layouts refuse loudly; an external edit is picked up by the file watcher.
 */
import assert from 'node:assert/strict'
import { existsSync, readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { test } from 'node:test'
import { LayoutsLoader } from '../src/loader.ts'
import { EXAMPLE, tempDir, validLayouts, waitFor, writeLayouts } from './helpers.ts'

function loader(dir: string): LayoutsLoader {
  return new LayoutsLoader({ dataDir: dir, examplePath: EXAMPLE })
}

test('the first start seeds layouts.yaml from the example and journals it', (t) => {
  const dir = tempDir(t)
  const subject = loader(dir)
  const state = subject.load()
  assert.equal(state.ok, true)
  assert.equal(existsSync(join(dir, 'layouts.yaml')), true)
  assert.equal(
    readFileSync(join(dir, 'layouts.yaml'), 'utf8'),
    readFileSync(EXAMPLE, 'utf8'),
  )
  const lines = readFileSync(join(dir, 'routes.log'), 'utf8').trim().split('\n')
  assert.equal(lines.length, 1)
  const record = JSON.parse(lines[0]!) as Record<string, unknown>
  assert.equal(record.event, 'layouts_seeded')
  assert.equal(record.path, join(dir, 'layouts.yaml'))
  assert.equal(record.source, EXAMPLE)
})

test('a second load does not seed again or add a journal line', (t) => {
  const dir = tempDir(t)
  const first = loader(dir)
  first.load()
  const second = loader(dir)
  const state = second.load()
  assert.equal(state.ok, true)
  const lines = readFileSync(join(dir, 'routes.log'), 'utf8').trim().split('\n')
  assert.equal(lines.length, 1)
})

test('broken YAML is a loud refusal', (t) => {
  const dir = tempDir(t)
  writeFileSync(join(dir, 'layouts.yaml'), 'routes: [\n', 'utf8')
  const state = loader(dir).load()
  assert.equal(state.ok, false)
  assert.equal(state.ok === false && state.error.code, 'LAYOUTS_YAML')
  assert.match(state.ok === false ? state.error.message : '', /not valid YAML/)
})

test('zero active layouts is a loud refusal', (t) => {
  const dir = tempDir(t)
  const document = validLayouts()
  ;(document.layouts as Array<Record<string, unknown>>)[0]!.active = false
  writeLayouts(dir, document)
  const state = loader(dir).load()
  assert.equal(state.ok, false)
  assert.match(state.ok === false ? state.error.message : '', /exactly one layout must be active, found 0/)
})

test('two active layouts is a loud refusal', (t) => {
  const dir = tempDir(t)
  const document = validLayouts()
  ;(document.layouts as Array<Record<string, unknown>>)[1]!.active = true
  writeLayouts(dir, document)
  const state = loader(dir).load()
  assert.equal(state.ok, false)
  assert.match(state.ok === false ? state.error.message : '', /exactly one layout must be active, found 2/)
})

test('a disappeared file is refused instead of silently re-seeded', (t) => {
  const dir = tempDir(t)
  const subject = loader(dir)
  subject.load()
  const missing = new LayoutsLoader({ dataDir: join(dir, 'gone'), examplePath: EXAMPLE })
  const state = missing.refresh()
  assert.equal(state.ok, false)
  assert.equal(state.ok === false && state.error.code, 'LAYOUTS_MISSING')
})

test('an external edit is picked up by the watcher', async (t) => {
  const dir = tempDir(t)
  const subject = loader(dir)
  const seeded = subject.load()
  assert.equal(seeded.ok, true)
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
  const subject = loader(dir)
  subject.load()
  const states: Array<{ ok: boolean; code?: string }> = []
  const stop = subject.watch((state) => {
    states.push(state.ok ? { ok: true } : { ok: false, code: state.error.code })
  })
  t.after(stop)
  writeFileSync(join(dir, 'layouts.yaml'), 'layouts:\n', 'utf8')
  await waitFor(() => states.some(state => state.ok === false))
  const failure = states.find(state => state.ok === false)
  assert.equal(failure?.code, 'LAYOUTS_INVALID')
})