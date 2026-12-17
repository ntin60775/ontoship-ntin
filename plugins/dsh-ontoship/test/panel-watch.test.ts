/**
 * spec: docs/plans/layouts-panel-creation.md#Г2 — observation picks a created file up
 * К3.3 (Г6): an external edit to `layouts.yaml` reaches the panel read model
 * through the loader's file observation, and a broken external edit surfaces
 * as a refusal instead of the previous document. The peak row is data from the
 * document translated into the deployment's local belt.
 */
import assert from 'node:assert/strict'
import { writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { test } from 'node:test'
import { LayoutsLoader } from '../src/loader.ts'
import { panelSnapshot, peakWindowsText } from '../src/panel.ts'
import type { LayoutsState } from '../src/types.ts'
import type { PeakWindow } from '../src/types.ts'
import { documentOf, writeLayouts } from '../src/writer.ts'
import { seedFixture, tempDir, validLayouts, waitFor, writeLayouts as writeDocument } from './helpers.ts'

const NOW = new Date('2026-12-10T10:00:00+02:00')

function loaded(t: { after(callback: () => void): void }): { dir: string; loader: LayoutsLoader; state: LayoutsState } {
  const dir = tempDir(t)
  seedFixture(dir)
  const loader = new LayoutsLoader({ dataDir: dir })
  const state = loader.load()
  assert.equal(state.ok, true)
  return { dir, loader, state }
}

test('an external edit is picked up by the watcher and appears in the panel snapshot', async (t) => {
  const { dir, loader, state } = loaded(t)
  const seen: Array<{ layout: string; route: string | null; hash: string }> = []
  const stop = loader.watch((next) => {
    if (!next.ok) return
    const snapshot = panelSnapshot(next, 'test', NOW)
    const active = snapshot.document.layouts.find(layout => layout.active)
    seen.push({
      layout: snapshot.layout,
      route: active?.roles['reviewer-code'] ?? null,
      hash: snapshot.hash,
    })
  })
  t.after(stop)

  const external = JSON.parse(JSON.stringify(documentOf(state))) as {
    layouts: Array<{ name: string; active: boolean; roles: Record<string, string | null> }>
  }
  for (const layout of external.layouts) layout.active = layout.name === 'crisis'
  const other = external.layouts.find(layout => layout.name === 'crisis')
  assert.ok(other !== undefined)
  other.roles['reviewer-code'] = 'qmax'
  writeDocument(dir, external as unknown as Record<string, unknown>)

  await waitFor(() => seen.some(entry => entry.layout === 'crisis' && entry.route === 'qmax'))
  const latest = seen.at(-1)
  assert.equal(latest?.layout, 'crisis')
  assert.equal(latest?.route, 'qmax')
  assert.notEqual(latest?.hash, state.hash)
})

test('a broken external edit is a loud refusal, not the previous document', async (t) => {
  const { dir, loader } = loaded(t)
  const failures: string[] = []
  const stop = loader.watch((next) => {
    if (!next.ok) failures.push(next.error.code)
  })
  t.after(stop)

  writeFileSync(join(dir, 'layouts.yaml'), 'layouts:\n', 'utf8')
  await waitFor(() => failures.includes('LAYOUTS_INVALID'))

  const document = validLayouts()
  writeDocument(dir, document)
  await waitFor(() => loader.state?.ok === true)
  assert.equal(loader.state?.ok, true)
})

test('the panel peak row translates the document windows into the local belt', () => {
  const windows = (validLayouts().peak_windows as PeakWindow[]).slice(0, 2)
  assert.equal(
    peakWindowsText(windows, NOW, 'Europe/Kaliningrad'),
    'Пн–Пт 03:00–06:00, 08:00–12:00 · Europe/Kaliningrad',
  )
})

test('a panel write is re-read through the same observation point', async (t) => {
  const { loader, state } = loaded(t)
  const hashes: string[] = []
  const stop = loader.watch((next) => {
    if (next.ok) hashes.push(next.hash)
  })
  t.after(stop)

  const document = documentOf(state) as unknown as {
    layouts: Array<{ name: string; roles: Record<string, string | null> }>
  }
  const fresh = document.layouts.find(layout => layout.name === 'fresh')
  assert.ok(fresh !== undefined)
  fresh.roles['reviewer-kb'] = 'qmax'
  const written = writeLayouts(loader, document, state.hash)

  await waitFor(() => hashes.includes(written.hash))
  assert.equal(panelSnapshot(loader.requireState(), 'test', NOW).document.layouts
    .find(layout => layout.name === 'fresh')?.roles['reviewer-kb'], 'qmax')
})