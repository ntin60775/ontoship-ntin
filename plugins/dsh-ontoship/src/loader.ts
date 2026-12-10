/**
 * The layouts loader: one file, one observation point. On the first start it
 * seeds `layouts.yaml` from the shipped example and records that in the
 * journal; afterwards it only reads, validates and re-reads on file changes.
 * A broken file never falls back to the previous document: the state carries
 * the refusal, and every caller refuses loudly.
 */
import { copyFileSync, existsSync, mkdirSync, readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { watch } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { OntoshipError } from './errors.ts'
import { Journal } from './journal.ts'
import { systemClock, type Clock } from './peak.ts'
import { validateLayouts } from './schema.ts'
import type { LayoutsState } from './types.ts'
import { parse } from 'yaml'

/** Options of {@link LayoutsLoader}. */
export interface LayoutsLoaderOptions {
  readonly dataDir: string
  readonly examplePath: string
  readonly clock?: Clock
  readonly journal?: Journal
}

/** Read, seed, validate and observe `layouts.yaml`. */
export class LayoutsLoader {
  readonly dataDir: string
  readonly layoutsPath: string
  readonly journal: Journal
  private readonly examplePath: string
  private readonly clock: Clock
  private current: LayoutsState | undefined

  constructor(options: LayoutsLoaderOptions) {
    this.dataDir = options.dataDir
    this.examplePath = options.examplePath
    this.layoutsPath = join(options.dataDir, 'layouts.yaml')
    this.clock = options.clock ?? systemClock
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
   * First start: seed from the shipped example when the file is missing, then
   * read it. A seed is recorded in `routes.log` before the document is used.
   */
  load(): LayoutsState {
    try {
      mkdirSync(this.dataDir, { recursive: true })
    } catch (error) {
      return this.fail('LAYOUTS_UNREADABLE', `cannot create ${this.dataDir}: ${message(error)}`)
    }
    if (!existsSync(this.layoutsPath)) {
      if (!existsSync(this.examplePath)) {
        return this.fail('LAYOUTS_EXAMPLE_MISSING', `shipped example is missing: ${this.examplePath}`)
      }
      try {
        copyFileSync(this.examplePath, this.layoutsPath)
      } catch (error) {
        return this.fail('LAYOUTS_SEED_FAILED', `cannot seed ${this.layoutsPath} from ${this.examplePath}: ${message(error)}`)
      }
      try {
        this.journal.append({
          event: 'layouts_seeded',
          time: this.clock.now().toISOString(),
          path: this.layoutsPath,
          source: this.examplePath,
        })
      } catch (error) {
        return this.fail('JOURNAL_FAILED', `layouts.yaml was seeded but the journal append failed: ${message(error)}`)
      }
    }
    return this.read()
  }

  /**
   * Re-read an existing file. A missing file after the first start is a loud
   * refusal: the plugin does not silently re-seed over an operator's deletion.
   */
  refresh(): LayoutsState {
    if (!existsSync(this.layoutsPath)) {
      return this.fail('LAYOUTS_MISSING', `${this.layoutsPath} disappeared; restore it or delete the plugin's data directory to re-seed`)
    }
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
    let raw: string
    try {
      raw = readFileSync(this.layoutsPath, 'utf8')
    } catch (error) {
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

  private fail(code: string, text: string, details: Record<string, unknown> = {}): LayoutsState {
    return this.store({ ok: false, path: this.layoutsPath, error: new OntoshipError(code, text, details) })
  }

  private failFrom(error: unknown, hash: string): LayoutsState {
    if (error instanceof OntoshipError) {
      return this.store({
        ok: false,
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

function message(error: unknown): string {
  return error instanceof Error ? error.message : String(error)
}

/** The example shipped inside the package. */
export function shippedExamplePath(moduleUrl: string = import.meta.url): string {
  return join(dirname(fileURLToPath(moduleUrl)), '..', 'layouts.example.yaml')
}