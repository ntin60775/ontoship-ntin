/** Typed calls from the panel to the Host's layouts channel. */
import type { PanelSnapshot } from '../src/panel.ts'
import { PANEL_CHANNEL, PANEL_READ, PANEL_WRITE } from '../src/protocol.ts'

/** The slice of the Client Connection service the panel needs. */
export interface ConnectionLike {
  readonly state: { getSnapshot(): string | undefined }
  readonly rpc: {
    call(
      channel: string,
      endpoint: string,
      payload: unknown,
      signal?: AbortSignal,
    ): Promise<
      | { readonly ok: true; readonly value: unknown }
      | { readonly ok: false; readonly error: { readonly code: string; readonly message: string; readonly details: object } }
    >
  }
}

/** A refused call, carrying the Host's stable code, message and details. */
export class PanelError extends Error {
  readonly code: string
  /** Structured facts of the refusal, such as the schema's violation sentences. */
  readonly details: unknown

  constructor(code: string, message: string, details?: unknown) {
    super(message)
    this.name = 'PanelError'
    this.code = code
    this.details = details
  }
}

function unwrap<T>(result: Awaited<ReturnType<ConnectionLike['rpc']['call']>>): T {
  if (!result.ok) throw new PanelError(result.error.code, result.error.message, result.error.details)
  return result.value as T
}

/** Read model and write call of the layouts panel. */
export interface PanelApi {
  read(signal?: AbortSignal): Promise<PanelSnapshot>
  write(document: unknown, expectedHash?: string, signal?: AbortSignal): Promise<PanelSnapshot>
}

/** Bind the panel API to the live Connection service. */
export function createPanelApi(connection: ConnectionLike): PanelApi {
  return {
    async read(signal) {
      if (connection.state.getSnapshot() !== 'connected') {
        throw new PanelError('PANEL_OFFLINE', 'нет соединения с хостом DSH')
      }
      return unwrap<PanelSnapshot>(await connection.rpc.call(PANEL_CHANNEL, PANEL_READ, {}, signal))
    },
    async write(document, expectedHash, signal) {
      if (connection.state.getSnapshot() !== 'connected') {
        throw new PanelError('PANEL_OFFLINE', 'нет соединения с хостом DSH')
      }
      const payload = expectedHash === undefined ? { document } : { document, expectedHash }
      return unwrap<PanelSnapshot>(await connection.rpc.call(PANEL_CHANNEL, PANEL_WRITE, payload, signal))
    },
  }
}