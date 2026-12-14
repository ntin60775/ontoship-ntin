/**
 * Peak windows: pure clock arithmetic over the layout's data. The only clock
 * input is the injected `Date`, so tests pin the boundaries without waiting.
 */
import type { PeakWindow } from './types.ts'

/** Injectable clock; production passes the system clock. */
export interface Clock {
  now(): Date
}

/** The real clock. */
export const systemClock: Clock = { now: () => new Date() }

/** One peak window with its concrete bounds for a given occurrence. */
export interface PeakWindowMatch {
  readonly window: PeakWindow
  readonly opensAt: Date
  readonly closesAt: Date
}

interface ZonedParts {
  readonly year: number
  readonly month: number
  readonly day: number
  readonly hour: number
  readonly minute: number
  readonly weekday: string
}

const FORMATTERS = new Map<string, Intl.DateTimeFormat>()

function formatter(timezone: string): Intl.DateTimeFormat {
  const cached = FORMATTERS.get(timezone)
  if (cached !== undefined) return cached
  const created = new Intl.DateTimeFormat('en-US', {
    timeZone: timezone,
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    weekday: 'short',
    hourCycle: 'h23',
  })
  FORMATTERS.set(timezone, created)
  return created
}

/** Wall-clock fields of one instant in the given IANA time zone. */
export function zonedParts(instant: Date, timezone: string): ZonedParts {
  const parts: Record<string, string> = {}
  for (const part of formatter(timezone).formatToParts(instant)) {
    if (part.type !== 'literal') parts[part.type] = part.value
  }
  return {
    year: Number(parts.year),
    month: Number(parts.month),
    day: Number(parts.day),
    hour: Number(parts.hour),
    minute: Number(parts.minute),
    weekday: (parts.weekday ?? '').slice(0, 3).toLowerCase(),
  }
}

/**
 * The UTC instant of one wall-clock time in a zone, for a date whose local
 * fields are known. Two correction passes absorb the zone offset.
 */
export function zonedTimeToUtc(
  year: number,
  month: number,
  day: number,
  hour: number,
  minute: number,
  timezone: string,
): Date {
  const target = Date.UTC(year, month - 1, day, hour, minute)
  let instant = target
  for (let pass = 0; pass < 3; pass++) {
    const local = zonedParts(new Date(instant), timezone)
    const asUtc = Date.UTC(local.year, local.month - 1, local.day, local.hour, local.minute)
    const delta = target - asUtc
    if (delta === 0) break
    instant += delta
  }
  return new Date(instant)
}

function parseClock(value: string): number {
  const [hours, minutes] = value.split(':')
  return Number(hours) * 60 + Number(minutes)
}

function matchFor(window: PeakWindow, year: number, month: number, day: number): PeakWindowMatch {
  const [startHour, startMinute] = window.start.split(':').map(Number)
  const [endHour, endMinute] = window.end.split(':').map(Number)
  return {
    window,
    opensAt: zonedTimeToUtc(year, month, day, startHour!, startMinute!, window.timezone),
    closesAt: zonedTimeToUtc(year, month, day, endHour!, endMinute!, window.timezone),
  }
}

/**
 * The peak window containing `now`, if any. Windows do not cross local
 * midnight, so one local date is enough.
 */
export function activePeakWindow(
  windows: readonly PeakWindow[],
  now: Date,
  names?: readonly string[],
): PeakWindowMatch | undefined {
  for (const window of windows) {
    if (names !== undefined && !names.includes(window.name)) continue
    const local = zonedParts(now, window.timezone)
    if (!window.weekdays.includes(local.weekday)) continue
    const minutes = local.hour * 60 + local.minute
    if (minutes < parseClock(window.start) || minutes >= parseClock(window.end)) continue
    return matchFor(window, local.year, local.month, local.day)
  }
  return undefined
}

/**
 * The next peak window opening strictly after `now`, scanning eight local days
 * of every window's own zone.
 */
export function nextPeakWindow(
  windows: readonly PeakWindow[],
  now: Date,
): PeakWindowMatch | undefined {
  let best: PeakWindowMatch | undefined
  for (const window of windows) {
    const local = zonedParts(now, window.timezone)
    for (let offset = 0; offset <= 8; offset++) {
      const date = new Date(Date.UTC(local.year, local.month - 1, local.day + offset))
      const weekday = new Date(date).toLocaleDateString('en-US', {
        timeZone: 'UTC',
        weekday: 'short',
      }).slice(0, 3).toLowerCase()
      if (!window.weekdays.includes(weekday)) continue
      const match = matchFor(window, date.getUTCFullYear(), date.getUTCMonth() + 1, date.getUTCDate())
      if (match.opensAt.getTime() <= now.getTime()) continue
      if (best === undefined || match.opensAt.getTime() < best.opensAt.getTime()) best = match
      break
    }
  }
  return best
}

/** One instant as a zoned ISO-8601 string, e.g. `2026-12-10T12:00:00+08:00`. */
export function formatInZone(instant: Date, timezone: string): string {
  const local = zonedParts(instant, timezone)
  const zoneName = new Intl.DateTimeFormat('en-US', { timeZone: timezone, timeZoneName: 'longOffset' })
    .formatToParts(instant)
    .find(part => part.type === 'timeZoneName')?.value ?? 'GMT'
  const offset = zoneName === 'GMT' ? '+00:00' : zoneName.replace('GMT', '')
  const pad = (value: number): string => String(value).padStart(2, '0')
  return `${local.year}-${pad(local.month)}-${pad(local.day)}T${pad(local.hour)}:${pad(local.minute)}:00${offset}`
}