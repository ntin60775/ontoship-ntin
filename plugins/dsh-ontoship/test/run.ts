/**
 * Test runner: `npm test` runs every test file, `npm test -- schema` runs the
 * files whose name contains `schema`. Node executes the TypeScript directly.
 */
import { spawnSync } from 'node:child_process'
import { readdirSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const here = dirname(fileURLToPath(import.meta.url))
const files = readdirSync(here).filter(file => file.endsWith('.test.ts')).sort()
const filters = process.argv.slice(2)
const selected = filters.length === 0
  ? files
  : [...new Set(filters.flatMap(filter => files.filter(file => file.includes(filter))))]

if (selected.length === 0) {
  console.error(`no test file matches ${filters.join(', ')}; known: ${files.join(', ')}`)
  process.exit(2)
}

const result = spawnSync(
  process.execPath,
  ['--test', '--test-reporter=spec', ...selected.map(file => join(here, file))],
  { stdio: 'inherit' },
)
process.exit(result.status ?? 1)