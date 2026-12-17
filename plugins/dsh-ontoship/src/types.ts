/** The three peak values a route may carry (decision 9 of the unit plan). */
export type PeakMode = 'normal' | 'route' | 'wait'

/** One named route: provider + model + effort, with an optional peak twin. */
export interface Route {
  readonly name: string
  readonly provider: string
  readonly model: string
  readonly effort: string
  readonly family: string
  readonly peak: PeakMode
  /** Route to use during a peak window; present exactly when `peak` is `route`. */
  readonly peakTarget?: string
  /**
   * Windows where this route's peak rule applies, by window name. Absent means
   * every peak window of the file. Present and empty is refused by the schema.
   */
  readonly peakWindows?: readonly string[]
}

/**
 * `role -> route` table. A `null` entry is a declared role with no route: the
 * layout does not cover it, and `roles_check` reports it as a gap instead of
 * silently dropping the role.
 */
export interface Layout {
  readonly name: string
  readonly active: boolean
  /** One line in the operator's words: when to choose this layout. */
  readonly purpose?: string
  readonly pool: readonly string[]
  readonly roles: Readonly<Record<string, string | null>>
}

/** A recurring peak window in the time zone of the provider's price list. */
export interface PeakWindow {
  readonly name: string
  readonly timezone: string
  readonly weekdays: readonly string[]
  readonly start: string
  readonly end: string
}

/** The whole `layouts.yaml` document. */
export interface LayoutsFile {
  readonly version: 1
  readonly peakWindows: readonly PeakWindow[]
  readonly routes: readonly Route[]
  readonly layouts: readonly Layout[]
}

/**
 * Result of reading the layouts file: parsed data, the calm "not configured"
 * state of a missing file, or the loud failure of a broken one.
 */
export type LayoutsState =
  | {
    readonly ok: true
    readonly path: string
    readonly hash: string
    readonly layouts: LayoutsFile
  }
  | {
    readonly ok: false
    readonly configured: false
    readonly path: string
  }
  | {
    readonly ok: false
    readonly configured: true
    readonly path: string
    readonly error: import('./errors.ts').OntoshipError
  }

/** A live model catalog, as much of it as the plugin needs. */
export interface ModelCatalog {
  listModels(provider: string): Promise<readonly { id: string }[]>
}