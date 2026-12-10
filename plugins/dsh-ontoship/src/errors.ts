/**
 * One typed refusal. Every failure path in the plugin throws this class, so a
 * caller and an evidence log see the same stable code and the same message.
 */
export class OntoshipError extends Error {
  /** Stable machine-readable refusal code. */
  readonly code: string
  /** Structured facts a caller may act on, such as peak-window bounds. */
  readonly details: Readonly<Record<string, unknown>>

  constructor(code: string, message: string, details: Record<string, unknown> = {}) {
    super(`[${code}] ${message}`)
    this.name = 'OntoshipError'
    this.code = code
    this.details = details
  }
}