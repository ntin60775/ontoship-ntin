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
 * @returns one message per route that breaks the rule, prefixed with its name.
 */
export function routeEditsProblem(
  current: readonly NamedRouteFields[],
  next: readonly NamedRouteFields[],
  familyTouched: ReadonlySet<string>,
): string[] {
  const problems: string[] = []
  for (const route of next) {
    const before = current.find(candidate => candidate.name === route.name)
    if (before === undefined) continue
    const touched = familyTouched.has(route.name) || before.family !== route.family
    const problem = routeEditProblem(before, route, touched)
    if (problem !== undefined) problems.push(`маршрут «${route.name}»: ${problem}`)
  }
  return problems
}
