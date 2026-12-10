/**
 * One pure rule shared by the panel's route row and its test: the identity
 * fields of a route are edited together. `family` names the model independently
 * of the provider and cannot be derived from a model id, so changing the
 * provider or the model while leaving the old family untouched is refused with
 * a demand to state the family; the row stays editable so the operator can
 * confirm or change it in the same edit.
 */

/** The identity fields of one route, in the panel's own spelling. */
export interface RouteFields {
  readonly provider: string
  readonly model: string
  readonly effort: string
  readonly family: string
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
  if (empty.length > 0) return `заполни поля маршрута: ${empty.join(', ')}`
  const identityChanged = next.provider !== current.provider || next.model !== current.model
  if (identityChanged && !familyTouched && next.family === current.family) {
    return 'смена провайдера или модели требует указать семейство: оно не выводится из идентификатора модели'
  }
  return undefined
}