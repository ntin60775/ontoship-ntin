/**
 * The one write path of `layouts.yaml`. A document is validated with the same
 * schema that reads the file, serialized, written to a sibling temporary file,
 * fsynced and renamed over the target. A validation refusal, a concurrent
 * external edit or a failure before the rename leaves the original file
 * untouched; no caller ever sees half a document.
 */
import { closeSync, existsSync, fsyncSync, openSync, readFileSync, renameSync, statSync, unlinkSync, writeFileSync } from 'node:fs'
import { createHash, randomBytes } from 'node:crypto'
import { basename, dirname, join } from 'node:path'
import { stringify } from 'yaml'
import { OntoshipError } from './errors.ts'
import type { LayoutsLoader } from './loader.ts'
import { validateLayouts } from './schema.ts'
import type { LayoutsFile, LayoutsState } from './types.ts'
import { wireDocument, type WireDocument } from './wire.ts'

/** Failure-injection point of the atomic write, used by the atomicity test. */
export interface WriteHooks {
  /** Runs after the temporary file is complete and before it replaces the target. */
  beforeRename?(): void
}

/** What one accepted write leaves behind. */
export interface WriteOutcome {
  readonly state: LayoutsState
  readonly hash: string
  readonly bytes: number
}

/** A deterministic YAML rendering of a validated document. */
export function serializeLayouts(layouts: LayoutsFile): string {
  const text = stringify(wireDocument(layouts), { lineWidth: 0 })
  return text.endsWith('\n') ? text : `${text}\n`
}

function sha256(text: string): string {
  return createHash('sha256').update(text, 'utf8').digest('hex')
}

/**
 * Validate and atomically replace the layouts file.
 * @param loader - the live loader whose state and path own the file.
 * @param raw - the panel's document in its YAML shape.
 * @param expectedHash - sha256 the caller read; a mismatch refuses the write.
 * @param hooks - test-only failure injection at the rename boundary.
 * @returns the re-read state and its hash.
 * @throws OntoshipError on invalid input, a conflict, or an I/O failure.
 */
export function writeLayouts(
  loader: LayoutsLoader,
  raw: unknown,
  expectedHash?: string,
  hooks: WriteHooks = {},
): WriteOutcome {
  // The schema is the only authority on a writable document: invalid input is
  // refused before a byte is staged.
  const validated = validateLayouts(raw)
  const text = serializeLayouts(validated)

  const current = loader.refresh()
  if (!current.ok) throw current.error
  if (expectedHash !== undefined && expectedHash !== current.hash) {
    throw new OntoshipError(
      'LAYOUTS_CONFLICT',
      `${current.path} changed since it was read; reload the panel and repeat the edit`,
      { expected: expectedHash, actual: current.hash },
    )
  }
  const observed = current.hash

  const target = current.path
  const mode = existsSync(target) ? statSync(target).mode : 0o644
  const temporary = join(dirname(target), `.${basename(target)}.${process.pid}.${randomBytes(8).toString('hex')}.tmp`)
  let staged = false
  try {
    writeFileSync(temporary, text, { encoding: 'utf8', mode })
    const fd = openSync(temporary, 'r')
    try {
      fsyncSync(fd)
    } finally {
      closeSync(fd)
    }
    hooks.beforeRename?.()
    // An external edit between the conflict check and the rename must not be
    // clobbered by this write.
    const live = sha256(readFileSync(target, 'utf8'))
    if (live !== observed) {
      throw new OntoshipError(
        'LAYOUTS_CONFLICT',
        `${target} changed while the edit was being written; reload the panel and repeat the edit`,
        { expected: observed, actual: live },
      )
    }
    renameSync(temporary, target)
    staged = true
  } finally {
    if (!staged) {
      try {
        unlinkSync(temporary)
      } catch (error) {
        if ((error as NodeJS.ErrnoException).code !== 'ENOENT') throw error
      }
    }
  }

  const next = loader.refresh()
  if (!next.ok) throw next.error
  return { state: next, hash: next.hash, bytes: Buffer.byteLength(text, 'utf8') }
}

/** A wire document of the current state, convenient for callers that edit it. */
export function documentOf(state: LayoutsState): WireDocument {
  if (!state.ok) throw state.error
  return wireDocument(state.layouts)
}