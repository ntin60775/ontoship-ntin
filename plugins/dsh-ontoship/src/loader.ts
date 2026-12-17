/**
 * The layouts loader: one file, one observation point. The live file
 * `$DSH_HOME/ontoship/layouts.yaml` is the only source: a missing file is the
 * calm "not configured" state, never an error and never a seed. The loader
 * only creates the data directory it watches, reads, validates and re-reads on
 * file changes. A broken file never falls back to the previous document: the
 * state carries the refusal, and every caller refuses loudly.
 */
import { existsSync, mkdirSync, readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { watch } from 'node:fs'
import { join } from 'node:path'
import { OntoshipError } from './errors.ts'
import { Journal } from './journal.ts'
import { validateLayouts } from './schema.ts'
import type { LayoutsFile, LayoutsState } from './types.ts'
import { parse } from 'yaml'

/** Options of {@link LayoutsLoader}. */
export interface LayoutsLoaderOptions {
  readonly dataDir: string
  readonly journal?: Journal
}

/** A state whose document has been read and validated. */
export type ConfiguredLayoutsState = Extract<LayoutsState, { ok: true }>

/** The stable refusal code of tools and skills while the layout is missing. */
export const LAYOUTS_NOT_CONFIGURED = 'LAYOUTS_NOT_CONFIGURED'

/** The named refusal before the operator creates the layout in the panel. */
export function layoutsNotConfiguredError(path: string): OntoshipError {
  return new OntoshipError(
    LAYOUTS_NOT_CONFIGURED,
    `раскладка не настроена: ${path}; создайте раскладку в панели «Раскладки Онтошип»`,
    { path },
  )
}

/** Refuse a missing layout; a broken one keeps its own loud error. */
export function refuseNotConfigured(state: LayoutsState): void {
  if (!state.ok && !state.configured) throw layoutsNotConfiguredError(state.path)
}

/** The ready state, narrowed for callers that need the hash and document. */
export function requireConfiguredState(state: LayoutsState): ConfiguredLayoutsState {
  if (state.ok) return state
  if (!state.configured) throw layoutsNotConfiguredError(state.path)
  throw state.error
}

/** The configured document, or the state's own refusal. */
export function requireLayoutsDocument(state: LayoutsState): LayoutsFile {
  return requireConfiguredState(state).layouts
}

/** Read, validate and observe the live `layouts.yaml`. */
export class LayoutsLoader {
  readonly dataDir: string
  readonly layoutsPath: string
  readonly journal: Journal
  private current: LayoutsState | undefined

  constructor(options: LayoutsLoaderOptions) {
    this.dataDir = options.dataDir
    this.layoutsPath = join(options.dataDir, 'layouts.yaml')
    this.journal = options.journal ?? new Journal(join(options.dataDir, 'routes.log'))
  }

  /** The last read state; reading the file is an explicit call. */
  get state(): LayoutsState | undefined {
    return this.current
  }

  /** The last read state, or a loud refusal when nothing was read yet. */
  requireState(): LayoutsState {
    if (this.current === undefined) {
      throw new OntoshipError('LAYOUTS_NOT_LOADED', `${this.layoutsPath} has not been read yet`)
    }
    return this.current
  }

  /**
   * Read the live file. A missing file is "not configured": the loader creates
   * no file, writes no journal line and does not seed anything.
   */
  load(): LayoutsState {
    try {
      // The watcher observes this directory; creating it does not create the
      // live file and keeps observation ready for the panel's first save.
      mkdirSync(this.dataDir, { recursive: true })
    } catch (error) {
      return this.fail('LAYOUTS_UNREADABLE', `cannot create ${this.dataDir}: ${message(error)}`)
    }
    return this.read()
  }

  /**
   * Re-read the live file. A file deleted after a read is "not configured"
   * again: the loader never re-creates it over the operator's deletion.
   */
  refresh(): LayoutsState {
    return this.read()
  }

  /**
   * Watch the data directory (rename-safe for a temp+rename write) and refresh
   * after a debounce. Returns the disposer that closes the watcher.
   */
  watch(onChange: (state: LayoutsState) => void, onError?: (error: Error) => void): () => void {
    let timer: ReturnType<typeof setTimeout> | undefined
    const watcher = watch(this.dataDir, { persistent: false }, (_event, filename) => {
      if (filename !== null && filename.toString() !== 'layouts.yaml') return
      if (timer !== undefined) clearTimeout(timer)
      timer = setTimeout(() => {
        timer = undefined
        onChange(this.refresh())
      }, 50)
    })
    watcher.on('error', (error) => {
      onError?.(error)
    })
    return () => {
      if (timer !== undefined) clearTimeout(timer)
      watcher.close()
    }
  }

  private read(): LayoutsState {
    if (!existsSync(this.layoutsPath)) return this.notConfigured()
    let raw: string
    try {
      raw = readFileSync(this.layoutsPath, 'utf8')
    } catch (error) {
      if (errnoOf(error) === 'ENOENT') return this.notConfigured()
      return this.fail('LAYOUTS_UNREADABLE', `cannot read ${this.layoutsPath}: ${message(error)}`)
    }
    const hash = createHash('sha256').update(raw, 'utf8').digest('hex')
    let parsed: unknown
    try {
      parsed = parse(raw)
    } catch (error) {
      return this.fail('LAYOUTS_YAML', `${this.layoutsPath} is not valid YAML: ${message(error)}`, { hash })
    }
    try {
      const layouts = validateLayouts(parsed)
      const state: LayoutsState = { ok: true, path: this.layoutsPath, hash, layouts }
      this.current = state
      return state
    } catch (error) {
      return this.failFrom(error, hash)
    }
  }

  private notConfigured(): LayoutsState {
    return this.store({ ok: false, configured: false, path: this.layoutsPath })
  }

  private fail(code: string, text: string, details: Record<string, unknown> = {}): LayoutsState {
    return this.store({
      ok: false,
      configured: true,
      path: this.layoutsPath,
      error: new OntoshipError(code, text, details),
    })
  }

  private failFrom(error: unknown, hash: string): LayoutsState {
    if (error instanceof OntoshipError) {
      return this.store({
        ok: false,
        configured: true,
        path: this.layoutsPath,
        error: new OntoshipError(error.code, error.message.replace(/^\[[^\]]+\] /, ''), { ...error.details, hash }),
      })
    }
    return this.fail('LAYOUTS_INVALID', message(error), { hash })
  }

  private store(state: LayoutsState): LayoutsState {
    this.current = state
    return state
  }
}

function errnoOf(error: unknown): string | undefined {
  return (error as NodeJS.ErrnoException | undefined)?.code
}

function message(error: unknown): string {
  return error instanceof Error ? error.message : String(error)
}
