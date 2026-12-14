/**
 * The route table's pure edits: adding, renaming and removing a route keeps the
 * pools, the role table and the peak twins pointing at names that exist. The
 * panel clones the draft, runs one of these, and lets Save validate the result.
 */
import assert from 'node:assert/strict'
import { test } from 'node:test'
import {
  addRoute,
  nextRouteName,
  removeRoute,
  renameRoute,
  routeEditsProblem,
  type RoutedDocument,
} from '../src/route-edit.ts'

function document(): RoutedDocument {
  return {
    routes: [
      { name: 'a', provider: 'p', model: 'm1', effort: 'high', family: 'f1', peak: 'route', peak_target: 'b' },
      { name: 'b', provider: 'p', model: 'm2', effort: 'high', family: 'f2', peak: 'route', peak_target: 'a' },
    ],
    layouts: [
      { pool: ['a', 'b'], roles: { chairman: 'a', curator: 'b', 'reviewer-spec': null } },
    ],
  }
}

test('a free route name skips the names already taken', () => {
  assert.equal(nextRouteName([]), 'route-1')
  assert.equal(nextRouteName(['route-1']), 'route-2')
  assert.equal(nextRouteName(['route-1', 'route-3']), 'route-2')
})

test('an added route is empty, normal in peak and uses a free name', () => {
  const draft = document()
  const name = addRoute(draft)
  assert.equal(name, 'route-1')
  assert.deepEqual(draft.routes.at(-1), {
    name: 'route-1',
    provider: '',
    model: '',
    effort: '',
    family: '',
    peak: 'normal',
  })
})

test('a rename carries pools, roles and peak targets with it', () => {
  const draft = document()
  assert.equal(renameRoute(draft, 'a', 'z'), true)
  assert.equal(draft.routes[0]!.name, 'z')
  assert.deepEqual(draft.layouts[0]!.pool, ['z', 'b'])
  assert.deepEqual(draft.layouts[0]!.roles, { chairman: 'z', curator: 'b', 'reviewer-spec': null })
  assert.equal(draft.routes[0]!.peak_target, 'b')
  assert.equal(draft.routes[1]!.peak_target, 'z')
})

test('a removed route leaves no reference behind', () => {
  const draft = document()
  assert.equal(removeRoute(draft, 'b'), true)
  assert.deepEqual(draft.routes.map(route => route.name), ['a'])
  assert.deepEqual(draft.layouts[0]!.pool, ['a'])
  // The chairman cannot be left uncovered; a removed reviewer becomes explicit null.
  assert.equal(draft.layouts[0]!.roles.curator, null)
  assert.equal(draft.layouts[0]!.roles.chairman, 'a')
  // The twin switch pointed at the removed route: it returns to normal.
  assert.equal(draft.routes[0]!.peak, 'normal')
  assert.equal(draft.routes[0]!.peak_target, undefined)
})

test('a removed chairman route is left uncovered for Save to refuse', () => {
  const draft = document()
  removeRoute(draft, 'a')
  assert.equal(draft.layouts[0]!.roles.chairman, null)
  assert.deepEqual(draft.layouts[0]!.pool, ['b'])
})

test('renaming or removing an unknown route changes nothing', () => {
  const draft = document()
  const before = JSON.stringify(draft)
  assert.equal(renameRoute(draft, 'ghost', 'z'), false)
  assert.equal(renameRoute(draft, 'a', 'a'), false)
  assert.equal(removeRoute(draft, 'ghost'), false)
  assert.equal(JSON.stringify(draft), before)
})


test('a taken name is refused so two rows cannot share one identity', () => {
  const draft = document()
  assert.equal(renameRoute(draft, 'a', 'b'), false)
  assert.equal(draft.routes[0]!.name, 'a')
  assert.deepEqual(draft.layouts[0]!.pool, ['a', 'b'])
  assert.equal(draft.routes[1]!.peak_target, 'a')
})
