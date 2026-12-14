/**
spec: docs/plans/delegation-roles.md#Г3 — панель: добавление и удаление роли
spec: docs/plans/delegation-roles.md#Ограничения — удаление роли ядра панелью не блокируется
*/
/**
 * К3.1 (Г3): adding a role requires a route the file declares and writes the
 * chosen route into every layout; removing clears the role in every layout,
 * reports whether it was there and never throws on an absent name; the name
 * format `[a-z0-9][a-z0-9-]*` and a taken name are refused with one human
 * sentence and no half-written document. The role set stays uniform, which is
 * what the schema invariant requires of the file. Removing a core role is not
 * blocked here (operator decision, 11.12): the loud refusal is `init` and
 * `spawn_role`, later — the schema is the guard that proves the removal only
 * after the fact, so Save on the removed chairman cannot pass quietly.
 */
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { addRole, removeRole, type RoleDocument } from '../src/role-edit.ts'
import { validateLayouts } from '../src/schema.ts'
import { validLayouts } from './helpers.ts'

function document(): RoleDocument {
  return {
    routes: [{ name: 'q38' }, { name: 'qmax' }, { name: 'cash' }],
    layouts: [
      { roles: { 'reviewer-spec': 'qmax', critic: 'qmax', chairman: 'qmax', curator: 'q38' } },
      { roles: { 'reviewer-spec': 'qmax', critic: 'cash', chairman: 'cash', curator: 'q38' } },
    ],
  }
}

function roleSets(draft: RoleDocument): string[][] {
  return draft.layouts.map(layout => Object.keys(layout.roles).sort())
}

test('an added role carries the chosen route into every layout', () => {
  const draft = document()
  addRole(draft, 'probe-role', 'cash')
  assert.deepEqual(draft.layouts.map(layout => layout.roles['probe-role']), ['cash', 'cash'])
  assert.equal(draft.layouts[0]!.roles.critic, 'qmax')
  assert.equal(draft.layouts[1]!.roles.critic, 'cash')
})

test('an added role keeps the role set the same in every layout', () => {
  const draft = document()
  addRole(draft, 'probe-role', 'q38')
  assert.deepEqual(roleSets(draft), [
    ['chairman', 'critic', 'curator', 'probe-role', 'reviewer-spec'],
    ['chairman', 'critic', 'curator', 'probe-role', 'reviewer-spec'],
  ])
})

test('adding without a route is refused and writes nothing', () => {
  const draft = document()
  const before = JSON.stringify(draft)
  assert.throws(() => addRole(draft, 'probe-role', ''), /выберите маршрут/)
  assert.throws(() => addRole(draft, 'probe-role', '   '), /выберите маршрут/)
  assert.equal(JSON.stringify(draft), before)
})

test('adding a route the file does not declare is refused', () => {
  const draft = document()
  const before = JSON.stringify(draft)
  assert.throws(() => addRole(draft, 'probe-role', 'q99'), /нет среди маршрутов/)
  assert.equal(JSON.stringify(draft), before)
})

test('a role name must match [a-z0-9][a-z0-9-]*', () => {
  const draft = document()
  const before = JSON.stringify(draft)
  for (const bad of ['Probe', 'probe_role', '-probe', 'probe role', 'роль']) {
    assert.throws(() => addRole(draft, bad, 'q38'), /не по формат/)
  }
  assert.equal(JSON.stringify(draft), before)
  addRole(draft, '0-role', 'q38')
  addRole(draft, 'probe-2', 'q38')
  assert.deepEqual(draft.layouts[0]!.roles['0-role'], 'q38')
  assert.deepEqual(draft.layouts[0]!.roles['probe-2'], 'q38')
})

test('an empty or taken role name is refused and writes nothing', () => {
  const draft = document()
  const before = JSON.stringify(draft)
  assert.throws(() => addRole(draft, '', 'q38'), /имя роли пустое/)
  assert.throws(() => addRole(draft, '   ', 'q38'), /имя роли пустое/)
  assert.throws(() => addRole(draft, 'critic', 'q38'), /уже есть/)
  assert.equal(JSON.stringify(draft), before)
})

test('a removed role is cleared in every layout', () => {
  const draft = document()
  addRole(draft, 'probe-role', 'q38')
  assert.equal(removeRole(draft, 'probe-role'), true)
  assert.deepEqual(draft.layouts.map(layout => Object.hasOwn(layout.roles, 'probe-role')), [false, false])
  assert.deepEqual(roleSets(draft), [
    ['chairman', 'critic', 'curator', 'reviewer-spec'],
    ['chairman', 'critic', 'curator', 'reviewer-spec'],
  ])
})

test('an absent role is a false, not a throw, and leaves the draft alone', () => {
  const draft = document()
  const before = JSON.stringify(draft)
  assert.equal(removeRole(draft, 'ghost'), false)
  assert.equal(JSON.stringify(draft), before)
})

test('a role only one layout declares is still cleared everywhere', () => {
  const draft = document()
  draft.layouts[1]!.roles.worker = 'cash'
  assert.equal(removeRole(draft, 'worker'), true)
  assert.deepEqual(draft.layouts.map(layout => layout.roles.worker), [undefined, undefined])
})

test('removing a core role is not blocked: the schema refuses it later', () => {
  const draft = document()
  assert.equal(removeRole(draft, 'chairman'), true)
  assert.deepEqual(draft.layouts.map(layout => Object.hasOwn(layout.roles, 'chairman')), [false, false])
  assert.deepEqual(roleSets(draft), [
    ['critic', 'curator', 'reviewer-spec'],
    ['critic', 'curator', 'reviewer-spec'],
  ])
})

test('the schema refuses a document after the panel removes a core role', () => {
  const draft = validLayouts() as unknown as RoleDocument
  assert.equal(removeRole(draft, 'chairman'), true)
  assert.throws(
    () => validateLayouts(draft),
    (cause: unknown) => cause instanceof Error
      && (cause as { code?: string }).code === 'LAYOUTS_INVALID'
      && cause.message.includes('chairman'),
  )
})
