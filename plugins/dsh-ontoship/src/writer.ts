/**
 * The one write path of `layouts.yaml`. A document is validated with the same
 * schema that reads the file, then only the values that differ are spliced into
 * the parsed YAML document, so comments and untouched formatting survive. The
 * rendered document is validated again, written to a sibling temporary file,
 * fsynced and renamed over the target under a sibling lock file. A validation
 * refusal, a concurrent external edit, a held lock or a failure before the
 * rename leaves the original file untouched; no caller ever sees half a
 * document. A semantically unchanged document is not rewritten at all: the
 * original bytes are returned byte for byte.
 */
import {
  closeSync,
  existsSync,
  fsyncSync,
  mkdirSync,
  openSync,
  readFileSync,
  renameSync,
  statSync,
  unlinkSync,
  writeFileSync,
} from 'node:fs'
import { createHash, randomBytes } from 'node:crypto'
import { basename, dirname, join } from 'node:path'
import {
  isMap,
  isScalar,
  isSeq,
  parse,
  parseDocument,
  stringify,
  type Document,
  type YAMLMap,
  type YAMLSeq,
} from 'yaml'
import { OntoshipError } from './errors.ts'
import { requireLayoutsDocument, type LayoutsLoader } from './loader.ts'
import { validateLayouts } from './schema.ts'
import type { LayoutsFile, LayoutsState } from './types.ts'
import { wireDocument, type WireDocument } from './wire.ts'

/** Failure-injection point of the atomic write, used by the atomicity test. */
export interface WriteHooks {
  /** Runs after the temporary file is complete and before it replaces the target. */
  beforeRename?(): void
  /** Runs instead of `fsyncSync` on the staged file, so a test can observe the sync. */
  fsync?(fd: number): void
}

/** What one accepted write leaves behind. */
export interface WriteOutcome {
  readonly state: LayoutsState
  readonly hash: string
  readonly bytes: number
}

/** A lock older than this is considered abandoned and removed. */
export const LAYOUTS_LOCK_STALE_MS = 30_000

/** The sibling lock file that guards one layouts write. */
export function layoutsLockPath(target: string): string {
  return join(dirname(target), `.${basename(target)}.lock`)
}

interface LockHandle {
  readonly path: string
  release(): void
}

function ioMessage(error: unknown): string {
  return error instanceof Error ? error.message : String(error)
}

function errnoOf(error: unknown): string | undefined {
  return (error as NodeJS.ErrnoException | undefined)?.code
}

function lockAgeMs(path: string): number | undefined {
  try {
    return Date.now() - statSync(path).mtimeMs
  } catch (error) {
    if (errnoOf(error) === 'ENOENT') return undefined
    throw new OntoshipError('LAYOUTS_LOCK_FAILED', `cannot inspect the layouts lock ${path}: ${ioMessage(error)}`)
  }
}

/**
 * Exclusively create the sibling lock file. A lock older than
 * {@link LAYOUTS_LOCK_STALE_MS} is removed once and creation is retried; a
 * younger lock is a loud refusal, never a silent wait.
 */
export function acquireLayoutsLock(target: string): LockHandle {
  const path = layoutsLockPath(target)
  for (let attempt = 0; attempt < 3; attempt++) {
    try {
      const fd = openSync(path, 'wx', 0o600)
      try {
        writeFileSync(fd, `${JSON.stringify({ pid: process.pid, at: new Date().toISOString() })}\n`, 'utf8')
      } finally {
        closeSync(fd)
      }
      return {
        path,
        release() {
          try {
            unlinkSync(path)
          } catch (error) {
            if (errnoOf(error) !== 'ENOENT') {
              throw new OntoshipError('LAYOUTS_LOCK_FAILED', `cannot release the layouts lock ${path}: ${ioMessage(error)}`)
            }
          }
        },
      }
    } catch (error) {
      if (errnoOf(error) !== 'EEXIST') {
        throw new OntoshipError('LAYOUTS_LOCK_FAILED', `cannot create the layouts lock ${path}: ${ioMessage(error)}`)
      }
      const age = lockAgeMs(path)
      if (age === undefined) continue
      if (age > LAYOUTS_LOCK_STALE_MS) {
        try {
          unlinkSync(path)
        } catch (removal) {
          if (errnoOf(removal) !== 'ENOENT') {
            throw new OntoshipError(
              'LAYOUTS_LOCK_FAILED',
              `cannot remove the stale layouts lock ${path} (age ${Math.round(age / 1000)}s): ${ioMessage(removal)}`,
            )
          }
        }
        continue
      }
      let holder = ''
      try {
        const record = JSON.parse(readFileSync(path, 'utf8')) as { pid?: unknown }
        if (typeof record.pid === 'number') holder = `, holder pid ${record.pid}`
      } catch {
        holder = ''
      }
      throw new OntoshipError(
        'LAYOUTS_LOCKED',
        `${target} is being written by another process (lock ${path}, age ${Math.round(age / 1000)}s${holder}); `
          + `a lock older than ${LAYOUTS_LOCK_STALE_MS / 1000}s is removed automatically, otherwise retry after the writer stops`,
        { lock: path, ageMs: age, staleAfterMs: LAYOUTS_LOCK_STALE_MS },
      )
    }
  }
  throw new OntoshipError(
    'LAYOUTS_LOCKED',
    `cannot acquire the layouts lock ${path}; another writer keeps recreating it, retry after it stops`,
    { lock: path },
  )
}

/** A deterministic YAML rendering of a validated document. */
export function serializeLayouts(layouts: LayoutsFile): string {
  const text = stringify(wireDocument(layouts), { lineWidth: 0 })
  return text.endsWith('\n') ? text : `${text}\n`
}

function sha256(text: string): string {
  return createHash('sha256').update(text, 'utf8').digest('hex')
}

function sameWire(a: unknown, b: unknown): boolean {
  return JSON.stringify(a) === JSON.stringify(b)
}

function isPlainObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function isNamedObject(value: unknown): value is { readonly name: string } {
  return isPlainObject(value) && typeof value.name === 'string' && value.name.length > 0
}

function nodeName(node: unknown): string | undefined {
  if (!isMap(node)) return undefined
  for (const pair of node.items) {
    if (isScalar(pair.key) && pair.key.value === 'name' && isScalar(pair.value) && typeof pair.value.value === 'string') {
      return pair.value.value
    }
  }
  return undefined
}

/**
 * AST edits used only when the source keeps its shape and a value can be
 * spliced textually. Each edit replaces one byte range, so every untouched
 * line, comment and spacing stays exactly as the operator wrote it.
 */
interface TextEdit {
  readonly start: number
  readonly end: number
  readonly text: string
}

function rangeOf(node: unknown): readonly [number, number, number] | undefined {
  const range = (node as { readonly range?: readonly [number, number, number] } | undefined)?.range
  return range === undefined ? undefined : range
}

function lineStart(text: string, offset: number): number {
  return text.lastIndexOf('\n', offset - 1) + 1
}

function lineEnd(text: string, offset: number): number {
  const newline = text.indexOf('\n', offset)
  return newline === -1 ? text.length : newline
}

function scalarSource(value: unknown): string {
  const rendered = stringify(value, { lineWidth: 0 }).trimEnd()
  return rendered.length === 0 ? 'null' : rendered
}

function flowSource(value: readonly unknown[]): string {
  return stringify(value, { flow: true, flowCollectionPadding: false, lineWidth: 0 }).trimEnd()
}

function mapPair(map: YAMLMap, key: string): (typeof map.items)[number] | undefined {
  return map.items.find(item => isScalar(item.key) && item.key.value === key)
}

function mapNode(value: unknown): boolean {
  return isMap(value) || isSeq(value)
}

/** Fallback AST rendering: used only for structural shapes the panel cannot
 * edit in place (adding a route or a layout, block scalar lists). Comments are
 * carried by the parser; the rendered document is validated by the caller. */
function syncMap(doc: Document, map: YAMLMap, current: Record<string, unknown>, next: Record<string, unknown>): void {
  for (const key of Object.keys(next)) {
    const pair = mapPair(map, key)
    if (pair === undefined) {
      map.set(key, next[key])
      continue
    }
    pair.value = syncChild(doc, pair.value, current[key], next[key]) as typeof pair.value
  }
  for (const key of Object.keys(current)) {
    if (Object.hasOwn(next, key)) continue
    map.delete(key)
  }
}

function syncSeq(doc: Document, seq: YAMLSeq, current: readonly unknown[], next: readonly unknown[]): void {
  const named = current.length > 0 && next.length > 0 && current.every(isNamedObject) && next.every(isNamedObject)
  if (named) {
    const existing = new Map<string, { node: unknown; value: Record<string, unknown> }>()
    for (const node of seq.items) {
      const name = nodeName(node)
      if (name === undefined) continue
      const value = current.find(item => isNamedObject(item) && item.name === name)
      if (value !== undefined) existing.set(name, { node, value })
    }
    // A renamed entry has no name to match, but its comments hang on the node
    // at the same position: reuse that node when its old name left the list,
    // so a rename carries the operator's comments instead of dropping them.
    const nextNames = new Set(next.map(item => (item as { readonly name: string }).name))
    const used = new Set<unknown>()
    const ordered: unknown[] = []
    for (const [index, item] of next.entries()) {
      const name = (item as { readonly name: string }).name
      const found = existing.get(name)
      if (found !== undefined) {
        used.add(found.node)
        ordered.push(syncChild(doc, found.node, found.value, item))
        existing.delete(name)
        continue
      }
      const positionedNode = seq.items[index]
      const positionedValue = current[index]
      if (
        positionedNode !== undefined
        && !used.has(positionedNode)
        && isNamedObject(positionedValue)
        && nodeName(positionedNode) === positionedValue.name
        && !nextNames.has(positionedValue.name)
      ) {
        used.add(positionedNode)
        ordered.push(syncChild(doc, positionedNode, positionedValue, item))
        continue
      }
      ordered.push(doc.createNode(item))
    }
    seq.items = ordered as YAMLSeq['items']
    return
  }
  for (let index = 0; index < next.length; index++) {
    if (index >= seq.items.length) {
      seq.items.push(doc.createNode(next[index]) as YAMLSeq['items'][number])
      continue
    }
    seq.items[index] = syncChild(doc, seq.items[index], current[index], next[index]) as YAMLSeq['items'][number]
  }
  if (seq.items.length > next.length) seq.items.splice(next.length)
}

function syncChild(doc: Document, node: unknown, current: unknown, next: unknown): unknown {
  if (Array.isArray(next)) {
    if (!isSeq(node)) return doc.createNode(next)
    syncSeq(doc, node, Array.isArray(current) ? current : [], next)
    return node
  }
  if (isPlainObject(next)) {
    if (!isMap(node)) return doc.createNode(next)
    syncMap(doc, node, isPlainObject(current) ? current : {}, next)
    return node
  }
  if (isScalar(node)) {
    if (!sameWire(current ?? null, next ?? null)) node.value = next
    return node
  }
  return doc.createNode(next)
}

/**
 * Collect byte-range edits for every changed value. A shape that cannot be
 * patched in place (a named list grows or shrinks, a block scalar list changes
 * length) marks the whole render as structural, and the AST fallback carries
 * the comments instead.
 */
function collectEdits(
  text: string,
  map: YAMLMap,
  current: Record<string, unknown>,
  next: Record<string, unknown>,
  edits: TextEdit[],
  structural: () => void,
): void {
  for (const key of Object.keys(next)) {
    const pair = mapPair(map, key)
    const nextValue = next[key]
    if (pair === undefined) {
      if (map.flow === true || mapNode(nextValue)) {
        structural()
        return
      }
      const last = map.items.at(-1)
      const lastKeyRange = last === undefined ? undefined : rangeOf(last.key)
      const lastValueRange = last === undefined ? undefined : rangeOf(last.value)
      if (last === undefined || lastKeyRange === undefined) {
        structural()
        return
      }
      const keyIndent = text.slice(lineStart(text, lastKeyRange[0]), lastKeyRange[0])
      const valueEnd = lastValueRange?.[1] ?? lastKeyRange[1]
      // `valueEnd` is exclusive: a node ending the line sits one byte before the
      // newline, so the line ends at the last character, not after the next line.
      const endOfLine = lineEnd(text, Math.max(0, valueEnd - 1))
      const rendered = Array.isArray(nextValue) ? flowSource(nextValue) : scalarSource(nextValue)
      const line = `${keyIndent}${key}: ${rendered}`
      if (endOfLine === text.length) {
        edits.push({ start: text.length, end: text.length, text: `\n${line}` })
      } else {
        edits.push({ start: endOfLine + 1, end: endOfLine + 1, text: `${line}\n` })
      }
      continue
    }
    collectChildEdits(text, pair.value, current[key], nextValue, edits, structural)
  }
  for (const key of Object.keys(current)) {
    if (Object.hasOwn(next, key)) continue
    const pair = mapPair(map, key)
    if (pair === undefined) continue
    if (map.flow === true) {
      structural()
      return
    }
    const keyRange = rangeOf(pair.key)
    const valueRange = rangeOf(pair.value)
    if (keyRange === undefined) {
      structural()
      return
    }
    let start = lineStart(text, keyRange[0])
    const keyIndent = text.slice(start, keyRange[0])
    // A comment directly above an entry travels with it.
    while (start > 0) {
      const previousEnd = start - 1
      const previousStart = lineStart(text, previousEnd)
      const previous = text.slice(previousStart, previousEnd)
      if (previous.startsWith(keyIndent) && previous.trimStart().startsWith('#')) {
        start = previousStart
      } else {
        break
      }
    }
    const end = lineEnd(text, valueRange?.[1] ?? keyRange[1])
    edits.push({ start, end: end < text.length ? end + 1 : end, text: '' })
  }
}

function collectChildEdits(
  text: string,
  node: unknown,
  current: unknown,
  next: unknown,
  edits: TextEdit[],
  structural: () => void,
): void {
  if (sameWire(current ?? null, next ?? null)) return
  if (Array.isArray(next)) {
    if (!isSeq(node)) {
      structural()
      return
    }
    const currentList = Array.isArray(current) ? current : []
    const named = currentList.length > 0 && next.length > 0
      && currentList.every(isNamedObject) && next.every(isNamedObject)
    if (named) {
      const currentNames = currentList.map(item => (item as { readonly name: string }).name)
      const nextNames = next.map(item => (item as { readonly name: string }).name)
      if (currentNames.length !== nextNames.length || currentNames.some((name, index) => name !== nextNames[index])) {
        structural()
        return
      }
      next.forEach((item, index) => {
        collectChildEdits(text, (node as YAMLSeq).items[index], currentList[index], item, edits, structural)
      })
      return
    }
    if (currentList.length === next.length) {
      next.forEach((item, index) => {
        collectChildEdits(text, (node as YAMLSeq).items[index], currentList[index], item, edits, structural)
      })
      return
    }
    const range = rangeOf(node)
    if ((node as YAMLSeq).flow === true && range !== undefined) {
      edits.push({ start: range[0], end: range[1], text: flowSource(next) })
      return
    }
    structural()
    return
  }
  if (isPlainObject(next)) {
    if (!isMap(node)) {
      structural()
      return
    }
    collectEdits(text, node, isPlainObject(current) ? current : {}, next, edits, structural)
    return
  }
  if (isScalar(node)) {
    const range = rangeOf(node)
    if (range === undefined) {
      structural()
      return
    }
    edits.push({ start: range[0], end: range[1], text: scalarSource(next) })
    return
  }
  structural()
}

/**
 * Splice the changed values of `next` into the parsed `text`, keeping every
 * comment and every untouched line byte for byte. A structure the panel cannot
 * express as a value splice is rendered from the AST instead, which still keeps
 * the comments. The result is re-read and compared with `next` before it is
 * returned: a rendering that would change something else is a loud refusal,
 * never a write.
 */
export function renderLayouts(text: string, next: WireDocument): string {
  const parsed = parseDocument(text)
  if (parsed.errors.length > 0) {
    throw new OntoshipError('LAYOUTS_YAML', `cannot preserve comments in a document that does not parse: ${parsed.errors[0]!.message}`)
  }
  if (!isMap(parsed.contents)) {
    throw new OntoshipError('LAYOUTS_YAML', 'cannot preserve comments: the layouts document is not a YAML mapping')
  }
  const current = validateLayouts(parse(text))
  const currentWire = wireDocument(current) as unknown as Record<string, unknown>
  const nextWire = next as unknown as Record<string, unknown>
  const edits: TextEdit[] = []
  let structural = false
  collectEdits(text, parsed.contents, currentWire, nextWire, edits, () => { structural = true })

  let rendered: string
  if (structural) {
    syncMap(parsed, parsed.contents, currentWire, nextWire)
    rendered = parsed.toString({ flowCollectionPadding: false, lineWidth: 0 })
  } else {
    const ordered = [...edits].sort((left, right) => left.start - right.start)
    for (let index = 1; index < ordered.length; index++) {
      if (ordered[index]!.start < ordered[index - 1]!.end) {
        throw new OntoshipError('LAYOUTS_RENDER', 'overlapping comment-preserving edits; nothing was written')
      }
    }
    rendered = text
    for (const edit of [...ordered].reverse()) {
      rendered = rendered.slice(0, edit.start) + edit.text + rendered.slice(edit.end)
    }
  }
  // Preserve the file's own trailing-newline convention.
  if (!text.endsWith('\n') && rendered.endsWith('\n')) rendered = rendered.slice(0, -1)
  const check = wireDocument(validateLayouts(parse(rendered)))
  if (!sameWire(check, next)) {
    throw new OntoshipError(
      'LAYOUTS_RENDER',
      'the comment-preserving rendering did not reproduce the requested document; nothing was written',
    )
  }
  return rendered
}

/**
 * Stage one complete temporary file next to the target, fsync it, run the
 * test hook, check the live condition and rename it into place. A refusal or
 * failure before the rename leaves the target untouched and removes the
 * staging file.
 */
function stageAndRename(
  target: string,
  text: string,
  mode: number,
  hooks: WriteHooks,
  checkLive: () => void,
): void {
  const temporary = join(dirname(target), `.${basename(target)}.${process.pid}.${randomBytes(8).toString('hex')}.tmp`)
  let staged = false
  try {
    writeFileSync(temporary, text, { encoding: 'utf8', mode })
    const fd = openSync(temporary, 'r')
    try {
      const sync = hooks.fsync ?? fsyncSync
      sync(fd)
    } finally {
      closeSync(fd)
    }
    hooks.beforeRename?.()
    checkLive()
    renameSync(temporary, target)
    staged = true
  } finally {
    if (!staged) {
      try {
        unlinkSync(temporary)
      } catch (error) {
        if (errnoOf(error) !== 'ENOENT') throw error
      }
    }
  }
}

/**
 * Validate and atomically write the layouts file.
 * @param loader - the live loader whose state and path own the file.
 * @param raw - the panel's document in its YAML shape.
 * @param expectedHash - sha256 the caller read; a mismatch refuses the write.
 *   Omitted means the panel's first save: the file must not exist yet, so a
 *   file that appeared meanwhile is a conflict, never overwritten.
 * @param hooks - test-only failure injection at the rename boundary.
 * @returns the re-read state and its hash.
 * @throws OntoshipError on invalid input, a conflict, a held lock, or an I/O failure.
 */
export function writeLayouts(
  loader: LayoutsLoader,
  raw: unknown,
  expectedHash?: string,
  hooks: WriteHooks = {},
): WriteOutcome {
  // The schema is the only authority on a writable document: invalid input is
  // refused before a byte is staged or the data directory is created.
  const validated = validateLayouts(raw)
  const next = wireDocument(validated)

  const target = loader.layoutsPath
  if (expectedHash === undefined) {
    // The first save creates the data directory when needed.
    mkdirSync(dirname(target), { recursive: true })
  }
  // The lock covers the hash check, the staging write and the rename: a second
  // writer is refused instead of racing this one.
  const lock = acquireLayoutsLock(target)
  try {
    if (expectedHash === undefined) {
      if (existsSync(target)) {
        throw new OntoshipError(
          'LAYOUTS_CONFLICT',
          `${target} appeared since the panel was opened; reload the panel and repeat the edit`,
          { actual: sha256(readFileSync(target, 'utf8')) },
        )
      }
      const text = serializeLayouts(validated)
      const check = wireDocument(validateLayouts(parse(text)))
      if (!sameWire(check, next)) {
        throw new OntoshipError(
          'LAYOUTS_RENDER',
          'the serialized layouts did not reproduce the requested document; nothing was written',
        )
      }
      stageAndRename(target, text, 0o644, hooks, () => {
        if (existsSync(target)) {
          throw new OntoshipError(
            'LAYOUTS_CONFLICT',
            `${target} appeared while the first layouts were being written; reload the panel and repeat the edit`,
            { actual: sha256(readFileSync(target, 'utf8')) },
          )
        }
      })
      const after = loader.refresh()
      if (!after.ok) {
        if (!after.configured) {
          throw new OntoshipError(
            'LAYOUTS_CONFLICT',
            `${target} disappeared immediately after the write; reload the panel and repeat the edit`,
          )
        }
        throw after.error
      }
      return { state: after, hash: after.hash, bytes: Buffer.byteLength(text, 'utf8') }
    }

    const current = loader.refresh()
    if (!current.ok) {
      if (!current.configured) {
        throw new OntoshipError(
          'LAYOUTS_CONFLICT',
          `${target} disappeared since it was read; reload the panel and repeat the edit`,
          { expected: expectedHash },
        )
      }
      throw current.error
    }
    if (expectedHash !== current.hash) {
      throw new OntoshipError(
        'LAYOUTS_CONFLICT',
        `${current.path} changed since it was read; reload the panel and repeat the edit`,
        { expected: expectedHash, actual: current.hash },
      )
    }
    const observed = current.hash
    const before = readFileSync(target, 'utf8')
    if (sha256(before) !== observed) {
      throw new OntoshipError(
        'LAYOUTS_CONFLICT',
        `${target} changed while the write was starting; reload the panel and repeat the edit`,
        { expected: observed, actual: sha256(before) },
      )
    }

    if (sameWire(next, wireDocument(current.layouts))) {
      // No semantic change: the panel gets the current state and the file keeps
      // its exact bytes, comments and formatting included.
      return { state: current, hash: current.hash, bytes: Buffer.byteLength(before, 'utf8') }
    }

    const text = renderLayouts(before, next)
    const mode = statSync(target).mode
    stageAndRename(target, text, mode, hooks, () => {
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
    })

    const after = loader.refresh()
    if (!after.ok) {
      if (!after.configured) {
        throw new OntoshipError(
          'LAYOUTS_CONFLICT',
          `${target} disappeared immediately after the write; reload the panel and repeat the edit`,
        )
      }
      throw after.error
    }
    return { state: after, hash: after.hash, bytes: Buffer.byteLength(text, 'utf8') }
  } finally {
    lock.release()
  }
}

/** A wire document of the current state, convenient for callers that edit it. */
export function documentOf(state: LayoutsState): WireDocument {
  return wireDocument(requireLayoutsDocument(state))
}