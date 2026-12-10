/**
 * К2.10 (Г3, Г5): `spawn_role(role, slot: "pool")` deals the layout pool
 * round-robin inside one batch. Neighbouring slots never share a family while
 * the pool allows it, the count restarts after the last route, the peak twin
 * applies to the dealt slot, and the skill names no provider or model.
 */
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { openBatch } from '../src/batch.ts'
import { OntoshipError } from '../src/errors.ts'
import { SPAWN_ROLE_PARAMETERS } from '../src/host.ts'
import { resolveRole } from '../src/resolve.ts'
import type { LayoutsState, Route } from '../src/types.ts'
import { memoryState, validLayouts } from './helpers.ts'

const ALIVE = (): boolean => true

function at(local: string): Date {
  return new Date(local)
}

function familyOf(state: LayoutsState, routeName: string): string {
  const route = state.layouts.routes.find(candidate => candidate.name === routeName)
  assert.ok(route, `route ${routeName} must exist`)
  return route.family
}

function documentWithPool(pool: string[]): Record<string, unknown> {
  const document = validLayouts()
  ;(document.layouts as Array<Record<string, unknown>>)[0]!.pool = pool
  return document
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

test('the pool is dealt round-robin inside one batch and restarts after the last route', () => {
  const state = memoryState()
  const batch = openBatch(state, 1, at('2026-12-10T08:00:00+08:00'))
  const sequence: string[] = []
  for (let slot = 0; slot < 5; slot++) {
    sequence.push(batch.peekPoolRoute())
    batch.commitPoolSlot()
  }
  assert.deepEqual(sequence, ['q38', 'glm-high', 'qmax', 'q38', 'glm-high'])
  assert.equal(batch.dealt, 5)
  for (let index = 1; index < sequence.length; index++) {
    assert.notEqual(
      familyOf(state, sequence[index - 1]!),
      familyOf(state, sequence[index]!),
      `slots ${index - 1} and ${index} share a family`,
    )
  }
})

test('a new batch restarts the count', () => {
  const state = memoryState()
  const first = openBatch(state, 1, at('2026-12-10T08:00:00+08:00'))
  first.peekPoolRoute()
  first.commitPoolSlot()
  first.peekPoolRoute()
  first.commitPoolSlot()
  assert.equal(first.peekPoolRoute(), 'qmax')
  const second = openBatch(state, 2, at('2026-12-10T08:01:00+08:00'))
  assert.equal(second.peekPoolRoute(), 'q38')
})

test('the slot route replaces the role route and the peak twin applies to the slot', async () => {
  const state = memoryState(documentWithPool(['cash', 'glm-high']))
  const batch = openBatch(state, 1, at('2026-12-10T10:00:00+08:00'))
  const poolRoute = batch.peekPoolRoute()
  assert.equal(poolRoute, 'cash')
  const resolved = await resolveRole({
    state: batch.state,
    role: 'curator',
    poolRoute,
    now: at('2026-12-10T10:00:00+08:00'),
    isAlive: ALIVE,
  })
  assert.equal(resolved.baseRoute.name, 'cash')
  assert.equal(resolved.route.name, 'cash-plan')
  assert.equal(resolved.peak?.window.name, 'morning')
  assert.equal(familyOf(state, 'cash-plan'), 'deepseek-flash')
  assert.notEqual(familyOf(state, 'cash-plan'), familyOf(state, 'glm-high'))
})

test('a dead pool slot refuses without substituting the next route', async () => {
  const state = memoryState()
  const batch = openBatch(state, 1, at('2026-12-10T08:00:00+08:00'))
  const poolRoute = batch.peekPoolRoute()
  const error = await rejection(resolveRole({
    state: batch.state,
    role: 'curator',
    poolRoute,
    now: at('2026-12-10T08:00:00+08:00'),
    isAlive: (route: Route) => route.name !== poolRoute,
  }))
  assert.equal(error.code, 'ROUTE_DEAD')
  assert.equal(error.details.route, 'q38')
  assert.equal(batch.dealt, 0, 'a refused spawn does not consume the slot')
})

test('a pool spawn still needs a described role', async () => {
  const state = memoryState()
  const batch = openBatch(state, 1, at('2026-12-10T08:00:00+08:00'))
  const error = await rejection(resolveRole({
    state: batch.state,
    role: 'ghost',
    poolRoute: batch.peekPoolRoute(),
    now: at('2026-12-10T08:00:00+08:00'),
    isAlive: ALIVE,
  }))
  assert.equal(error.code, 'ROLE_UNDEFINED')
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