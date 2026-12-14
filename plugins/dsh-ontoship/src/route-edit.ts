/**
 * One pure rule shared by the panel's Save action and its test: the identity
 * fields of a route are edited together. `family` names the model independently
 * of the provider and cannot be derived from a model id, so changing the
 * provider or the model while leaving the old family untouched is refused with
 * a demand to state the family; the draft stays editable so the operator can
 * confirm or change it in the same edit.
 */

/** The identity fields of one route, in the panel's own spelling. */
export interface RouteFields {
  readonly provider: string
  readonly model: string
  readonly effort: string
  readonly family: string
}

/** One route of the draft as the panel compares it with the file. */
export interface NamedRouteFields extends RouteFields {
  readonly name: string
}

/** Field names as the panel's columns spell them, for messages about a blank field. */
const FIELD_LABEL: Readonly<Record<keyof RouteFields, string>> = {
  provider: 'Провайдер',
  model: 'Модель',
  effort: 'Уровень',
  family: 'Семейство',
}

/**
 * Why one route row cannot be written, or `undefined` when it can.
 * @param current - the route as the last read document spells it.
 * @param next - the row's draft fields.
 * @param familyTouched - whether the family field was edited in this draft.
 * @returns a short message naming the missing or unconfirmed field.
 */
export function routeEditProblem(
  current: RouteFields,
  next: RouteFields,
  familyTouched: boolean,
): string | undefined {
  const empty = (['provider', 'model', 'effort', 'family'] as const)
    .filter(field => next[field].trim().length === 0)
  if (empty.length > 0) {
    return `заполните поля маршрута: ${empty.map(field => `«${FIELD_LABEL[field]}»`).join(', ')}`
  }
  const identityChanged = next.provider !== current.provider || next.model !== current.model
  if (identityChanged && !familyTouched && next.family === current.family) {
    return 'смена провайдера или модели требует указать семейство: оно не выводится из идентификатора модели'
  }
  return undefined
}

/**
 * Why the draft's routes cannot be written, or an empty list when they can.
 * Runs on Save only, so typing never rejects a half-finished row.
 * @param current - the routes as the last read document spells them.
 * @param next - the routes of the draft.
 * @param familyTouched - the routes whose family field the operator edited.
 * @param origin - draft route name to the name the file has, so a renamed route
 *   is still compared with its own last-read fields.
 * @returns one message per route that breaks the rule, prefixed with its name.
 */
export function routeEditsProblem(
  current: readonly NamedRouteFields[],
  next: readonly NamedRouteFields[],
  familyTouched: ReadonlySet<string>,
  origin: ReadonlyMap<string, string>,
): string[] {
  const problems: string[] = []
  for (const route of next) {
    const before = current.find(candidate => candidate.name === (origin.get(route.name) ?? route.name))
    if (before === undefined) continue
    const touched = familyTouched.has(route.name) || before.family !== route.family
    const problem = routeEditProblem(before, route, touched)
    if (problem !== undefined) problems.push(`маршрут «${route.name}»: ${problem}`)
  }
  return problems
}

/** One route of the editable document, with the fields the panel changes. */
export interface EditableRoute {
  name: string
  provider: string
  model: string
  effort: string
  family: string
  peak: string
  peak_target?: string
  peak_windows?: string[]
}

/** The layout fields a route edit has to keep consistent with the route list. */
export interface EditableLayout {
  pool: string[]
  roles: Record<string, string | null>
}

/** The part of the layouts document that route add/rename/remove touches. */
export interface RoutedDocument {
  routes: EditableRoute[]
  layouts: EditableLayout[]
}

/**
 * A free route name for a new row: `route-1`, `route-2`, ... skipping taken
 * names. The name is an identifier pools and roles reference, so it is chosen
 * before the row is filled and can still be changed until Save.
 * @param taken - names already used by routes in the draft.
 * @returns the first free `route-N`.
 */
export function nextRouteName(taken: readonly string[]): string {
  for (let index = 1; ; index++) {
    const name = `route-${index}`
    if (!taken.includes(name)) return name
  }
}

/** Rewrite every reference to a route name in pools, roles and peak targets. */
function rewriteReferences(document: RoutedDocument, from: string, to: string | undefined): void {
  for (const layout of document.layouts) {
    layout.pool = layout.pool
      .map(name => name === from && to !== undefined ? to : name)
      .filter(name => name !== from)
    for (const role of Object.keys(layout.roles)) {
      if (layout.roles[role] === from) layout.roles[role] = to ?? null
    }
  }
  for (const route of document.routes) {
    if (route.peak_target !== from) continue
    if (to === undefined) {
      route.peak = 'normal'
      delete route.peak_target
    } else {
      route.peak_target = to
    }
  }
}

/**
 * Rename a route and carry every reference with it, so the document stays
 * consistent and the operator never chases a stale pool chip or role value.
 * @param document - the drafted document, mutated in place.
 * @param from - the route's current name.
 * @param to - the new name.
 * @returns whether a route was renamed; a taken name is refused, because two
 *   routes with one name make edits land in the wrong row.
 */
export function renameRoute(document: RoutedDocument, from: string, to: string): boolean {
  const route = document.routes.find(candidate => candidate.name === from)
  if (route === undefined || from === to) return false
  if (document.routes.some(candidate => candidate.name === to)) return false
  route.name = to
  rewriteReferences(document, from, to)
  return true
}

/**
 * Append an empty route under a free name.
 * @param document - the drafted document, mutated in place.
 * @returns the new route's name.
 */
export function addRoute(document: RoutedDocument): string {
  const name = nextRouteName(document.routes.map(route => route.name))
  document.routes.push({ name, provider: '', model: '', effort: '', family: '', peak: 'normal' })
  return name
}

/**
 * Remove a route and every reference to it: it leaves the pools, roles that
 * used it become explicitly uncovered, and a peak twin that pointed at it
 * returns to `normal` because its switch target is gone.
 * @param document - the drafted document, mutated in place.
 * @param name - the route to remove.
 * @returns whether a route was removed.
 */
export function removeRoute(document: RoutedDocument, name: string): boolean {
  const index = document.routes.findIndex(route => route.name === name)
  if (index < 0) return false
  rewriteReferences(document, name, undefined)
  document.routes.splice(index, 1)
  return true
}
