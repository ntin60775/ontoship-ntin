/**
 * The panel's read model: one serializable snapshot of the layouts file plus
 * the peak state at the moment of reading. The panel never derives the file
 * itself; it renders this snapshot and sends a whole document back through the
 * one write path.
 */
import { OntoshipError } from './errors.ts'
import { activePeakWindow, formatInZone, nextPeakWindow, zonedParts, zonedTimeToUtc } from './peak.ts'
import type { LayoutsState, PeakWindow } from './types.ts'
import { wireDocument, type WireDocument } from './wire.ts'

/** One peak occurrence as the panel shows it. */
export interface PanelPeak {
  readonly name: string
  readonly opensAt: string
  readonly closesAt: string
}

/** The read model served by `layouts/read` and returned after a write. */
export interface PanelSnapshot {
  readonly profile: string
  readonly path: string
  /** False while the live file is absent; the draft starts from an empty document. */
  readonly configured: boolean
  readonly hash: string
  readonly now: string
  readonly layout: string
  readonly document: WireDocument
  readonly peakText: string
  readonly displayZone: string
  readonly activePeak: PanelPeak | null
  readonly nextPeak: PanelPeak | null
}

const WEEK_ORDER = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'] as const
const WEEK_LABEL: Readonly<Record<string, string>> = {
  mon: 'Пн', tue: 'Вт', wed: 'Ср', thu: 'Чт', fri: 'Пт', sat: 'Сб', sun: 'Вс',
}

function clock(hour: number, minute: number): string {
  return `${String(hour).padStart(2, '0')}:${String(minute).padStart(2, '0')}`
}

function dayIndex(day: string): number {
  return WEEK_ORDER.indexOf(day as typeof WEEK_ORDER[number])
}

function formatDays(days: ReadonlySet<string>): string {
  const ordered = [...days].sort((a, b) => dayIndex(a) - dayIndex(b))
  const parts: string[] = []
  for (let index = 0; index < ordered.length;) {
    let end = index
    while (
      end + 1 < ordered.length
      && dayIndex(ordered[end + 1]!) === dayIndex(ordered[end]!) + 1
    ) end += 1
    const first = ordered[index]!
    const last = ordered[end]!
    parts.push(end - index >= 1 ? `${WEEK_LABEL[first]}–${WEEK_LABEL[last]}` : WEEK_LABEL[first]!)
    index = end + 1
  }
  return parts.join(', ')
}

/**
 * Every window translated into the display zone and grouped by its local
 * hours, e.g. Beijing 09:00-12:00 and 14:00-18:00 become
 * `Пн–Пт 03:00–06:00, 08:00–12:00` in Europe/Kaliningrad.
 */
export function peakWindowsText(
  windows: readonly PeakWindow[],
  now: Date,
  displayZone: string,
): string {
  if (windows.length === 0) return `окна пика не объявлены · ${displayZone}`
  const groups = new Map<string, { days: Set<string>; spans: Set<string> }>()
  for (const window of windows) {
    const local = zonedParts(now, window.timezone)
    for (const weekday of window.weekdays) {
      // The window's own calendar supplies the date; translate the instant it
      // names into the display zone, including a weekday shift.
      let date: { year: number; month: number; day: number } | undefined
      for (let offset = 0; offset <= 7; offset++) {
        const candidate = new Date(Date.UTC(local.year, local.month - 1, local.day + offset))
        const candidateDay = candidate.toLocaleDateString('en-US', { timeZone: 'UTC', weekday: 'short' })
          .slice(0, 3).toLowerCase()
        if (candidateDay !== weekday) continue
        date = { year: candidate.getUTCFullYear(), month: candidate.getUTCMonth() + 1, day: candidate.getUTCDate() }
        break
      }
      if (date === undefined) continue
      const [startHour, startMinute] = window.start.split(':').map(Number)
      const [endHour, endMinute] = window.end.split(':').map(Number)
      const start = zonedParts(
        zonedTimeToUtc(date.year, date.month, date.day, startHour!, startMinute!, window.timezone),
        displayZone,
      )
      const end = zonedParts(
        zonedTimeToUtc(date.year, date.month, date.day, endHour!, endMinute!, window.timezone),
        displayZone,
      )
      const groupKey = [...window.weekdays].map(day => dayIndex(day)).sort((a, b) => a - b).join(',')
      const group = groups.get(groupKey) ?? { days: new Set<string>(), spans: new Set<string>() }
      group.days.add(start.weekday)
      group.spans.add(`${clock(start.hour, start.minute)}–${clock(end.hour, end.minute)}`)
      groups.set(groupKey, group)
    }
  }
  const text = [...groups.values()]
    .map(group => `${formatDays(group.days)} ${[...group.spans].sort((a, b) => a.localeCompare(b)).join(', ')}`)
    .join(', ')
  return `${text} · ${displayZone}`
}

/** The host zone the panel presents peak windows in; the deployment's local belt. */
export function displayTimeZone(): string {
  return Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC'
}

/** The panel's empty draft while the live file does not exist yet. */
function emptyDocument(): WireDocument {
  return { version: 1, peak_windows: [], routes: [], layouts: [] }
}

/**
 * Build the panel read model from a loaded document, or throw its refusal.
 * A missing file is the calm “not configured” snapshot: the profile and the
 * path are shown, the document is empty and the operator creates a layout.
 */
export function panelSnapshot(state: LayoutsState, profile: string, now: Date = new Date()): PanelSnapshot {
  if (!state.ok) {
    if (state.configured) throw state.error
    const zone = displayTimeZone()
    return {
      profile,
      path: state.path,
      configured: false,
      hash: '',
      now: now.toISOString(),
      layout: '',
      document: emptyDocument(),
      peakText: peakWindowsText([], now, zone),
      displayZone: zone,
      activePeak: null,
      nextPeak: null,
    }
  }
  const active = state.layouts.layouts.find(layout => layout.active)
  if (active === undefined) throw new OntoshipError('NO_ACTIVE_LAYOUT', `no active layout in ${state.path}`)
  const zone = displayTimeZone()
  const activePeak = activePeakWindow(state.layouts.peakWindows, now)
  const nextPeak = nextPeakWindow(state.layouts.peakWindows, now)
  return {
    profile,
    path: state.path,
    configured: true,
    hash: state.hash,
    now: now.toISOString(),
    layout: active.name,
    document: wireDocument(state.layouts),
    peakText: peakWindowsText(state.layouts.peakWindows, now, zone),
    displayZone: zone,
    activePeak: activePeak === undefined ? null : {
      name: activePeak.window.name,
      opensAt: formatInZone(activePeak.opensAt, zone),
      closesAt: formatInZone(activePeak.closesAt, zone),
    },
    nextPeak: nextPeak === undefined ? null : {
      name: nextPeak.window.name,
      opensAt: formatInZone(nextPeak.opensAt, zone),
      closesAt: formatInZone(nextPeak.closesAt, zone),
    },
  }
}