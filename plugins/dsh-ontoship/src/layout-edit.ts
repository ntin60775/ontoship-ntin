/**
 * Layout add/rename/remove: the list is the document's top-level identity, and
 * a layout name is only a label inside the file — nothing references it, so a
 * rename changes the name alone. In a configured file, adding clones the
 * active layout (pool and role table) and makes the copy active. The empty
 * not-configured draft has no active layout, so its first layout is created
 * empty and the operator fills it. Removing the active layout hands the
 * activity to the first remaining one; the last layout cannot be removed
 * because the schema requires one.
 */

/** One layout of the editable document, with the fields the panel changes. */
export interface EditableLayoutRow {
  name: string
  active: boolean
  purpose?: string
  pool: string[]
  roles: Record<string, string | null>
}

/** The part of the layouts document that layout add/rename/remove touches. */
export interface LayoutDocument {
  layouts: EditableLayoutRow[]
}

/**
 * A free layout name: `layout-1`, `layout-2`, ... skipping taken names.
 * @param taken - names already used by layouts in the draft.
 * @returns the first free `layout-N`.
 */
export function nextLayoutName(taken: readonly string[]): string {
  for (let index = 1; ; index++) {
    const name = `layout-${index}`
    if (!taken.includes(name)) return name
  }
}

/**
 * Append a layout and make it active. In a configured file it is a copy of the
 * active layout (pool and roles); an empty not-configured draft has no active
 * layout, so its first layout is empty and the operator fills it.
 * @param document - the drafted document, mutated in place.
 * @returns the new layout's name.
 */
export function addLayout(document: LayoutDocument): string {
  const source = document.layouts.find(layout => layout.active) ?? document.layouts[0]
  const name = nextLayoutName(document.layouts.map(layout => layout.name))
  for (const layout of document.layouts) layout.active = false
  document.layouts.push({
    name,
    active: true,
    pool: source === undefined ? [] : [...source.pool],
    roles: source === undefined ? {} : { ...source.roles },
  })
  return name
}

/**
 * Rename a layout; the name is not referenced anywhere, so nothing follows it.
 * @param document - the drafted document, mutated in place.
 * @param from - the layout's current name.
 * @param to - the new name.
 * @returns whether the layout was renamed; a taken name is refused.
 */
export function renameLayout(document: LayoutDocument, from: string, to: string): boolean {
  const layout = document.layouts.find(candidate => candidate.name === from)
  if (layout === undefined || from === to) return false
  if (document.layouts.some(candidate => candidate.name === to)) return false
  layout.name = to
  return true
}

/**
 * Remove a layout; the last one stays because the schema requires a layout.
 * Removing the active layout makes the first remaining one active.
 * @param document - the drafted document, mutated in place.
 * @param name - the layout to remove.
 * @returns whether a layout was removed.
 */
export function removeLayout(document: LayoutDocument, name: string): boolean {
  if (document.layouts.length === 1) return false
  const index = document.layouts.findIndex(layout => layout.name === name)
  if (index < 0) return false
  const [removed] = document.layouts.splice(index, 1)
  if (removed?.active === true) document.layouts[0]!.active = true
  return true
}
