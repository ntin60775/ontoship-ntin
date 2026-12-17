/**
 * spec: docs/plans/layouts-panel-creation.md#Г2 — the plugin keeps no second
 * list of core roles: only the schema's mandatory `chairman` invariant names
 * one of the roles from `skills/init/roles.py`; the rest appear as no literal
 * in `src/` or `client-src/`.
 */
import assert from 'node:assert/strict'
import { readFileSync, readdirSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { test } from 'node:test'
import { PLUGIN_ROOT } from './helpers.ts'

const REPO = join(PLUGIN_ROOT, '..', '..')
const ROLES = join(REPO, 'skills', 'init', 'roles.py')
const SCHEMA_ROLE = 'chairman'

function coreRoles(): string[] {
  const text = readFileSync(ROLES, 'utf8')
  const start = text.indexOf('CORE_ROLES = (')
  assert.ok(start >= 0, 'skills/init/roles.py carries no CORE_ROLES tuple')
  const block = text.slice(start, text.indexOf(')', start))
  return [...block.matchAll(/"([a-z0-9-]+)"/g)].map(match => match[1]!)
}

function sourceFiles(root: string): string[] {
  const files: string[] = []
  for (const entry of readdirSync(root)) {
    const path = join(root, entry)
    if (statSync(path).isDirectory()) files.push(...sourceFiles(path))
    else if (path.endsWith('.ts') || path.endsWith('.tsx') || path.endsWith('.css')) files.push(path)
  }
  return files
}

test('core role names are not literals in the plugin source except the schema chairman', () => {
  const roles = coreRoles()
  assert.ok(roles.length > 0, 'the machine source names no core roles')
  assert.ok(roles.includes(SCHEMA_ROLE), 'the machine source must carry the schema role')
  const texts = [
    ...sourceFiles(join(PLUGIN_ROOT, 'src')),
    ...sourceFiles(join(PLUGIN_ROOT, 'client-src')),
  ].map(path => ({ path, text: readFileSync(path, 'utf8') }))
  for (const role of roles) {
    if (role === SCHEMA_ROLE) continue
    const pattern = new RegExp(`(?<![a-z0-9-])${role}(?![a-z0-9-])`)
    for (const { path, text } of texts) {
      assert.doesNotMatch(text, pattern, `${path} names the core role "${role}"`)
    }
  }
})
