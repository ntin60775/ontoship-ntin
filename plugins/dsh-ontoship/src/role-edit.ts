/**
 * Role add/remove: a role is one row of every layout of the file, because the
 * schema keeps one role set across all layouts (Г2). Adding therefore writes
 * the chosen route into every layout and removing drops the name from every
 * layout, so a layout switch never changes coverage and the set stays uniform
 * without a second pass. The name format is the schema's own rule, imported
 * rather than repeated, so the panel refusal and the file refusal cannot drift.
 *
 * A refusal is a plain Error whose message the panel shows as is: this rule
 * never crosses the host channel, so it carries no machine code. Removing a
 * core role is not blocked here (operator decision, 11.12): `init` and
 * `spawn_role` refuse loudly later, and the panel stays one click.
 */
import { NAME as NAME_PATTERN, NAME_RULE } from './schema.ts'

/** One layout of the editable document, with the role table the panel edits. */
export interface EditableRoleLayout {
  roles: Record<string, string | null>
}

/** The part of the layouts document that role add/remove touches. */
export interface RoleDocument {
  /** Route names the file declares; a new role may point only at one of them. */
  routes: readonly { readonly name: string }[]
  layouts: EditableRoleLayout[]
}

/**
 * Add a role to every layout of the document, all of them with the same route.
 * The name is taken as given; the panel trims what the operator typed.
 * @param document - the drafted document, mutated in place.
 * @param name - the role name, `[a-z0-9][a-z0-9-]*`.
 * @param route - a route the file declares; a role without one never spawns.
 * @throws Error with one sentence the panel shows as is: an empty or malformed
 *   name, a name the document already declares, or a missing/unknown route.
 *   Nothing is written when it throws.
 */
export function addRole(document: RoleDocument, name: string, route: string): void {
  if (name.trim() === '') {
    throw new Error('имя роли пустое: роль без имени некуда записать')
  }
  if (!NAME_PATTERN.test(name)) {
    throw new Error(`имя роли «${name}» не по формату — ${NAME_RULE}.`)
  }
  if (document.layouts.some(layout => Object.hasOwn(layout.roles, name))) {
    throw new Error(`роль «${name}» уже есть в раскладках файла: имя роли одно на весь файл`)
  }
  if (route.trim() === '') {
    throw new Error(`выберите маршрут для роли «${name}»: роль без маршрута не запускается`)
  }
  if (!document.routes.some(candidate => candidate.name === route)) {
    throw new Error(`маршрута «${route}» нет среди маршрутов файла`)
  }
  for (const layout of document.layouts) layout.roles[name] = route
}

/**
 * Remove a role from every layout of the document. A name no layout declares
 * is not an error: the caller asked for a state the file is already in.
 * @param document - the drafted document, mutated in place.
 * @param name - the role to remove.
 * @returns whether any layout declared the role.
 */
export function removeRole(document: RoleDocument, name: string): boolean {
  let removed = false
  for (const layout of document.layouts) {
    if (!Object.hasOwn(layout.roles, name)) continue
    delete layout.roles[name]
    removed = true
  }
  return removed
}
