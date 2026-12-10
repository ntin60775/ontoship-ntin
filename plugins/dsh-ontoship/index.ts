/**
 * OntoShip route layouts: the host plugin entry. The bundle patch mounts this
 * row; the exported `apply` registers `roles_check` and `spawn_role`.
 */
export { apply, inject, name } from './src/host.ts'
export type { Config } from './src/host.ts'