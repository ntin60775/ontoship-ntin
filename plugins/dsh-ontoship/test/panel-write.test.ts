/**
spec: docs/plans/layouts-panel-creation.md#Г2 — missing file is not configured, no seed
spec: docs/plans/layouts-panel-creation.md#Г3 — the panel creates the first layouts file atomically
spec: docs/plans/delegation-roles.md#Г2 — the role set is identical in every layout of the file
*/

/**
 * К2.2 (Г2): the panel's read model refuses a file whose layouts carry
 * different role sets, names the layout and the role, and does not present the
 * broken document as open; a manual fix reopens it. The write path of the
 * earlier unit stays guarded: it validates with the plugin schema, stages a
 * complete temporary file and renames it over `layouts.yaml`, so a refused or
 * failed write never leaves half a document and an edit during an open batch
 * does not touch the batch that `spawn_role` pinned.
 */
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { existsSync, fsyncSync, readFileSync, readdirSync, statSync, unlinkSync, utimesSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { test } from 'node:test'
import { parse, stringify } from 'yaml'
import { BatchStore } from '../src/batch.ts'
import { OntoshipError } from '../src/errors.ts'
import { apply } from '../src/host.ts'
import { LayoutsLoader } from '../src/loader.ts'
import { panelSnapshot } from '../src/panel.ts'
import { PANEL_READ, PANEL_WRITE } from '../src/protocol.ts'
import { resolveRole } from '../src/resolve.ts'
import { activeLayout, validateLayouts } from '../src/schema.ts'
import type { LayoutsState } from '../src/types.ts'
import { addLayout, removeLayout, renameLayout, type EditableLayoutRow } from '../src/layout-edit.ts'
import {
  addRoute,
  removeRoute,
  renameRoute,
  routeEditProblem,
  routeEditsProblem,
  type RoutedDocument,
} from '../src/route-edit.ts'
import {
  LAYOUTS_LOCK_STALE_MS,
  documentOf,
  layoutsLockPath,
  serializeLayouts,
  writeLayouts,
} from '../src/writer.ts'
import { FIXTURE, seedFixture, tempDir, validLayouts, waitFor, writeLayouts as writeDocument } from './helpers.ts'

function loaderIn(t: { after(callback: () => void): void }): { dir: string; loader: LayoutsLoader; state: LayoutsState } {
  const dir = tempDir(t)
  seedFixture(dir)
  const loader = new LayoutsLoader({ dataDir: dir })
  const state = loader.load()
  assert.equal(state.ok, true)
  return { dir, loader, state }
}

function mutableDocument(state: LayoutsState): ReturnType<typeof documentOf> {
  return JSON.parse(JSON.stringify(documentOf(state))) as ReturnType<typeof documentOf>
}

function sha256(text: string): string {
  return createHash('sha256').update(text, 'utf8').digest('hex')
}

function stagingFiles(dir: string): string[] {
  return readdirSync(dir).filter(file => file.endsWith('.tmp'))
}

test('a panel write replaces the whole file through a sibling temporary file', (t) => {
  const { dir, loader, state } = loaderIn(t)
  const target = join(dir, 'layouts.yaml')
  const before = readFileSync(target, 'utf8')
  const inodeBefore = statSync(target).ino

  const document = mutableDocument(state)
  const fresh = document.layouts.find(layout => layout.name === 'fresh')
  assert.ok(fresh !== undefined)
  fresh.roles['reviewer-code'] = 'qmax'
  const q38 = document.routes.find(route => route.name === 'q38')
  assert.ok(q38 !== undefined)
  q38.effort = 'high'

  const outcome = writeLayouts(loader, document, state.hash)
  const after = readFileSync(target, 'utf8')

  assert.notEqual(after, before)
  assert.notEqual(statSync(target).ino, inodeBefore, 'rename installs a new inode; a direct rewrite would keep it')
  assert.notEqual(outcome.hash, state.hash)
  assert.equal(outcome.hash, sha256(after))
  assert.equal(outcome.bytes, Buffer.byteLength(after, 'utf8'))
  assert.deepEqual(stagingFiles(dir), [])

  const reloaded = validateLayouts(parse(after))
  assert.equal(activeLayout(reloaded).roles['reviewer-code'], 'qmax')
  assert.equal(reloaded.routes.find(route => route.name === 'q38')?.effort, 'high')
})

test('an invalid document is refused with named violations and writes no byte', (t) => {
  const { dir, loader, state } = loaderIn(t)
  const target = join(dir, 'layouts.yaml')
  const before = readFileSync(target, 'utf8')

  const document = mutableDocument(state)
  const fresh = document.layouts.find(layout => layout.name === 'fresh')
  assert.ok(fresh !== undefined)
  fresh.pool = ['q38']

  assert.throws(
    () => writeLayouts(loader, document, state.hash),
    (error: unknown) => {
      const refusal = error as { code?: string; message?: string }
      assert.equal(refusal.code, 'LAYOUTS_INVALID')
      assert.match(refusal.message ?? '', /must list at least two routes/)
      return true
    },
  )
  assert.equal(readFileSync(target, 'utf8'), before)
  assert.deepEqual(stagingFiles(dir), [])
})

test('a failure before the rename leaves the original file and removes the staging file', (t) => {
  const { dir, loader, state } = loaderIn(t)
  const target = join(dir, 'layouts.yaml')
  const before = readFileSync(target, 'utf8')

  const document = mutableDocument(state)
  const fresh = document.layouts.find(layout => layout.name === 'fresh')
  assert.ok(fresh !== undefined)
  fresh.roles['reviewer-kb'] = 'qmax'

  assert.throws(
    () => writeLayouts(loader, document, state.hash, {
      beforeRename() {
        throw new Error('simulated failure before rename')
      },
    }),
    /simulated failure before rename/,
  )
  assert.equal(readFileSync(target, 'utf8'), before)
  assert.deepEqual(stagingFiles(dir), [])
})

test('a stale expected hash is refused instead of overwriting an external edit', (t) => {
  const { dir, loader, state } = loaderIn(t)
  const target = join(dir, 'layouts.yaml')

  const external = mutableDocument(state)
  for (const layout of external.layouts) layout.active = layout.name === 'other'
  writeDocument(dir, external)
  const externalText = readFileSync(target, 'utf8')

  const document = mutableDocument(state)
  const fresh = document.layouts.find(layout => layout.name === 'fresh')
  assert.ok(fresh !== undefined)
  fresh.roles['reviewer-code'] = 'qmax'

  assert.throws(
    () => writeLayouts(loader, document, state.hash),
    (error: unknown) => {
      const refusal = error as { code?: string }
      assert.equal(refusal.code, 'LAYOUTS_CONFLICT')
      return true
    },
  )
  assert.equal(readFileSync(target, 'utf8'), externalText)
  assert.deepEqual(stagingFiles(dir), [])
})

test('an external edit between validation and rename is refused, not clobbered', (t) => {
  const { dir, loader, state } = loaderIn(t)
  const target = join(dir, 'layouts.yaml')

  const document = mutableDocument(state)
  const fresh = document.layouts.find(layout => layout.name === 'fresh')
  assert.ok(fresh !== undefined)
  fresh.roles['reviewer-code'] = 'qmax'

  const external = mutableDocument(state)
  for (const layout of external.layouts) layout.active = layout.name === 'other'
  const externalText = serializeLayouts(validateLayouts(external))

  assert.throws(
    () => writeLayouts(loader, document, state.hash, {
      beforeRename() {
        writeFileSync(target, externalText, 'utf8')
      },
    }),
    (error: unknown) => {
      const refusal = error as { code?: string }
      assert.equal(refusal.code, 'LAYOUTS_CONFLICT')
      return true
    },
  )
  assert.equal(readFileSync(target, 'utf8'), externalText)
  assert.deepEqual(stagingFiles(dir), [])
})

test('a panel write during an open batch does not change the pinned batch', async (t) => {
  const { loader, state } = loaderIn(t)
  const batches = new BatchStore()
  const batch = batches.open('session-a', state, new Date('2026-12-10T00:00:00+02:00'))

  const document = mutableDocument(state)
  const fresh = document.layouts.find(layout => layout.name === 'fresh')
  assert.ok(fresh !== undefined)
  fresh.roles['reviewer-code'] = 'qmax'
  const written = writeLayouts(loader, document, state.hash)

  assert.equal(batch.hash, state.hash)
  assert.equal(batch.layout, 'fresh')
  assert.equal(activeLayout(batch.state.layouts).roles['reviewer-code'], 'cash')
  assert.equal(activeLayout(written.state.layouts).roles['reviewer-code'], 'qmax')

  const now = new Date('2026-12-10T00:00:00+02:00')
  const isAlive = async (): Promise<boolean> => true
  const pinned = await resolveRole({ state: batch.state, role: 'reviewer-code', now, isAlive })
  assert.equal(pinned.baseRoute.name, 'cash')

  const next = batches.open('session-b', loader.requireState(), now)
  const applied = await resolveRole({ state: next.state, role: 'reviewer-code', now, isAlive })
  assert.equal(applied.baseRoute.name, 'qmax')
  assert.notEqual(next.hash, batch.hash)
})

test('a panel write round-trips every field of the validated document', (t) => {
  const { loader, state } = loaderIn(t)
  const text = serializeLayouts(state.layouts)
  const roundTripped = validateLayouts(parse(text))
  assert.deepEqual(roundTripped, state.layouts)
  assert.equal(readFileSync(loader.layoutsPath, 'utf8'), readFileSync(FIXTURE, 'utf8'))
})
interface RpcOutcome {
  readonly ok: boolean
  readonly value?: unknown
  readonly error?: { readonly code: string; readonly message: string; readonly details: Record<string, unknown> }
}

interface FakeHost {
  call(endpoint: string, payload: unknown, principal?: string): Promise<RpcOutcome>
  close(): void
}

/** Mount the real Host adapter over a temporary data directory and a fake connection. */
function fakeHost(dir: string): FakeHost {
  let handler: ((endpoint: string, payload: unknown, signal: AbortSignal, peer: { principal: { kind: string } }) => Promise<RpcOutcome>) | undefined
  const disposers: Array<() => void> = []
  const ctx = {
    tools: { register: () => () => undefined },
    subagents: { startActivation: async () => ({ childId: 'child', name: 'child' }) },
    get(service: string) {
      if (service === 'profileContext') return { name: 'test' }
      if (service === 'connection') {
        return {
          rpc: {
            handle(_channel: string, callback: typeof handler) {
              handler = callback
              return async () => undefined
            },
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
    async call(endpoint, payload, principal = 'owner') {
      if (handler === undefined) throw new Error('the panel channel was not registered')
      return handler(endpoint, payload, new AbortController().signal, { principal: { kind: principal } })
    },
    close() {
      for (const dispose of disposers) dispose()
    },
  }
}

test('the host channel reads, validates, writes and refuses on its own terms', async (t) => {
  const dir = tempDir(t)
  seedFixture(dir)
  const host = fakeHost(dir)
  t.after(() => host.close())
  const target = join(dir, 'layouts.yaml')

  const read = await host.call(PANEL_READ, {})
  assert.equal(read.ok, true)
  const snapshot = read.value as { hash: string; layout: string; document: { layouts: Array<{ name: string; roles: Record<string, string | null> }> } }
  assert.equal(snapshot.layout, 'fresh')

  const document = JSON.parse(JSON.stringify(snapshot.document)) as typeof snapshot.document
  const fresh = document.layouts.find(layout => layout.name === 'fresh')
  assert.ok(fresh !== undefined)
  fresh.roles['reviewer-code'] = 'qmax'
  const written = await host.call(PANEL_WRITE, { document, expectedHash: snapshot.hash })
  assert.equal(written.ok, true, written.error?.message)
  const after = written.value as { hash: string; document: typeof snapshot.document }
  assert.notEqual(after.hash, snapshot.hash)
  assert.equal(after.document.layouts.find(layout => layout.name === 'fresh')?.roles['reviewer-code'], 'qmax')

  const before = readFileSync(target, 'utf8')
  const refused = await host.call(PANEL_WRITE, {
    document: { ...document, layouts: [] },
    expectedHash: after.hash,
  })
  assert.equal(refused.ok, false)
  assert.equal(refused.error?.code, 'LAYOUTS_INVALID')
  const problems = refused.error?.details.problems as string[]
  assert.ok(problems.includes('Раскладки: нужна хотя бы одна раскладка.'), `problems: ${problems.join(' | ')}`)
  assert.match(refused.error?.message ?? '', /layouts: must be a non-empty list/)
  assert.equal(readFileSync(target, 'utf8'), before)

  const forbidden = await host.call(PANEL_READ, {}, 'viewer')
  assert.equal(forbidden.ok, false)
  assert.equal(forbidden.error?.code, 'PANEL_FORBIDDEN')
})

test('a broken file reaches the panel as plain sentences, not a runtime dump', async (t) => {
  const dir = tempDir(t)
  const document = validLayouts()
  ;(document.layouts as Array<Record<string, unknown>>)[0]!.pool = ['q38']
  writeFileSync(join(dir, 'layouts.yaml'), stringify(document), 'utf8')
  const host = fakeHost(dir)
  t.after(() => host.close())

  const read = await host.call(PANEL_READ, {})
  assert.equal(read.ok, false)
  assert.equal(read.error?.code, 'LAYOUTS_INVALID')
  const problems = read.error?.details.problems as string[]
  assert.ok(
    problems.includes('Раскладка «fresh», пул консилиума: нужно минимум два маршрута разных семейств — сейчас в пуле 1.'),
    `problems: ${problems.join(' | ')}`,
  )
  // The machine wording stays for the journal and the collapsed details.
  assert.match(read.error?.message ?? '', /layouts\[0\]\.pool: must list at least two routes/)
})

test('a file whose layouts differ in role sets is refused, then fixed by hand and read again', async (t) => {
  const dir = tempDir(t)
  const target = join(dir, 'layouts.yaml')
  const broken = parse(readFileSync(FIXTURE, 'utf8')) as {
    layouts: Array<{ name: string; roles: Record<string, string | null> }>
  }
  const other = broken.layouts.find(layout => layout.name === 'other')
  assert.ok(other !== undefined)
  delete other.roles.curator
  writeFileSync(target, stringify(broken), 'utf8')

  const host = fakeHost(dir)
  t.after(() => host.close())

  const read = await host.call(PANEL_READ, {})
  assert.equal(read.ok, false)
  assert.equal(read.error?.code, 'LAYOUTS_INVALID')
  const problems = read.error?.details.problems as string[]
  assert.ok(
    problems.includes('Раскладка «other»: нет роли «curator» — набор ролей должен совпадать во всех раскладках файла.'),
    `problems: ${problems.join(' | ')}`,
  )
  assert.match(read.error?.message ?? '', /layouts\.other\.roles: missing role "curator"/)

  // The snapshot refuses instead of presenting the broken document as open.
  const loader = new LayoutsLoader({ dataDir: dir })
  assert.equal(loader.load().ok, false)
  assert.throws(
    () => panelSnapshot(loader.requireState(), 'test'),
    (error: unknown) => {
      assert.ok(error instanceof OntoshipError)
      assert.equal(error.code, 'LAYOUTS_INVALID')
      assert.match(error.message, /layouts\.other\.roles: missing role "curator"/)
      return true
    },
  )

  // A manual fix of the file is picked up by the observer and the panel opens.
  const observed: string[] = []
  const stop = loader.watch((state) => {
    if (state.ok) observed.push(state.layouts.layouts.map(layout => layout.name).join(','))
  })
  t.after(stop)
  other.roles.curator = 'q38'
  writeFileSync(target, stringify(broken), 'utf8')
  await waitFor(() => observed.includes('fresh,other'))

  let fixed = await host.call(PANEL_READ, {})
  const deadline = Date.now() + 3000
  while (!fixed.ok && Date.now() < deadline) {
    await new Promise(resolve => setTimeout(resolve, 20))
    fixed = await host.call(PANEL_READ, {})
  }
  assert.equal(fixed.ok, true, fixed.error?.message)
  const snapshot = fixed.value as {
    layout: string
    document: { layouts: Array<{ name: string; roles: Record<string, string | null> }> }
  }
  assert.equal(snapshot.layout, 'fresh')
  const fixedOther = snapshot.document.layouts.find(layout => layout.name === 'other')
  assert.equal(fixedOther?.roles.curator, 'q38')
  // The fixture carries these roles in every layout; compare with the
  // literal, not with another layout's output.
  const fixtureRoles = [
    'chairman', 'critic', 'curator', 'reviewer-code', 'reviewer-kb',
    'reviewer-spec', 'reviewer-tests',
  ]
  for (const layout of snapshot.document.layouts) {
    assert.deepEqual(Object.keys(layout.roles).sort(), fixtureRoles, `layout ${layout.name} must carry the fixture's roles`)
  }
})

/**
 * A layouts file whose comments sit at the top, inside a route entry and inside
 * a layout's role table. The write path is expected to keep all of them.
 */
function commentedLayouts(): string {
  return `# Раскладки Онтошип: файл с комментариями оператора\n${readFileSync(FIXTURE, 'utf8')
    .replace('routes:\n  - name: q38', 'routes:\n  # первый маршрут — дешёвый flash\n  - name: q38')
    .replace('    provider: qwen-token-plan\n', '    provider: qwen-token-plan  # провайдер q38\n')
    .replace('      chairman: glm-high\n', '      # председатель ниже\n      chairman: glm-high  # председатель\n')}`
}

function commentedLoader(t: { after(callback: () => void): void }): { dir: string; loader: LayoutsLoader; state: LayoutsState; text: string } {
  const dir = tempDir(t)
  const text = commentedLayouts()
  writeFileSync(join(dir, 'layouts.yaml'), text, 'utf8')
  const loader = new LayoutsLoader({ dataDir: dir })
  const state = loader.load()
  assert.equal(state.ok, true)
  return { dir, loader, state, text }
}

test('a write keeps top, route and layout comments and only edits the changed values', (t) => {
  const { loader, state } = commentedLoader(t)
  const target = loader.layoutsPath

  // A semantically unchanged document is not rewritten at all.
  const unchanged = writeLayouts(loader, mutableDocument(state), state.hash)
  assert.equal(readFileSync(target, 'utf8'), commentedLayouts())
  assert.equal(unchanged.hash, state.hash)

  const document = mutableDocument(state)
  const q38 = document.routes.find(route => route.name === 'q38')
  assert.ok(q38 !== undefined)
  q38.effort = 'high'
  const fresh = document.layouts.find(layout => layout.name === 'fresh')
  assert.ok(fresh !== undefined)
  fresh.roles['chairman'] = 'glm-high'

  const outcome = writeLayouts(loader, document, state.hash)
  const after = readFileSync(target, 'utf8')

  for (const comment of [
    '# Раскладки Онтошип: файл с комментариями оператора',
    '# первый маршрут — дешёвый flash',
    'provider: qwen-token-plan  # провайдер q38',
    '# председатель ниже',
    'chairman: glm-high  # председатель',
  ]) {
    assert.ok(after.includes(comment), `comment lost: ${comment}`)
  }
  // Untouched lines keep their exact text.
  for (const line of [
    '    model: qwen3.8-flash',
    '    family: qwen3.8-flash',
    '    pool: [q38, glm-high, qmax]',
    '      reviewer-spec: qmax',
  ]) {
    assert.ok(after.includes(line), `untouched line changed: ${line}`)
  }
  assert.ok(after.includes('    effort: high'))
  assert.ok(!after.includes('    model: qwen3.8-flash\n    effort: xhigh'))
  assert.ok(after.includes('      chairman: glm-high  # председатель'))
  assert.equal(outcome.hash, sha256(after))
  assert.equal(existsSync(layoutsLockPath(target)), false)

  const reloaded = validateLayouts(parse(after))
  assert.equal(reloaded.routes.find(route => route.name === 'q38')?.effort, 'high')
  assert.equal(activeLayout(reloaded).roles['chairman'], 'glm-high')
})

test('a layout purpose is written into the file and dropped when cleared', (t) => {
  const { loader, state } = loaderIn(t)
  const target = loader.layoutsPath

  const document = mutableDocument(state)
  const fresh = document.layouts.find(layout => layout.name === 'fresh')
  assert.ok(fresh !== undefined)
  fresh.purpose = 'обычная работа, когда кредиты не жмут'
  writeLayouts(loader, document, state.hash)

  const after = readFileSync(target, 'utf8')
  assert.ok(after.includes('purpose: обычная работа, когда кредиты не жмут'))
  assert.equal(validateLayouts(parse(after)).layouts[0]!.purpose, 'обычная работа, когда кредиты не жмут')

  const refreshed = loader.refresh()
  assert.equal(refreshed.ok, true)
  const cleared = mutableDocument(refreshed)
  const clearedFresh = cleared.layouts.find(layout => layout.name === 'fresh')
  assert.ok(clearedFresh !== undefined)
  delete clearedFresh.purpose
  writeLayouts(loader, cleared, refreshed.hash)

  const final = readFileSync(target, 'utf8')
  assert.ok(!final.includes('purpose:'))
})

test('family is a required route field and the pool check sees its new value', (t) => {
  const { loader, state } = loaderIn(t)
  const target = loader.layoutsPath
  const before = readFileSync(target, 'utf8')

  const current = {
    provider: 'qwen-token-plan',
    model: 'qwen3.8-flash',
    effort: 'xhigh',
    family: 'qwen3.8-flash',
  }
  // The panel refuses to save a provider/model change with an untouched family.
  assert.match(
    routeEditProblem(current, { ...current, model: 'qwen3.9-flash' }, false) ?? '',
    /требует указать семейство/,
  )
  assert.equal(routeEditProblem(current, { ...current, model: 'qwen3.9-flash', family: 'qwen3.9-flash' }, true), undefined)
  assert.equal(routeEditProblem(current, { ...current, effort: 'low' }, false), undefined)

  // The same rule runs over the whole draft on Save, naming the route. A family
  // field the operator edited counts as stated even when the value is unchanged.
  const untouched = new Set<string>()
  assert.deepEqual(
    routeEditsProblem(
      [{ name: 'q38', ...current }],
      [{ name: 'q38', ...current, model: 'qwen3.9-flash' }],
      untouched,
      new Map(),
    ),
    ['маршрут «q38»: смена провайдера или модели требует указать семейство: оно не выводится из идентификатора модели'],
  )
  assert.deepEqual(
    routeEditsProblem(
      [{ name: 'q38', ...current }],
      [{ name: 'q38', ...current, model: 'qwen3.9-flash' }],
      new Set(['q38']),
      new Map(),
    ),
    [],
  )
  assert.deepEqual(
    routeEditsProblem(
      [{ name: 'q38', ...current }],
      [{ name: 'q38', ...current, effort: 'low' }],
      untouched,
      new Map(),
    ),
    [],
  )
  assert.deepEqual(
    routeEditsProblem(
      [{ name: 'q38', ...current }],
      [{ name: 'q38', ...current, model: ' ' }],
      untouched,
      new Map(),
    ),
    ['маршрут «q38»: заполните поля маршрута: «Модель»'],
  )

  // A document that changes the provider but drops the family is refused.
  const dropped = mutableDocument(state)
  const cash = dropped.routes.find(route => route.name === 'cash')
  assert.ok(cash !== undefined)
  cash.provider = 'qwen-token-plan-deepseek'
  delete (cash as { family?: string }).family
  assert.throws(
    () => writeLayouts(loader, dropped, state.hash),
    (error: unknown) => {
      const refusal = error as { code?: string; message?: string }
      assert.equal(refusal.code, 'LAYOUTS_INVALID')
      assert.match(refusal.message ?? '', /routes\[\d+\]\.family: must be a non-empty string/)
      return true
    },
  )
  assert.equal(readFileSync(target, 'utf8'), before)

  // The pool validation runs against the new family, not the old one.
  const collided = mutableDocument(state)
  const q38 = collided.routes.find(route => route.name === 'q38')
  assert.ok(q38 !== undefined)
  q38.provider = 'qwen-token-plan-glm'
  q38.family = 'glm-5.4'
  assert.throws(
    () => writeLayouts(loader, collided, state.hash),
    (error: unknown) => {
      const refusal = error as { code?: string; message?: string }
      assert.equal(refusal.code, 'LAYOUTS_INVALID')
      assert.match(refusal.message ?? '', /repeats family "glm-5.4"/)
      return true
    },
  )
  assert.equal(readFileSync(target, 'utf8'), before)

  // A provider and its family changed together are accepted and re-read.
  const moved = mutableDocument(state)
  const cashPlan = moved.routes.find(route => route.name === 'cash-plan')
  assert.ok(cashPlan !== undefined)
  cashPlan.provider = 'deepseek-account'
  cashPlan.family = 'deepseek-flash'
  const outcome = writeLayouts(loader, moved, state.hash)
  const reloaded = validateLayouts(parse(readFileSync(target, 'utf8')))
  assert.equal(reloaded.routes.find(route => route.name === 'cash-plan')?.provider, 'deepseek-account')
  assert.equal(reloaded.routes.find(route => route.name === 'cash-plan')?.family, 'deepseek-flash')
  assert.equal(outcome.hash, sha256(readFileSync(target, 'utf8')))
})

test('the write holds the sibling lock from the hash check to the rename', (t) => {
  const { loader, state } = loaderIn(t)
  const target = loader.layoutsPath
  const before = readFileSync(target, 'utf8')
  const lock = layoutsLockPath(target)

  const document = mutableDocument(state)
  const fresh = document.layouts.find(layout => layout.name === 'fresh')
  assert.ok(fresh !== undefined)
  fresh.roles['reviewer-code'] = 'qmax'

  let nested: string | undefined
  const outcome = writeLayouts(loader, document, state.hash, {
    beforeRename() {
      assert.equal(existsSync(lock), true, 'the lock must still exist before the rename')
      try {
        writeLayouts(loader, document, state.hash)
      } catch (error) {
        nested = (error as { code?: string }).code
      }
      assert.equal(readFileSync(target, 'utf8'), before, 'a parallel write must not touch the file')
    },
  })

  assert.equal(nested, 'LAYOUTS_LOCKED')
  assert.notEqual(outcome.hash, state.hash)
  assert.equal(existsSync(lock), false, 'the lock is released after the rename')
  assert.equal(activeLayout(validateLayouts(parse(readFileSync(target, 'utf8')))).roles['reviewer-code'], 'qmax')
})

test('a live lock refuses the write loudly and leaves the file untouched', (t) => {
  const { loader, state } = loaderIn(t)
  const target = loader.layoutsPath
  const lock = layoutsLockPath(target)
  const before = readFileSync(target, 'utf8')
  writeFileSync(lock, `${JSON.stringify({ pid: 424242, at: new Date().toISOString() })}\n`, 'utf8')

  const document = mutableDocument(state)
  const fresh = document.layouts.find(layout => layout.name === 'fresh')
  assert.ok(fresh !== undefined)
  fresh.roles['reviewer-code'] = 'qmax'

  assert.throws(
    () => writeLayouts(loader, document, state.hash),
    (error: unknown) => {
      const refusal = error as { code?: string; message?: string }
      assert.equal(refusal.code, 'LAYOUTS_LOCKED')
      assert.match(refusal.message ?? '', /being written by another process/)
      assert.match(refusal.message ?? '', /holder pid 424242/)
      assert.match(refusal.message ?? '', /older than 30s is removed automatically/)
      return true
    },
  )
  assert.equal(readFileSync(target, 'utf8'), before)
  assert.equal(existsSync(lock), true, 'a live lock is not removed by the refused writer')
  unlinkSync(lock)
})

test('a stale lock is removed by age and the write proceeds', (t) => {
  const { loader, state } = loaderIn(t)
  const target = loader.layoutsPath
  const lock = layoutsLockPath(target)
  writeFileSync(lock, `${JSON.stringify({ pid: 424242, at: new Date().toISOString() })}\n`, 'utf8')
  const stale = new Date(Date.now() - LAYOUTS_LOCK_STALE_MS - 5_000)
  utimesSync(lock, stale, stale)

  const document = mutableDocument(state)
  const fresh = document.layouts.find(layout => layout.name === 'fresh')
  assert.ok(fresh !== undefined)
  fresh.roles['reviewer-code'] = 'qmax'
  const outcome = writeLayouts(loader, document, state.hash)

  assert.notEqual(outcome.hash, state.hash)
  assert.equal(existsSync(lock), false)
  assert.equal(activeLayout(validateLayouts(parse(readFileSync(target, 'utf8')))).roles['reviewer-code'], 'qmax')
})

test('pool and peak-target edits keep the inline and top comments', (t) => {
  const dir = tempDir(t)
  const text = commentedLayouts().replace(
    '    pool: [q38, glm-high, qmax]\n',
    '    pool: [q38, glm-high, qmax]  # пул консенсуса, не менять число без нужды\n',
  )
  writeFileSync(join(dir, 'layouts.yaml'), text, 'utf8')
  const loader = new LayoutsLoader({ dataDir: dir })
  const state = loader.load()
  assert.equal(state.ok, true)

  const document = mutableDocument(state)
  const fresh = document.layouts.find(layout => layout.name === 'fresh')
  assert.ok(fresh !== undefined)
  fresh.pool.push('cash')
  const plan = document.routes.find(route => route.name === 'cash-plan')
  assert.ok(plan !== undefined)
  plan.peak = 'normal'
  delete plan.peak_target
  delete plan.peak_windows

  writeLayouts(loader, document, state.hash)
  const after = readFileSync(join(dir, 'layouts.yaml'), 'utf8')
  assert.ok(after.includes('pool: [q38, glm-high, qmax, cash]  # пул консенсуса, не менять число без нужды'))
  assert.ok(!after.includes('peak_target: cash\n'))
  assert.ok(after.startsWith('# Раскладки Онтошип: файл с комментариями оператора\n'))

  const add = mutableDocument(loader.requireState())
  const planBack = add.routes.find(route => route.name === 'cash-plan')
  assert.ok(planBack !== undefined)
  planBack.peak = 'route'
  planBack.peak_target = 'cash'
  planBack.peak_windows = ['morning', 'afternoon']
  writeLayouts(loader, add, loader.requireState().hash)
  const restored = readFileSync(join(dir, 'layouts.yaml'), 'utf8')
  assert.ok(restored.includes('peak: route\n    peak_target: cash\n'))
  assert.ok(restored.includes('# пул консенсуса, не менять число без нужды'))
  const reloaded = validateLayouts(parse(restored))
  assert.equal(reloaded.routes.find(route => route.name === 'cash-plan')?.peakTarget, 'cash')
})

test('a route added and another removed through the panel land in the file with comments', (t) => {
  const { loader, state } = commentedLoader(t)
  const document = mutableDocument(state) as unknown as RoutedDocument

  const name = addRoute(document)
  const added = document.routes.find(route => route.name === name)
  assert.ok(added !== undefined)
  added.provider = 'qwen-token-plan'
  added.model = 'qwen3.8-flash'
  added.effort = 'high'
  added.family = 'qwen3.8-flash'
  // `cash-wait` is referenced by no role, so the panel may drop it outright.
  removeRoute(document, 'cash-wait')

  writeLayouts(loader, document, state.hash)
  const after = readFileSync(loader.layoutsPath, 'utf8')

  assert.match(after, /- name: route-1/)
  assert.doesNotMatch(after, /- name: cash-wait/)
  for (const comment of [
    '# Раскладки Онтошип: файл с комментариями оператора',
    '# первый маршрут — дешёвый flash',
    'provider: qwen-token-plan', // the inline comment below travels with it
    '# провайдер q38',
    '# председатель ниже',
    'chairman: glm-high',
    '# председатель',
  ]) {
    assert.ok(after.includes(comment), `comment lost: ${comment}`)
  }
  assert.ok(!after.includes('peak_target: cash-wait'))

  const reloaded = validateLayouts(parse(after))
  assert.equal(reloaded.routes.some(route => route.name === 'route-1'), true)
  assert.equal(reloaded.routes.some(route => route.name === 'cash-wait'), false)
  assert.equal(reloaded.routes.find(route => route.name === 'cash')?.peak, 'route')
  assert.equal(reloaded.routes.find(route => route.name === 'cash')?.peakTarget, 'cash-plan')
})

test('a renamed route is still checked against its own last-read fields', () => {
  const current = {
    provider: 'qwen-token-plan',
    model: 'qwen3.8-flash',
    effort: 'xhigh',
    family: 'qwen3.8-flash',
  }
  const problems = routeEditsProblem(
    [{ name: 'q38', ...current }],
    [{ name: 'q38-new', ...current, model: 'qwen3.9-flash' }],
    new Set(),
    new Map([['q38-new', 'q38']]),
  )
  assert.deepEqual(problems, [
    'маршрут «q38-new»: смена провайдера или модели требует указать семейство: оно не выводится из идентификатора модели',
  ])
})

test('a layout added and another removed through the panel land in the file', (t) => {
  const { loader, state } = commentedLoader(t)
  const document = mutableDocument(state) as unknown as { layouts: EditableLayoutRow[] }

  const name = addLayout(document)
  assert.equal(name, 'layout-1')
  assert.equal(removeLayout(document, 'other'), true)
  assert.deepEqual(document.layouts.map(layout => layout.name), ['fresh', 'layout-1'])

  writeLayouts(loader, document, state.hash)
  const after = readFileSync(loader.layoutsPath, 'utf8')

  assert.match(after, /- name: layout-1/)
  assert.doesNotMatch(after, /- name: other/)
  for (const comment of [
    '# Раскладки Онтошип: файл с комментариями оператора',
    '# председатель ниже',
    '# председатель',
  ]) {
    assert.ok(after.includes(comment), `comment lost: ${comment}`)
  }

  const reloaded = validateLayouts(parse(after))
  assert.deepEqual(reloaded.layouts.map(layout => layout.name), ['fresh', 'layout-1'])
  assert.equal(reloaded.layouts.filter(layout => layout.active).length, 1)
  assert.equal(activeLayout(reloaded).name, 'layout-1')
  assert.deepEqual(activeLayout(reloaded).pool, reloaded.layouts[0]!.pool)
  assert.deepEqual(activeLayout(reloaded).roles, reloaded.layouts[0]!.roles)
})

test('a renamed route and layout keep the comments inside their blocks', (t) => {
  const { loader, state } = commentedLoader(t)
  const document = mutableDocument(state) as unknown as RoutedDocument & { layouts: EditableLayoutRow[] }

  assert.equal(renameRoute(document, 'q38', 'q38-new'), true)
  assert.equal(renameLayout(document, 'fresh', 'fresh-2'), true)
  writeLayouts(loader, document, state.hash)
  const after = readFileSync(loader.layoutsPath, 'utf8')

  for (const comment of ['# провайдер q38', '# председатель ниже', '# председатель']) {
    assert.ok(after.includes(comment), `comment lost on rename: ${comment}`)
  }
  const reloaded = validateLayouts(parse(after))
  assert.equal(reloaded.routes.some(route => route.name === 'q38-new'), true)
  assert.equal(reloaded.layouts.some(layout => layout.name === 'fresh-2'), true)
  assert.equal(reloaded.routes.some(route => route.name === 'q38'), false)
  assert.equal(reloaded.layouts.some(layout => layout.name === 'fresh'), false)
})

type InvalidDocument = {
  version: number
  peak_windows: Array<Record<string, unknown>>
  routes: Array<Record<string, unknown>>
  layouts: Array<Record<string, unknown>>
}

test('the save path refuses every invalid document and writes no byte', (t) => {
  const { loader, state } = loaderIn(t)
  const target = loader.layoutsPath
  const before = readFileSync(target, 'utf8')
  const base = mutableDocument(state) as unknown as InvalidDocument
  const layout = (document: InvalidDocument, index = 0): Record<string, unknown> => document.layouts[index]!
  const route = (document: InvalidDocument, index = 0): Record<string, unknown> => document.routes[index]!
  const roles = (document: InvalidDocument, index = 0): Record<string, string | null> =>
    layout(document, index).roles as Record<string, string | null>
  const pool = (document: InvalidDocument, index = 0): string[] =>
    layout(document, index).pool as string[]

  const mutations: Array<[string, (document: InvalidDocument) => void]> = [
    ['version 2', (document) => { document.version = 2 }],
    ['unknown top-level key', (document) => { (document as Record<string, unknown>).extra = true }],
    ['unknown route key', (document) => { route(document).speed = 'fast' }],
    ['empty provider', (document) => { route(document).provider = '' }],
    ['uppercase route name', (document) => { route(document).name = 'Q38' }],
    ['duplicate route name', (document) => { route(document, 1).name = route(document, 0).name }],
    ['duplicate layout name', (document) => { layout(document, 1).name = layout(document, 0).name }],
    ['no chairman', (document) => { delete roles(document).chairman }],
    ['chairman without a route', (document) => { roles(document).chairman = null }],
    ['a layout drops a role', (document) => { delete roles(document, 1)['reviewer-spec'] }],
    ['unknown role route', (document) => { roles(document).curator = 'ghost' }],
    ['unknown pool route', (document) => { pool(document).push('ghost') }],
    ['pool of one', (document) => { layout(document).pool = ['q38'] }],
    ['duplicate pool route', (document) => { pool(document).push('q38') }],
    ['pool route waits', (document) => { pool(document).push('cash-wait') }],
    ['pool repeats a family', (document) => { route(document, 1).family = route(document, 0).family }],
    ['two active layouts', (document) => { layout(document, 1).active = true }],
    ['no active layout', (document) => { layout(document).active = false }],
    ['empty layout purpose', (document) => { layout(document).purpose = '' }],
    ['peak without a twin', (document) => {
      route(document).peak = 'route'
      delete route(document).peak_target
    }],
    ['twin without a peak rule', (document) => { route(document).peak_target = 'qmax' }],
    ['unknown twin', (document) => {
      route(document).peak = 'route'
      route(document).peak_target = 'ghost'
    }],
    ['a route as its own twin', (document) => {
      route(document).peak = 'route'
      route(document).peak_target = route(document).name
    }],
    ['twin of another family', (document) => {
      const wait = route(document).name
      const other = document.routes.find(candidate => candidate.name === 'cash-wait')!
      other.peak = 'route'
      other.peak_target = wait
    }],
    ['window ending before its start', (document) => { document.peak_windows[0]!.end = '08:00' }],
    ['unknown weekday', (document) => { document.peak_windows[0]!.weekdays = ['mon', 'funday'] }],
    ['unknown time zone', (document) => { document.peak_windows[0]!.timezone = 'Mars/Olympus' }],
  ]

  for (const [label, mutate] of mutations) {
    const document = JSON.parse(JSON.stringify(base)) as InvalidDocument
    mutate(document)
    assert.throws(
      () => writeLayouts(loader, document, state.hash),
      (error: unknown) => (error as { code?: string }).code === 'LAYOUTS_INVALID',
      `${label} must be refused by the schema`,
    )
    assert.equal(readFileSync(target, 'utf8'), before, `${label} must not touch the file`)
  }
})

test('every accepted save leaves a file the same schema accepts', (t) => {
  const { loader, state } = loaderIn(t)
  let expected = state.hash
  const edits: Array<[string, (document: RoutedDocument & { layouts: EditableLayoutRow[] }) => void]> = [
    ['change a route effort', (document) => {
      document.routes.find(route => route.name === 'q38')!.effort = 'high'
    }],
    ['add a route', (document) => {
      const name = addRoute(document)
      const route = document.routes.find(candidate => candidate.name === name)!
      route.provider = 'qwen-token-plan'
      route.model = 'qwen3.8-flash'
      route.effort = 'high'
      route.family = 'qwen3.8-flash'
    }],
    ['remove an unused route', (document) => {
      assert.equal(removeRoute(document, 'cash-wait'), true)
    }],
    ['add a layout copy', (document) => {
      addLayout(document)
    }],
    ['rename a route', (document) => {
      assert.equal(renameRoute(document, 'q38', 'q38-new'), true)
    }],
    ['rename a layout', (document) => {
      assert.equal(renameLayout(document, 'fresh', 'fresh-new'), true)
    }],
  ]

  for (const [label, edit] of edits) {
    const document = mutableDocument(loader.requireState()) as unknown as RoutedDocument & {
      layouts: EditableLayoutRow[]
    }
    edit(document)
    const outcome = writeLayouts(loader, document, expected)
    const after = readFileSync(loader.layoutsPath, 'utf8')
    assert.doesNotThrow(() => validateLayouts(parse(after)), `written file is invalid after ${label}`)
    assert.equal(outcome.hash, sha256(after))
    expected = outcome.hash
  }
})

test('a missing file is a not-configured panel snapshot with profile and path', (t) => {
  const dir = tempDir(t)
  const loader = new LayoutsLoader({ dataDir: dir })
  const state = loader.load()
  assert.equal(state.ok, false)
  assert.equal(state.ok === false && state.configured, false)
  const snapshot = panelSnapshot(state, 'web', new Date('2026-12-10T10:00:00+02:00'))
  assert.equal(snapshot.configured, false)
  assert.equal(snapshot.profile, 'web')
  assert.equal(snapshot.path, join(dir, 'layouts.yaml'))
  assert.deepEqual(snapshot.document, { version: 1, peak_windows: [], routes: [], layouts: [] })
  assert.equal(snapshot.layout, '')
  assert.equal(existsSync(join(dir, 'layouts.yaml')), false)
})

test('the first valid document creates layouts.yaml atomically under the lock', (t) => {
  const root = tempDir(t)
  const dir = join(root, 'data', 'ontoship')
  const loader = new LayoutsLoader({ dataDir: dir })
  assert.equal(loader.load().ok, false)
  const target = join(dir, 'layouts.yaml')
  const document = validLayouts()
  let hooked = false
  let synced = 0
  const outcome = writeLayouts(loader, document, undefined, {
    fsync(fd) {
      synced += 1
      assert.ok(fd > 0, 'fsync receives the staged file descriptor')
      assert.equal(existsSync(target), false, 'the sync runs before the rename')
      assert.equal(stagingFiles(dir).length, 1, 'the sync runs on the complete temporary file')
      fsyncSync(fd)
    },
    beforeRename() {
      hooked = true
      assert.equal(existsSync(target), false, 'the target must not exist before the rename')
      assert.equal(existsSync(layoutsLockPath(target)), true, 'the write holds the lock before the rename')
      assert.equal(stagingFiles(dir).length, 1, 'one complete temporary file is staged')
    },
  })
  assert.equal(hooked, true)
  assert.equal(synced, 1, 'the staged file is fsynced once')
  assert.equal(outcome.state.ok, true)
  assert.equal(existsSync(target), true)
  assert.deepEqual(stagingFiles(dir), [])
  assert.equal(existsSync(layoutsLockPath(target)), false)
  const text = readFileSync(target, 'utf8')
  assert.equal(outcome.hash, sha256(text))
  assert.equal(outcome.bytes, Buffer.byteLength(text, 'utf8'))
  assert.deepEqual(validateLayouts(parse(text)), validateLayouts(document))
  assert.equal(existsSync(join(dir, 'routes.log')), false)
})

test('an invalid first document is refused with named problems and leaves no file', (t) => {
  const root = tempDir(t)
  const dir = join(root, 'not-created', 'ontoship')
  const loader = new LayoutsLoader({ dataDir: dir })
  const document = validLayouts()
  document.layouts = []
  assert.throws(
    () => writeLayouts(loader, document),
    (error: unknown) => {
      const refusal = error as { code?: string; details?: { problems?: string[] } }
      assert.equal(refusal.code, 'LAYOUTS_INVALID')
      assert.ok(refusal.details?.problems?.includes('Раскладки: нужна хотя бы одна раскладка.'))
      return true
    },
  )
  assert.equal(existsSync(dir), false, 'a refused first write creates no byte and no directory')
  assert.equal(existsSync(join(dir, 'layouts.yaml')), false)
})

test('an invalid first document without the chairman role is refused and writes no file', (t) => {
  const dir = tempDir(t)
  const loader = new LayoutsLoader({ dataDir: dir })
  const document = validLayouts()
  const roles = (document.layouts as Array<{ roles: Record<string, string | null> }>)[0]!.roles
  delete roles.chairman
  assert.throws(
    () => writeLayouts(loader, document),
    (error: unknown) => {
      const refusal = error as { code?: string; details?: { problems?: string[] } }
      assert.equal(refusal.code, 'LAYOUTS_INVALID')
      assert.ok(
        refusal.details?.problems?.some(problem => problem.includes('нет роли chairman')),
        `problems: ${refusal.details?.problems?.join(' | ')}`,
      )
      return true
    },
  )
  assert.equal(existsSync(join(dir, 'layouts.yaml')), false)
})

test('a file that appeared before the first write is a conflict and is not overwritten', (t) => {
  const dir = tempDir(t)
  const loader = new LayoutsLoader({ dataDir: dir })
  loader.load()
  const target = join(dir, 'layouts.yaml')
  const external = validLayouts() as unknown as { layouts: Array<{ active: boolean; name: string }> }
  for (const layout of external.layouts) layout.active = layout.name === 'other'
  const externalText = serializeLayouts(validateLayouts(external))
  assert.throws(
    () => writeLayouts(loader, validLayouts(), undefined, {
      beforeRename() {
        writeFileSync(target, externalText, 'utf8')
      },
    }),
    (error: unknown) => (error as { code?: string }).code === 'LAYOUTS_CONFLICT',
  )
  assert.equal(readFileSync(target, 'utf8'), externalText)
  assert.deepEqual(stagingFiles(dir), [])
})

test('a first save refuses when the file already exists and no hash was supplied', (t) => {
  const dir = tempDir(t)
  const loader = new LayoutsLoader({ dataDir: dir })
  loader.load()
  const target = join(dir, 'layouts.yaml')
  const externalText = serializeLayouts(validateLayouts(validLayouts()))
  writeFileSync(target, externalText, 'utf8')
  assert.throws(
    () => writeLayouts(loader, validLayouts()),
    (error: unknown) => (error as { code?: string }).code === 'LAYOUTS_CONFLICT',
  )
  assert.equal(readFileSync(target, 'utf8'), externalText)
})

test('the host channel creates the first layouts file and then writes with the hash', async (t) => {
  const dir = tempDir(t)
  const host = fakeHost(dir)
  t.after(() => host.close())
  const target = join(dir, 'layouts.yaml')

  const read = await host.call(PANEL_READ, {})
  assert.equal(read.ok, true)
  const snapshot = read.value as {
    configured: boolean
    profile: string
    path: string
    document: { routes: Array<{ effort: string }> }
  }
  assert.equal(snapshot.configured, false)
  assert.equal(snapshot.profile, 'test')
  assert.equal(snapshot.path, target)
  assert.equal(existsSync(target), false)

  const document = validLayouts()
  const written = await host.call(PANEL_WRITE, { document })
  assert.equal(written.ok, true, written.error?.message)
  const after = written.value as {
    configured: boolean
    hash: string
    document: { routes: Array<{ effort: string }> }
  }
  assert.equal(after.configured, true)
  assert.equal(existsSync(target), true)
  assert.equal(after.hash, sha256(readFileSync(target, 'utf8')))
  assert.equal(existsSync(join(dir, 'routes.log')), false)

  const next = JSON.parse(JSON.stringify(after.document)) as { routes: Array<{ effort: string }> }
  next.routes[0]!.effort = 'high'
  const second = await host.call(PANEL_WRITE, { document: next, expectedHash: after.hash })
  assert.equal(second.ok, true, second.error?.message)
  assert.match(readFileSync(target, 'utf8'), /effort: high/)
})

test('the observation picks up a layouts file created outside the panel', async (t) => {
  const dir = tempDir(t)
  const host = fakeHost(dir)
  t.after(() => host.close())

  const first = await host.call(PANEL_READ, {})
  assert.equal(first.ok, true)
  assert.equal((first.value as { configured: boolean }).configured, false)

  writeDocument(dir, validLayouts())
  let current = first
  const deadline = Date.now() + 3000
  while (
    current.ok
    && (current.value as { configured: boolean }).configured === false
    && Date.now() < deadline
  ) {
    await new Promise(resolve => setTimeout(resolve, 20))
    current = await host.call(PANEL_READ, {})
  }
  assert.equal(current.ok, true)
  assert.equal((current.value as { configured: boolean }).configured, true)
})
