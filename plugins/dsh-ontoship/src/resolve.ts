/**
 * One spawn: active layout -> base route (the role's, or the pool slot read
 * from the live file) -> peak twin -> provider/model/effort. Every refusal is
 * immediate and carries its reason; `wait` never sleeps.
 */
import { OntoshipError } from './errors.ts'
import { requireLayoutsDocument } from './loader.ts'
import { activePeakWindow, formatInZone, type PeakWindowMatch } from './peak.ts'
import type { Layout, LayoutsFile, LayoutsState, Route } from './types.ts'

/** A resolved spawn: the effective route and the reason it was chosen. */
export interface ResolvedRole {
  readonly role: string
  readonly layout: string
  readonly baseRoute: Route
  readonly route: Route
  readonly peak: PeakWindowMatch | undefined
}

/** Input of {@link resolveRole}. */
export interface ResolveRoleInput {
  readonly state: LayoutsState
  readonly role: string
  readonly now: Date
  /** Catalog liveness of one route; the host adapter answers from `llm`. */
  readonly isAlive: (route: Route) => boolean | Promise<boolean>
  /**
   * Base route taken from the live pool slot. When present it replaces the
   * role's own route; the peak twin still applies to this slot.
   */
  readonly poolRoute?: string
}

function activeLayoutOf(layouts: LayoutsFile, path: string): Layout {
  const active = layouts.layouts.filter(layout => layout.active)
  if (active.length !== 1) {
    throw new OntoshipError(
      'NO_ACTIVE_LAYOUT',
      `no single active layout: found ${active.length} in ${path}`,
    )
  }
  return active[0]!
}

function routeNamed(layouts: LayoutsFile, path: string, name: string): Route {
  const route = layouts.routes.find(candidate => candidate.name === name)
  if (route === undefined) {
    throw new OntoshipError('ROUTE_UNKNOWN', `route "${name}" is not declared in ${path}`)
  }
  return route
}

function baseRouteOf(layout: Layout, layouts: LayoutsFile, path: string, input: ResolveRoleInput): Route {
  if (!Object.hasOwn(layout.roles, input.role)) {
    throw new OntoshipError(
      'ROLE_UNDEFINED',
      `role "${input.role}" is not described in active layout "${layout.name}"`,
      { layout: layout.name, role: input.role },
    )
  }
  if (input.poolRoute !== undefined) return routeNamed(layouts, path, input.poolRoute)
  const routeName = layout.roles[input.role]
  if (routeName === null || routeName === undefined) {
    throw new OntoshipError(
      'ROLE_UNDEFINED',
      `role "${input.role}" has no route in active layout "${layout.name}"`,
      { layout: layout.name, role: input.role },
    )
  }
  return routeNamed(layouts, path, routeName)
}

/**
 * Resolve the route a role must spawn on right now.
 * @throws OntoshipError with a refusal code on every failure path.
 */
export async function resolveRole(input: ResolveRoleInput): Promise<ResolvedRole> {
  const layouts = requireLayoutsDocument(input.state)
  const path = input.state.path
  const layout = activeLayoutOf(layouts, path)
  const baseRoute = baseRouteOf(layout, layouts, path, input)
  const peak = activePeakWindow(layouts.peakWindows, input.now, baseRoute.peakWindows)
  if (peak !== undefined && baseRoute.peak === 'wait') {
    throw new OntoshipError(
      'PEAK_WAIT',
      `route "${baseRoute.name}" waits out peak: window "${peak.window.name}" `
      + `(${peak.window.timezone}, ${peak.window.start}-${peak.window.end}) opened at `
      + `${formatInZone(peak.opensAt, peak.window.timezone)} and closes at `
      + `${formatInZone(peak.closesAt, peak.window.timezone)}; no automatic wait — stop and ask the operator`,
      {
        route: baseRoute.name,
        window: peak.window.name,
        timezone: peak.window.timezone,
        opensAt: peak.opensAt.toISOString(),
        closesAt: peak.closesAt.toISOString(),
      },
    )
  }
  const effective = peak !== undefined && baseRoute.peak === 'route'
    ? routeNamed(layouts, path, baseRoute.peakTarget ?? '')
    : baseRoute
  if (!await input.isAlive(effective)) {
    throw new OntoshipError(
      'ROUTE_DEAD',
      `route "${effective.name}" is dead: provider "${effective.provider}" does not advertise model `
      + `"${effective.model}" in the live catalog`,
      { route: effective.name, provider: effective.provider, model: effective.model },
    )
  }
  return { role: input.role, layout: layout.name, baseRoute, route: effective, peak }
}

/** Catalog liveness against a live `llm` service. */
export async function catalogIsAlive(
  catalog: { listModels(provider: string): Promise<readonly { id: string }[]> },
  route: Route,
): Promise<boolean> {
  try {
    const models = await catalog.listModels(route.provider)
    return models.some(model => model.id === route.model)
  } catch {
    return false
  }
}
