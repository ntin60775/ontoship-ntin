/**
 * Layout schema: reads the untrusted YAML document and returns the normalized
 * model, or throws one loud refusal listing every violation. The schema is the
 * invariant carrier of the unit plan (decision 6 and 10, Г3): the pool is at
 * least two routes with distinct `family` values, a pool route never waits out
 * peak, the chairman is the `critic` role, and a peak twin keeps its family.
 */
import { OntoshipError } from './errors.ts'
import type { Layout, LayoutsFile, PeakMode, PeakWindow, Route } from './types.ts'

const NAME = /^[a-z0-9][a-z0-9-]*$/
const CLOCK = /^([01][0-9]|2[0-3]):[0-5][0-9]$/
const WEEKDAYS = new Set(['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'])
const PEAK_MODES = new Set<PeakMode>(['normal', 'route', 'wait'])

class Violations {
  readonly items: string[] = []

  add(path: string, message: string): void {
    this.items.push(`${path}: ${message}`)
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function checkKeys(value: Record<string, unknown>, allowed: readonly string[], path: string, v: Violations): void {
  for (const key of Object.keys(value)) {
    if (!allowed.includes(key)) v.add(path, `unknown key "${key}"`)
  }
}

function requiredString(value: unknown, path: string, v: Violations, pattern?: RegExp): string {
  if (typeof value !== 'string' || value.length === 0) {
    v.add(path, 'must be a non-empty string')
    return ''
  }
  if (pattern !== undefined && !pattern.test(value)) {
    v.add(path, `must match ${pattern}`)
  }
  return value
}

function optionalString(value: unknown, path: string, v: Violations): string | undefined {
  if (value === undefined) return undefined
  if (typeof value !== 'string' || value.length === 0) {
    v.add(path, 'must be a non-empty string')
    return undefined
  }
  return value
}

function checkTimeZone(value: string, path: string, v: Violations): void {
  try {
    new Intl.DateTimeFormat('en-US', { timeZone: value }).format(new Date(0))
  } catch {
    v.add(path, `unknown IANA time zone "${value}"`)
  }
}

function normalizeWindows(raw: unknown, v: Violations): PeakWindow[] {
  if (!Array.isArray(raw)) {
    v.add('peak_windows', 'must be a list')
    return []
  }
  const seen = new Set<string>()
  const windows: PeakWindow[] = []
  raw.forEach((entry, index) => {
    const path = `peak_windows[${index}]`
    if (!isRecord(entry)) {
      v.add(path, 'must be an object')
      return
    }
    checkKeys(entry, ['name', 'timezone', 'weekdays', 'start', 'end'], path, v)
    const name = requiredString(entry.name, `${path}.name`, v, NAME)
    if (name !== '') {
      if (seen.has(name)) v.add(`${path}.name`, `duplicate window name "${name}"`)
      seen.add(name)
    }
    const timezone = requiredString(entry.timezone, `${path}.timezone`, v)
    if (timezone !== '') checkTimeZone(timezone, `${path}.timezone`, v)
    const start = requiredString(entry.start, `${path}.start`, v, CLOCK)
    const end = requiredString(entry.end, `${path}.end`, v, CLOCK)
    if (start !== '' && end !== '' && start >= end) {
      v.add(path, 'start must be earlier than end (a window does not cross local midnight)')
    }
    const weekdaysRaw = entry.weekdays
    const weekdays: string[] = []
    if (!Array.isArray(weekdaysRaw) || weekdaysRaw.length === 0) {
      v.add(`${path}.weekdays`, 'must be a non-empty list')
    } else {
      weekdaysRaw.forEach((day, dayIndex) => {
        if (typeof day !== 'string' || !WEEKDAYS.has(day)) {
          v.add(`${path}.weekdays[${dayIndex}]`, `must be one of ${[...WEEKDAYS].join('/')}`)
          return
        }
        if (weekdays.includes(day)) v.add(`${path}.weekdays[${dayIndex}]`, `duplicate weekday "${day}"`)
        weekdays.push(day)
      })
    }
    windows.push({ name, timezone, weekdays, start, end })
  })
  return windows
}

function normalizeRoutes(raw: unknown, v: Violations): Route[] {
  if (!Array.isArray(raw) || raw.length === 0) {
    v.add('routes', 'must be a non-empty list')
    return []
  }
  const seen = new Set<string>()
  const routes: Route[] = []
  raw.forEach((entry, index) => {
    const path = `routes[${index}]`
    if (!isRecord(entry)) {
      v.add(path, 'must be an object')
      return
    }
    checkKeys(entry, ['name', 'provider', 'model', 'effort', 'family', 'peak', 'peak_target'], path, v)
    const name = requiredString(entry.name, `${path}.name`, v, NAME)
    if (name !== '') {
      if (seen.has(name)) v.add(`${path}.name`, `duplicate route name "${name}"`)
      seen.add(name)
    }
    const provider = requiredString(entry.provider, `${path}.provider`, v)
    const model = requiredString(entry.model, `${path}.model`, v)
    const effort = requiredString(entry.effort, `${path}.effort`, v)
    const family = requiredString(entry.family, `${path}.family`, v)
    const peakRaw = entry.peak ?? 'normal'
    if (typeof peakRaw !== 'string' || !PEAK_MODES.has(peakRaw as PeakMode)) {
      v.add(`${path}.peak`, 'must be one of normal/route/wait')
    }
    const peak = PEAK_MODES.has(peakRaw as PeakMode) ? peakRaw as PeakMode : 'normal'
    const peakTarget = optionalString(entry.peak_target, `${path}.peak_target`, v)
    if (peak === 'route' && peakTarget === undefined) {
      v.add(`${path}.peak_target`, 'is required when peak is "route"')
    }
    if (peak !== 'route' && peakTarget !== undefined) {
      v.add(`${path}.peak_target`, 'is only allowed when peak is "route"')
    }
    routes.push({
      name,
      provider,
      model,
      effort,
      family,
      peak,
      ...peakTarget === undefined ? {} : { peakTarget },
    })
  })
  return routes
}

function normalizeLayouts(raw: unknown, v: Violations): Layout[] {
  if (!Array.isArray(raw) || raw.length === 0) {
    v.add('layouts', 'must be a non-empty list')
    return []
  }
  const seen = new Set<string>()
  const layouts: Layout[] = []
  raw.forEach((entry, index) => {
    const path = `layouts[${index}]`
    if (!isRecord(entry)) {
      v.add(path, 'must be an object')
      return
    }
    checkKeys(entry, ['name', 'active', 'purpose', 'pool', 'roles'], path, v)
    const name = requiredString(entry.name, `${path}.name`, v, NAME)
    if (name !== '') {
      if (seen.has(name)) v.add(`${path}.name`, `duplicate layout name "${name}"`)
      seen.add(name)
    }
    if (typeof entry.active !== 'boolean') v.add(`${path}.active`, 'must be a boolean')
    const pool: string[] = []
    if (!Array.isArray(entry.pool)) {
      v.add(`${path}.pool`, 'must be a list of route names')
    } else {
      entry.pool.forEach((routeName, routeIndex) => {
        if (typeof routeName !== 'string' || routeName.length === 0) {
          v.add(`${path}.pool[${routeIndex}]`, 'must be a route name')
          return
        }
        if (pool.includes(routeName)) v.add(`${path}.pool[${routeIndex}]`, `duplicate route "${routeName}"`)
        pool.push(routeName)
      })
    }
    if (pool.length < 2) v.add(`${path}.pool`, 'must list at least two routes')
    const roles: Record<string, string | null> = {}
    if (!isRecord(entry.roles)) {
      v.add(`${path}.roles`, 'must be an object of role -> route')
    } else {
      for (const [role, routeName] of Object.entries(entry.roles)) {
        if (!NAME.test(role)) v.add(`${path}.roles.${role}`, 'role name must match [a-z0-9][a-z0-9-]*')
        if (routeName === null) {
          roles[role] = null
          continue
        }
        if (typeof routeName !== 'string' || routeName.length === 0) {
          v.add(`${path}.roles.${role}`, 'must be a route name or null (an explicitly uncovered role)')
          continue
        }
        roles[role] = routeName
      }
      if (!Object.hasOwn(roles, 'critic')) {
        v.add(`${path}.roles`, 'must describe the chairman role "critic"')
      } else if (roles.critic === null) {
        v.add(`${path}.roles.critic`, 'is the chairman role and cannot be left without a route')
      }
    }
    const purpose = optionalString(entry.purpose, `${path}.purpose`, v)
    layouts.push({
      name,
      active: entry.active === true,
      ...purpose === undefined ? {} : { purpose },
      pool,
      roles,
    })
  })
  return layouts
}

function routeMap(routes: readonly Route[]): Map<string, Route> {
  return new Map(routes.map(route => [route.name, route]))
}

function familyOf(name: string, routes: Map<string, Route>, v: Violations, path: string): string | undefined {
  const route = routes.get(name)
  if (route === undefined) {
    v.add(path, `unknown route "${name}"`)
    return undefined
  }
  return route.family
}

function checkPoolFamilies(
  layouts: readonly Layout[],
  routes: Map<string, Route>,
  v: Violations,
): void {
  layouts.forEach(layout => {
    const families = new Set<string>()
    layout.pool.forEach((name, index) => {
      const family = familyOf(name, routes, v, `layouts.${layout.name}.pool[${index}]`)
      if (family === undefined) return
      if (families.has(family)) {
        v.add(`layouts.${layout.name}.pool[${index}]`, `repeats family "${family}" (the pool is distinct by family)`)
      }
      families.add(family)
    })
    layout.pool.forEach((name, index) => {
      const route = routes.get(name)
      if (route?.peak === 'wait') {
        v.add(`layouts.${layout.name}.pool[${index}]`, `route "${name}" waits out peak and cannot join the pool`)
      }
    })
  })
}

/**
 * Pool diversity inside every peak window, evaluated on the route each member
 * actually uses then (its peak twin when it has one). This is the check of
 * decision 10: a pool that is diverse by base route but collapses onto one
 * family during peak is refused.
 */
function checkWindowDiversity(
  layouts: readonly Layout[],
  routes: Map<string, Route>,
  windows: readonly PeakWindow[],
  v: Violations,
): void {
  for (const window of windows) {
    for (const layout of layouts) {
      const families = new Set<string>()
      for (const name of layout.pool) {
        const route = routes.get(name)
        if (route === undefined) continue
        const effective = route.peak === 'route' ? routes.get(route.peakTarget ?? '') : route
        if (effective === undefined) continue
        if (families.has(effective.family)) {
          v.add(
            `peak_windows.${window.name}`,
            `collapses layout "${layout.name}" pool onto family "${effective.family}" via route "${name}"`,
          )
        }
        families.add(effective.family)
      }
      if (families.size < 2) {
        v.add(
          `peak_windows.${window.name}`,
          `layout "${layout.name}" pool has fewer than two families during the window`,
        )
      }
    }
  }
}

function checkTwinFamilies(routes: readonly Route[], map: Map<string, Route>, v: Violations): void {
  for (const route of routes) {
    if (route.peak !== 'route') continue
    const target = map.get(route.peakTarget ?? '')
    if (target === undefined) {
      v.add(`routes.${route.name}.peak_target`, `unknown route "${route.peakTarget ?? ''}"`)
      continue
    }
    if (target.family !== route.family) {
      v.add(
        `routes.${route.name}.peak_target`,
        `peak twin "${target.name}" must carry the same family "${route.family}", got "${target.family}"`,
      )
    }
    if (target.peak === 'wait') {
      v.add(
        `routes.${route.name}.peak_target`,
        `peak twin "${target.name}" waits out peak and cannot be the route used inside a window`,
      )
    }
  }
}

function checkRoleRoutes(layouts: readonly Layout[], map: Map<string, Route>, v: Violations): void {
  for (const layout of layouts) {
    for (const [role, routeName] of Object.entries(layout.roles)) {
      if (routeName === null) continue
      if (!map.has(routeName)) {
        v.add(`layouts.${layout.name}.roles.${role}`, `unknown route "${routeName}"`)
      }
    }
  }
}

function checkActiveLayoutCount(layouts: readonly Layout[], v: Violations): void {
  const active = layouts.filter(layout => layout.active)
  if (active.length !== 1) {
    v.add('layouts', `exactly one layout must be active, found ${active.length}`)
  }
}

/** Validate and normalize one parsed YAML document. */
export function validateLayouts(raw: unknown): LayoutsFile {
  const v = new Violations()
  if (!isRecord(raw)) {
    throw new OntoshipError('LAYOUTS_INVALID', 'layouts document must be a YAML mapping')
  }
  checkKeys(raw, ['version', 'peak_windows', 'routes', 'layouts'], 'document', v)
  if (raw.version !== 1) v.add('version', 'must be 1')
  const peakWindows = normalizeWindows(raw.peak_windows, v)
  const routes = normalizeRoutes(raw.routes, v)
  const layouts = normalizeLayouts(raw.layouts, v)
  const map = routeMap(routes)
  checkActiveLayoutCount(layouts, v)
  checkRoleRoutes(layouts, map, v)
  checkPoolFamilies(layouts, map, v)
  // Window diversity is checked before the per-twin family rule so a pool that
  // collapses onto one family is named as such, not as a single bad twin.
  checkWindowDiversity(layouts, map, peakWindows, v)
  checkTwinFamilies(routes, map, v)
  if (v.items.length > 0) {
    throw new OntoshipError(
      'LAYOUTS_INVALID',
      `layouts document is invalid:\n- ${v.items.join('\n- ')}`,
      { violations: v.items },
    )
  }
  return { version: 1, peakWindows, routes, layouts }
}

/** The single active layout of a validated document. */
export function activeLayout(layouts: LayoutsFile): Layout {
  const active = layouts.layouts.filter(layout => layout.active)
  if (active.length !== 1) {
    throw new OntoshipError('LAYOUTS_INVALID', `exactly one layout must be active, found ${active.length}`)
  }
  return active[0]!
}

/** The route a role resolves to, or null when the role is declared but uncovered. */
export function routeOfRole(layout: Layout, role: string): string | null | undefined {
  if (!Object.hasOwn(layout.roles, role)) return undefined
  return layout.roles[role] ?? null
}