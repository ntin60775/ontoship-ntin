/**
 * One spawn: active layout -> role route -> peak twin -> provider/model/effort.
 * Every refusal is immediate and carries its reason; `wait` never sleeps.
 *
 * TODO(delegation-presets#02, open — operator decision pending): the consilium
 * needs a pool slot dealt round-robin (first projection on the first pool
 * route, the next on the next). This resolver currently returns only the
 * role's own route; the pool is validated by the schema but not distributed.
 * The seam is this function's return value and {@link ResolvedRole.route}: the
 * slot allocation belongs here, and no other module needs to change.
 */
import { OntoshipError } from './errors.ts'
import { activePeakWindow, formatInZone, type PeakWindowMatch } from './peak.ts'
import type { Layout, LayoutsState, Route } from './types.ts'

/** A resolved role: the effective route and the reason it was chosen. */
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
}

function activeLayoutOf(state: LayoutsState): Layout {
  const active = state.layouts.layouts.filter(layout => layout.active)
  if (active.length !== 1) {
    throw new OntoshipError(
      'NO_ACTIVE_LAYOUT',
      `no single active layout: found ${active.length} in ${state.path}`,
    )
  }
  return active[0]!
}

function routeNamed(state: LayoutsState, name: string): Route {
  const route = state.layouts.routes.find(candidate => candidate.name === name)
  if (route === undefined) {
    throw new OntoshipError('ROUTE_UNKNOWN', `route "${name}" is not declared in ${state.path}`)
  }
  return route
}

/**
 * Resolve the route a role must spawn on right now.
 * @throws OntoshipError with a refusal code on every failure path.
 */
export async function resolveRole(input: ResolveRoleInput): Promise<ResolvedRole> {
  if (!input.state.ok) throw input.state.error
  const state = input.state
  const layout = activeLayoutOf(state)
  if (!Object.hasOwn(layout.roles, input.role)) {
    throw new OntoshipError(
      'ROLE_UNDEFINED',
      `role "${input.role}" is not described in active layout "${layout.name}"`,
      { layout: layout.name, role: input.role },
    )
  }
  const routeName = layout.roles[input.role]
  if (routeName === null || routeName === undefined) {
    throw new OntoshipError(
      'ROLE_UNDEFINED',
      `role "${input.role}" has no route in active layout "${layout.name}"`,
      { layout: layout.name, role: input.role },
    )
  }
  const baseRoute = routeNamed(state, routeName)
  const peak = activePeakWindow(state.layouts.peakWindows, input.now)
  if (peak !== undefined) {
    if (baseRoute.peak === 'wait') {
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
  }
  const effective = peak !== undefined && baseRoute.peak === 'route'
    ? routeNamed(state, baseRoute.peakTarget ?? '')
    : baseRoute
  if (!await input.isAlive(effective)) {
    throw new OntoshipError(
      'ROUTE_DEAD',
      `route "${effective.name}" is dead: provider "${effective.provider}" does not advertise model `
      + `"${effective.model}" in the live catalog`,
      { route: effective.name, provider: effective.provider, model: effective.model },
    )
  }
  // Provisional: `route` is the role's route, not a pool slot. See the module TODO.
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