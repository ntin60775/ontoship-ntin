/**
 * `roles_check`: the coverage report of the active layout. A role the active
 * layout declares without a route is a named gap, never a silent omission.
 */
import { OntoshipError } from './errors.ts'
import { requireLayoutsDocument } from './loader.ts'
import type { LayoutsState } from './types.ts'

/** One role row of the report. */
export interface RoleRow {
  readonly role: string
  readonly route: string | null
  readonly provider?: string
  readonly model?: string
  readonly effort?: string
  readonly gap: boolean
}

/** The full `roles_check` answer. */
export interface RolesCheckReport {
  readonly profile: string
  readonly layout: string
  readonly pool: readonly string[]
  readonly roles: readonly RoleRow[]
  readonly gaps: readonly string[]
  /** Process-style status: 0 when the layout covers every declared role, else 1. */
  readonly exitCode: 0 | 1
  readonly text: string
}

/** Build the report; a broken layouts file refuses loudly. */
export function checkRoles(state: LayoutsState, profile: string): RolesCheckReport {
  const layouts = requireLayoutsDocument(state)
  const active = layouts.layouts.filter(layout => layout.active)
  if (active.length !== 1) {
    throw new OntoshipError('NO_ACTIVE_LAYOUT', `exactly one layout must be active, found ${active.length}`)
  }
  const layout = active[0]!
  const routes = new Map(layouts.routes.map(route => [route.name, route]))
  const roles: RoleRow[] = Object.keys(layout.roles).sort().map(role => {
    const routeName = layout.roles[role] ?? null
    if (routeName === null) {
      return { role, route: null, gap: true }
    }
    const route = routes.get(routeName)
    if (route === undefined) {
      return { role, route: routeName, gap: true }
    }
    return {
      role,
      route: routeName,
      provider: route.provider,
      model: route.model,
      effort: route.effort,
      gap: false,
    }
  })
  const gaps = roles.filter(row => row.gap).map(row => row.role)
  const lines = [
    `profile: ${profile}`,
    `layout: ${layout.name}`,
    `pool: ${layout.pool.join(', ')}`,
    'roles:',
    ...roles.map(describeRow),
    `gaps: ${gaps.length === 0 ? 'none' : gaps.join(', ')}`,
  ]
  return {
    profile,
    layout: layout.name,
    pool: [...layout.pool],
    roles,
    gaps,
    exitCode: gaps.length === 0 ? 0 : 1,
    text: lines.join('\n'),
  }
}

/**
 * Tool-facing outcome: a clean report returns its text; a report with gaps
 * fails with the same text, so the caller sees the report either way.
 */
export function rolesCheckResult(report: RolesCheckReport): { report: string } {
  if (report.exitCode !== 0) {
    throw new OntoshipError('ROLES_GAPS', report.text, { gaps: report.gaps })
  }
  return { report: report.text }
}

function describeRow(row: RoleRow): string {
  if (row.route === null) return `  ${row.role} -> (no route)`
  if (row.gap) return `  ${row.role} -> ${row.route} (no such route)`
  const route = row.provider === undefined ? '' : ` (${row.provider}/${row.model}, ${row.effort})`
  return `  ${row.role} -> ${row.route}${route}`
}