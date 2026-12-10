/**
 * К2.4/К2.5 (Г5): route resolution with an injected clock — the Beijing peak
 * boundaries, weekends, no crossing of the local midnight, a base route without
 * a twin; and the loud refusals: undescribed role, dead route, no active
 * layout, and `wait` with the window's opening time instead of a sleep.
 */
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { OntoshipError } from '../src/errors.ts'
import { nextPeakWindow, zonedParts } from '../src/peak.ts'
import { resolveRole } from '../src/resolve.ts'
import type { LayoutsState, Route } from '../src/types.ts'
import { memoryState, validLayouts } from './helpers.ts'

const BASE = memoryState()
if (!BASE.ok) throw new Error('fixture must be valid')
const WINDOWS = BASE.layouts.peakWindows

const ALIVE = (): boolean => true

function at(local: string): Date {
  return new Date(local)
}

async function resolve(
  role: string,
  now: Date,
  state: LayoutsState = memoryState(),
  isAlive: (route: Route) => boolean = ALIVE,
) {
  return resolveRole({ state, role, now, isAlive })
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

function waitDocument(): Record<string, unknown> {
  const document = validLayouts()
  const layouts = document.layouts as Array<Record<string, unknown>>
  layouts[0]!.active = false
  layouts[1]!.active = true
  ;(layouts[1]!.roles as Record<string, unknown>).curator = 'cash-wait'
  return document
}

test('the peak boundaries of the Beijing windows are 08:59/09:00, 11:59/12:00, 13:59/14:00, 17:59/18:00', async () => {
  const cases: Array<[string, boolean]> = [
    ['2026-12-10T08:59:00+08:00', false],
    ['2026-12-10T09:00:00+08:00', true],
    ['2026-12-10T11:59:00+08:00', true],
    ['2026-12-10T12:00:00+08:00', false],
    ['2026-12-10T13:59:00+08:00', false],
    ['2026-12-10T14:00:00+08:00', true],
    ['2026-12-10T17:59:00+08:00', true],
    ['2026-12-10T18:00:00+08:00', false],
  ]
  for (const [instant, inPeak] of cases) {
    const resolved = await resolve('curator', at(instant))
    assert.equal(resolved.peak !== undefined, inPeak, `${instant} peak state`)
    assert.equal(resolved.route.name, 'q38')
  }
})

test('a weekend is outside every peak window', async () => {
  const saturday = await resolve('curator', at('2026-12-12T10:00:00+08:00'))
  assert.equal(saturday.peak, undefined)
  const sunday = await resolve('curator', at('2026-12-13T15:00:00+08:00'))
  assert.equal(sunday.peak, undefined)
})

test('a route without a twin keeps its base route through peak', async () => {
  const resolved = await resolve('curator', at('2026-12-10T10:00:00+08:00'))
  assert.equal(resolved.route.name, 'q38')
  assert.equal(resolved.baseRoute.name, 'q38')
  assert.equal(resolved.peak?.window.name, 'morning')
})

test('a route with a twin switches to it inside the window and returns outside', async () => {
  const inside = await resolve('reviewer-code', at('2026-12-10T10:00:00+08:00'))
  assert.equal(inside.route.name, 'cash-plan')
  assert.equal(inside.baseRoute.name, 'cash')
  assert.equal(inside.route.family, inside.baseRoute.family)
  const outside = await resolve('reviewer-code', at('2026-12-10T08:00:00+08:00'))
  assert.equal(outside.route.name, 'cash')
  assert.equal(outside.peak, undefined)
})

test('wait refuses immediately with the window opening time and never sleeps', async () => {
  const state = memoryState(waitDocument())
  const started = performance.now()
  const error = await rejection(resolve('curator', at('2026-12-10T10:00:00+08:00'), state))
  const elapsed = performance.now() - started
  assert.equal(error.code, 'PEAK_WAIT')
  assert.equal(error.details.window, 'morning')
  assert.equal(error.details.opensAt, '2026-12-10T01:00:00.000Z')
  assert.equal(error.details.closesAt, '2026-12-10T04:00:00.000Z')
  assert.match(error.message, /no automatic wait — stop and ask the operator/)
  assert.ok(elapsed < 500, `the refusal took ${elapsed}ms; it must not wait for the window`)
})

test('a wait route outside its window spawns on the base route', async () => {
  const state = memoryState(waitDocument())
  const resolved = await resolve('curator', at('2026-12-10T08:59:00+08:00'), state)
  assert.equal(resolved.route.name, 'cash-wait')
  assert.equal(resolved.peak, undefined)
})

test('the peak windows do not cross the local midnight in Europe/Kaliningrad', async () => {
  const state = memoryState(waitDocument())
  const morning = await rejection(resolve('curator', at('2026-12-10T09:00:00+08:00'), state))
  const morningOpen = zonedParts(new Date(String(morning.details.opensAt)), 'Europe/Kaliningrad')
  const morningClose = zonedParts(new Date(String(morning.details.closesAt)), 'Europe/Kaliningrad')
  assert.deepEqual(
    { year: morningOpen.year, month: morningOpen.month, day: morningOpen.day, hour: morningOpen.hour, minute: morningOpen.minute },
    { year: 2026, month: 12, day: 10, hour: 3, minute: 0 },
  )
  assert.deepEqual(
    { year: morningClose.year, month: morningClose.month, day: morningClose.day, hour: morningClose.hour, minute: morningClose.minute },
    { year: 2026, month: 12, day: 10, hour: 6, minute: 0 },
  )
  const evening = await rejection(resolve('curator', at('2026-12-10T17:59:00+08:00'), state))
  const eveningOpen = zonedParts(new Date(String(evening.details.opensAt)), 'Europe/Kaliningrad')
  const eveningClose = zonedParts(new Date(String(evening.details.closesAt)), 'Europe/Kaliningrad')
  assert.equal(eveningOpen.hour, 8)
  assert.equal(eveningClose.hour, 12)
  assert.equal(eveningOpen.day, 10)
  assert.equal(eveningClose.day, 10)
})

test('the next peak window skips the weekend', () => {
  const fridayEvening = nextPeakWindow(WINDOWS, at('2026-12-11T18:30:00+08:00'))
  assert.equal(fridayEvening?.opensAt.toISOString(), '2026-12-14T01:00:00.000Z')
  const thursdayEvening = nextPeakWindow(WINDOWS, at('2026-12-10T18:30:00+08:00'))
  assert.equal(thursdayEvening?.opensAt.toISOString(), '2026-12-11T01:00:00.000Z')
})

test('an undescribed role is refused', async () => {
  const error = await rejection(resolve('ghost', at('2026-12-10T08:00:00+08:00')))
  assert.equal(error.code, 'ROLE_UNDEFINED')
  assert.match(error.message, /role "ghost" is not described in active layout "fresh"/)
})

test('a role declared without a route is refused', async () => {
  const document = validLayouts()
  ;((document.layouts as Array<Record<string, unknown>>)[0]!.roles as Record<string, unknown>).curator = null
  const error = await rejection(resolve('curator', at('2026-12-10T08:00:00+08:00'), memoryState(document)))
  assert.equal(error.code, 'ROLE_UNDEFINED')
  assert.match(error.message, /has no route in active layout "fresh"/)
})

test('a dead route is refused', async () => {
  const error = await rejection(resolve('curator', at('2026-12-10T08:00:00+08:00'), memoryState(), () => false))
  assert.equal(error.code, 'ROUTE_DEAD')
  assert.match(error.message, /route "q38" is dead/)
})

test('the dead check applies to the effective peak twin', async () => {
  const error = await rejection(resolve(
    'reviewer-code',
    at('2026-12-10T10:00:00+08:00'),
    memoryState(),
    (route: Route) => route.name === 'cash',
  ))
  assert.equal(error.code, 'ROUTE_DEAD')
  assert.match(error.message, /route "cash-plan" is dead/)
})

test('a document without an active layout is refused', async () => {
  const state = memoryState()
  assert.equal(state.ok, true)
  const layouts = state.ok
    ? { ...state.layouts, layouts: state.layouts.layouts.map(layout => ({ ...layout, active: false })) }
    : undefined
  const error = await rejection(resolve('curator', at('2026-12-10T08:00:00+08:00'), {
    ok: true,
    path: 'memory://layouts.yaml',
    hash: 'a'.repeat(64),
    layouts: layouts!,
  }))
  assert.equal(error.code, 'NO_ACTIVE_LAYOUT')
  assert.match(error.message, /found 0/)
})

test('a broken file refuses with its loader error', async () => {
  const error = await rejection(resolve('curator', at('2026-12-10T08:00:00+08:00'), {
    ok: false,
    path: 'memory://broken',
    error: new OntoshipError('LAYOUTS_YAML', 'layouts.yaml is not valid YAML'),
  }))
  assert.equal(error.code, 'LAYOUTS_YAML')
})