/**
 * Layout list edits: a new layout is a copy of the active one and becomes
 * active; the first layout of an empty, not-configured draft is empty instead
 * of a copy. A rename only renames, removing the active layout hands the
 * activity to the first remaining one, and the last layout stays.
 */
import assert from 'node:assert/strict'
import { test } from 'node:test'
import {
  addLayout,
  nextLayoutName,
  removeLayout,
  renameLayout,
  type LayoutDocument,
} from '../src/layout-edit.ts'

function document(): LayoutDocument {
  return {
    layouts: [
      {
        name: 'fresh',
        active: true,
        purpose: 'свежая подписка',
        pool: ['q38', 'qmax'],
        roles: { critic: 'glm-high', curator: 'q38' },
      },
      {
        name: 'crisis',
        active: false,
        pool: ['q38', 'glm-high'],
        roles: { critic: 'glm-high' },
      },
    ],
  }
}

test('a free layout name skips the names already taken', () => {
  assert.equal(nextLayoutName([]), 'layout-1')
  assert.equal(nextLayoutName(['layout-1']), 'layout-2')
  assert.equal(nextLayoutName(['layout-1', 'layout-3']), 'layout-2')
})

test('an added layout copies the active one and becomes active', () => {
  const draft = document()
  const name = addLayout(draft)
  assert.equal(name, 'layout-1')
  const added = draft.layouts.at(-1)
  assert.deepEqual(added, {
    name: 'layout-1',
    active: true,
    pool: ['q38', 'qmax'],
    roles: { critic: 'glm-high', curator: 'q38' },
  })
  assert.equal(draft.layouts[0]!.active, false)
  assert.equal(draft.layouts.filter(layout => layout.active).length, 1)
})

test('a renamed layout keeps the flag, pool and roles', () => {
  const draft = document()
  assert.equal(renameLayout(draft, 'crisis', 'crisis-plan'), true)
  assert.equal(draft.layouts[1]!.name, 'crisis-plan')
  assert.equal(draft.layouts[1]!.active, false)
  assert.deepEqual(draft.layouts[1]!.pool, ['q38', 'glm-high'])
  assert.deepEqual(draft.layouts[1]!.roles, { critic: 'glm-high' })
  assert.equal(draft.layouts[0]!.name, 'fresh')
})

test('a taken layout name is refused', () => {
  const draft = document()
  assert.equal(renameLayout(draft, 'crisis', 'fresh'), false)
  assert.equal(draft.layouts[1]!.name, 'crisis')
})

test('removing the active layout activates the first remaining one', () => {
  const draft = document()
  assert.equal(removeLayout(draft, 'fresh'), true)
  assert.deepEqual(draft.layouts.map(layout => layout.name), ['crisis'])
  assert.equal(draft.layouts[0]!.active, true)
})

test('removing an inactive layout keeps the active one', () => {
  const draft = document()
  assert.equal(removeLayout(draft, 'crisis'), true)
  assert.deepEqual(draft.layouts.map(layout => layout.name), ['fresh'])
  assert.equal(draft.layouts[0]!.active, true)
})

test('the last layout and unknown names are refused', () => {
  const draft = document()
  removeLayout(draft, 'crisis')
  assert.equal(removeLayout(draft, 'fresh'), false)
  assert.equal(draft.layouts.length, 1)
  assert.equal(removeLayout(draft, 'ghost'), false)
  assert.equal(renameLayout(draft, 'ghost', 'x'), false)
})

/**
 * spec: docs/plans/layouts-panel-creation.md#Г3 — the first layout of an empty
 * not-configured draft is empty, not a copy of an active layout.
 */
test('the first layout of an empty not-configured document is empty, not a copy', () => {
  const draft: LayoutDocument = { layouts: [] }
  const name = addLayout(draft)
  assert.equal(name, 'layout-1')
  assert.deepEqual(draft.layouts, [{ name: 'layout-1', active: true, pool: [], roles: {} }])
})
