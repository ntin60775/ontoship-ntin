/**
 * A spawn batch is one run: an explicit `spawn_batch_begin` pins the active
 * layout and the file hash, `spawn_batch_end` closes it. An edit to
 * `layouts.yaml` between those calls changes neither a role route nor a pool
 * slot; the next batch picks the new document up. The pool cursor lives in the
 * batch, so the round-robin restarts with every run.
 */
import { OntoshipError } from './errors.ts'
import { requireLayoutsDocument } from './loader.ts'
import { activeLayout } from './schema.ts'
import type { LayoutsState } from './types.ts'

/** One fixed view of the layouts file for a run of spawns. */
export class Batch {
  readonly id: string
  readonly layout: string
  readonly hash: string
  readonly openedAt: string
  readonly state: LayoutsState
  private cursor = 0

  constructor(id: string, layout: string, hash: string, openedAt: string, state: LayoutsState) {
    this.id = id
    this.layout = layout
    this.hash = hash
    this.openedAt = openedAt
    this.state = state
  }

  /** Pool slots dealt in this batch. */
  get dealt(): number {
    return this.cursor
  }

  /** The route the next pool slot would use, without consuming the slot. */
  peekPoolRoute(): string {
    const pool = activeLayout(requireLayoutsDocument(this.state)).pool
    return pool[this.cursor % pool.length]!
  }

  /** Consume the peeked pool slot after the spawn succeeded. */
  commitPoolSlot(): void {
    this.cursor += 1
  }
}

/** Pin the current state. A broken file has no batch: the loader error is thrown. */
export function openBatch(state: LayoutsState, sequence: number, now: Date): Batch {
  const layouts = requireLayoutsDocument(state)
  if (!state.ok) throw new OntoshipError('LAYOUTS_NOT_LOADED', `${state.path} has not been read`)
  const layout = activeLayout(layouts)
  return new Batch(
    `${layout.name}@${state.hash.slice(0, 12)}#${sequence}`,
    layout.name,
    state.hash,
    now.toISOString(),
    state,
  )
}

/** Batches by the run's session; explicit begin/close only. */
export class BatchStore {
  private readonly batches = new Map<string, Batch>()
  private sequence = 0

  /** Open a run for this session; a second begin is refused. */
  open(sessionId: string, state: LayoutsState, now: Date): Batch {
    const existing = this.batches.get(sessionId)
    if (existing !== undefined) {
      throw new OntoshipError(
        'BATCH_ALREADY_OPEN',
        `batch "${existing.id}" is already open for this run; close it with spawn_batch_end before opening another`,
        { batch: existing.id },
      )
    }
    this.sequence += 1
    const batch = openBatch(state, this.sequence, now)
    this.batches.set(sessionId, batch)
    return batch
  }

  /** The open run of this session, or a refusal that names the missing begin. */
  require(sessionId: string): Batch {
    const batch = this.batches.get(sessionId)
    if (batch === undefined) {
      throw new OntoshipError(
        'BATCH_NOT_OPEN',
        'no open spawn batch: call spawn_batch_begin before spawn_role and spawn_batch_end after the run',
      )
    }
    return batch
  }

  /** Close the run; a close without a begin is refused. */
  close(sessionId: string): Batch {
    const batch = this.batches.get(sessionId)
    if (batch === undefined) {
      throw new OntoshipError('BATCH_NOT_OPEN', 'no open spawn batch to close; spawn_batch_end requires spawn_batch_begin')
    }
    this.batches.delete(sessionId)
    return batch
  }

  get(sessionId: string): Batch | undefined {
    return this.batches.get(sessionId)
  }
}