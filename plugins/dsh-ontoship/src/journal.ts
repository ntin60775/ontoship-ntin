/**
 * Append-only JSONL journal. Every line is one event; spawn lines carry the
 * four fields the ticket names: role, route, time, session.
 */
import { mkdirSync, appendFileSync } from 'node:fs'
import { dirname } from 'node:path'

/** The data directory's journal, created on first write. */
export class Journal {
  readonly path: string

  constructor(path: string) {
    this.path = path
  }

  /** Append one lossless-JSON line. Failures propagate: the caller refuses. */
  append(record: Record<string, unknown>): void {
    mkdirSync(dirname(this.path), { recursive: true })
    appendFileSync(this.path, `${JSON.stringify(record)}\n`, 'utf8')
  }
}