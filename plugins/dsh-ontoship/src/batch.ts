/**
 * A batch pins the active layout and the file hash at its start, so an edit to
 * `layouts.yaml` never changes a run in flight: the next batch picks it up.
 *
 * TODO(delegation-presets#02, open — operator decision pending): the host
 * adapter opens a batch per agent turn (`turn/start` .. `turn/end`), while a
 * consilium run can span several turns and needs one pin for the whole run.
 * The seam is {@link BatchStore}: whichever boundary wins (turn, explicit run
 * open/close, or a host session boundary) changes only its callers in
 * `src/host.ts`; `openBatch` and the pinned {@link Batch} stay as they are.
 */
import { OntoshipError } from './errors.ts'
import type { LayoutsState } from './types.ts'

/** One fixed view of the layouts file for a run of spawns. */
export interface Batch {
  readonly id: string
  readonly layout: string
  readonly hash: string
  readonly openedAt: string
  readonly state: LayoutsState
}

/** Pin the current state. A broken file has no batch: the loader error is thrown. */
export function openBatch(state: LayoutsState, sequence: number, now: Date): Batch {
  if (!state.ok) throw state.error
  const layout = state.layouts.layouts.filter(entry => entry.active)[0]
  if (layout === undefined) throw new OntoshipError('NO_ACTIVE_LAYOUT', 'cannot open a batch without an active layout')
  return {
    id: `${layout.name}@${state.hash.slice(0, 12)}#${sequence}`,
    layout: layout.name,
    hash: state.hash,
    openedAt: now.toISOString(),
    state,
  }
}

/** Batches by session; a turn start replaces one, a turn end drops it. */
export class BatchStore {
  private readonly batches = new Map<string, Batch>()
  private sequence = 0

  open(sessionId: string, state: LayoutsState, now: Date): Batch {
    this.sequence += 1
    const batch = openBatch(state, this.sequence, now)
    this.batches.set(sessionId, batch)
    return batch
  }

  /** The session's pinned batch, opening one now when none was pinned. */
  getOrOpen(sessionId: string, state: LayoutsState, now: Date): Batch {
    return this.batches.get(sessionId) ?? this.open(sessionId, state, now)
  }

  get(sessionId: string): Batch | undefined {
    return this.batches.get(sessionId)
  }

  close(sessionId: string): void {
    this.batches.delete(sessionId)
  }
}