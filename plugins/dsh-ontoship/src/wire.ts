/**
 * The YAML-facing shape of a layouts document. The schema normalizes the file
 * into camelCase objects; the panel works on this snake_case form and the
 * writer turns it back into YAML, so the panel and a hand edit speak the same
 * document.
 */
import type { LayoutsFile, Layout, PeakWindow, Route } from './types.ts'

/** One route as the YAML document spells it. */
export interface WireRoute {
  readonly name: string
  readonly provider: string
  readonly model: string
  readonly effort: string
  readonly family: string
  readonly peak: string
  readonly peak_target?: string
  readonly peak_windows?: readonly string[]
}

/** One layout as the YAML document spells it. */
export interface WireLayout {
  readonly name: string
  readonly active: boolean
  readonly purpose?: string
  readonly pool: readonly string[]
  readonly roles: Readonly<Record<string, string | null>>
}

/** One peak window as the YAML document spells it. */
export interface WirePeakWindow {
  readonly name: string
  readonly timezone: string
  readonly weekdays: readonly string[]
  readonly start: string
  readonly end: string
}

/** The whole `layouts.yaml` document the panel reads and writes. */
export interface WireDocument {
  readonly version: 1
  readonly peak_windows: readonly WirePeakWindow[]
  readonly routes: readonly WireRoute[]
  readonly layouts: readonly WireLayout[]
}

function wireRoute(route: Route): WireRoute {
  return {
    name: route.name,
    provider: route.provider,
    model: route.model,
    effort: route.effort,
    family: route.family,
    peak: route.peak,
    ...route.peakTarget === undefined ? {} : { peak_target: route.peakTarget },
    ...route.peakWindows === undefined ? {} : { peak_windows: [...route.peakWindows] },
  }
}

function wireLayout(layout: Layout): WireLayout {
  const roles: Record<string, string | null> = {}
  for (const role of Object.keys(layout.roles).sort()) roles[role] = layout.roles[role] ?? null
  return {
    name: layout.name,
    active: layout.active,
    pool: [...layout.pool],
    roles,
    // Last, so the key order of this projection matches the file the panel
    // writes: a newly added key is appended after the layout's `roles` block.
    ...layout.purpose === undefined ? {} : { purpose: layout.purpose },
  }
}

function wireWindow(window: PeakWindow): WirePeakWindow {
  return {
    name: window.name,
    timezone: window.timezone,
    weekdays: [...window.weekdays],
    start: window.start,
    end: window.end,
  }
}

/** Project the normalized document back onto its YAML shape. */
export function wireDocument(layouts: LayoutsFile): WireDocument {
  return {
    version: 1,
    peak_windows: layouts.peakWindows.map(wireWindow),
    routes: layouts.routes.map(wireRoute),
    layouts: layouts.layouts.map(wireLayout),
  }
}