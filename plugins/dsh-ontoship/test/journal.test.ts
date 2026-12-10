/**
 * К2.7 (Г5): every spawn appends one JSONL line to `routes.log` with exactly
 * the role, the route, the time and the child session id.
 */
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { test } from 'node:test'
import { Journal } from '../src/journal.ts'
import { tempDir } from './helpers.ts'

test('a spawn record is one JSONL line with role, route, time and session', (t) => {
  const dir = tempDir(t)
  const journal = new Journal(join(dir, 'nested', 'routes.log'))
  journal.append({
    role: 'curator',
    route: 'q38',
    time: '2026-12-10T02:00:00.000Z',
    session: 'session-child-1',
  })
  assert.equal(existsSync(journal.path), true)
  const raw = readFileSync(journal.path, 'utf8')
  assert.equal(raw.endsWith('\n'), true)
  const lines = raw.trim().split('\n')
  assert.equal(lines.length, 1)
  const record = JSON.parse(lines[0]!) as Record<string, unknown>
  assert.deepEqual(Object.keys(record), ['role', 'route', 'time', 'session'])
  assert.equal(record.role, 'curator')
  assert.equal(record.route, 'q38')
  assert.equal(record.time, '2026-12-10T02:00:00.000Z')
  assert.equal(record.session, 'session-child-1')
})

test('the journal is append-only across writes', (t) => {
  const dir = tempDir(t)
  const journal = new Journal(join(dir, 'routes.log'))
  journal.append({ role: 'critic', route: 'glm-high', time: '2026-12-10T02:00:00.000Z', session: 'a' })
  journal.append({ role: 'curator', route: 'q38', time: '2026-12-10T02:01:00.000Z', session: 'b' })
  const lines = readFileSync(journal.path, 'utf8').trim().split('\n')
  assert.equal(lines.length, 2)
  assert.equal((JSON.parse(lines[1]!) as { role: string }).role, 'curator')
})