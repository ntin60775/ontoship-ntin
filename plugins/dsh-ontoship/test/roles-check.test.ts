/**
 * К2.3 (Г4): `roles_check` names the active layout, the profile, every role
 * with its route and the gaps. A declared role without a route is a named gap,
 * not silence.
 */
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { OntoshipError } from '../src/errors.ts'
import { checkRoles } from '../src/roles-check.ts'
import { memoryState, validLayouts } from './helpers.ts'

test('the report names the profile, the active layout, the roles and their routes', () => {
  const report = checkRoles(memoryState(), 'web')
  assert.equal(report.profile, 'web')
  assert.equal(report.layout, 'fresh')
  assert.deepEqual(report.pool, ['q38', 'glm-high', 'qmax'])
  assert.deepEqual(report.gaps, [])
  const curator = report.roles.find(row => row.role === 'curator')!
  assert.deepEqual(curator, {
    role: 'curator',
    route: 'q38',
    provider: 'qwen-token-plan',
    model: 'qwen3.8-flash',
    effort: 'xhigh',
    gap: false,
  })
  assert.match(report.text, /^profile: web$/m)
  assert.match(report.text, /^layout: fresh$/m)
  assert.match(report.text, /^  critic -> glm-high \(qwen-token-plan-glm\/glm-5\.4, high\)$/m)
  assert.match(report.text, /^gaps: none$/m)
})

test('a declared role without a route is reported as a gap', () => {
  const document = validLayouts()
  ;(document.layouts as Array<Record<string, unknown>>)[0]!.roles = {
    ...((document.layouts as Array<Record<string, unknown>>)[0]!.roles as Record<string, unknown>),
    curator: null,
  }
  const report = checkRoles(memoryState(document), 'headless')
  assert.deepEqual(report.gaps, ['curator'])
  assert.deepEqual(report.roles.find(row => row.role === 'curator'), { role: 'curator', route: null, gap: true })
  assert.match(report.text, /curator -> \(no route\)/)
  assert.match(report.text, /^gaps: curator$/m)
})

test('a broken layouts state refuses instead of printing a partial report', () => {
  const state = { ok: false as const, path: 'memory://broken', error: new OntoshipError('LAYOUTS_YAML', 'not valid YAML') }
  assert.throws(() => checkRoles(state, 'web'), /not valid YAML/)
})