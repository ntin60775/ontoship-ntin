/**
 * Host adapter: registers `roles_check` and `spawn_role` on the Cordis tool
 * registry and starts a child through the live `subagents` provider with the
 * route's explicit provider, model and effort. Every decision that can be
 * tested lives in the pure modules; this file only wires them to the host.
 */
import { join } from 'node:path'
import { BatchStore } from './batch.ts'
import { OntoshipError } from './errors.ts'
import { LayoutsLoader, shippedExamplePath } from './loader.ts'
import { catalogIsAlive, resolveRole } from './resolve.ts'
import { checkRoles } from './roles-check.ts'
import type { LayoutsState, ModelCatalog, Route } from './types.ts'

/** Plugin name, used by the bundle patch row. */
export const name = 'ontoship-layouts'

/** Services this plugin cannot work without. */
export const inject = ['tools', 'subagents']

/** Bundle-row configuration. */
export interface Config {
  /** Override the data directory; defaults to `$DSH_HOME/ontoship`. */
  readonly dataDir?: string
  /** Registered `ctx.subagents` provider name; the in-process spawn backend. */
  readonly subagentProvider?: string
}

interface HostSession {
  readonly id: unknown
}

interface HostAgent {
  readonly session: HostSession
}

interface ToolExec {
  readonly agent?: HostAgent
  readonly signal: AbortSignal
}

interface HostToolDefinition {
  readonly name: string
  readonly description: string
  readonly parameters: Record<string, unknown>
  readonly output: {
    readonly schema: Record<string, unknown>
    render(args: unknown, value: unknown): readonly { type: 'text'; text: string }[]
  }
  execute(args: unknown, exec: ToolExec): Promise<unknown>
}

interface HostContext {
  readonly tools: { register(definition: HostToolDefinition): () => void }
  readonly subagents: {
    startActivation(spec: {
      readonly provider: string
      readonly label: string
      readonly name?: string
      readonly cwd?: string
      readonly prompt: readonly { type: 'text'; text: string }[]
      readonly parent: HostAgent
      readonly agentOptions: { readonly provider: string; readonly model: string; readonly reasoningEffort: string }
      readonly signal: AbortSignal
      readonly delivery: 'parent' | 'caller'
    }): Promise<{ readonly childId: unknown; readonly name: string }>
  }
  get(service: string): unknown
  effect(callback: () => (() => void) | void): () => void
  on(event: string, listener: (...args: never[]) => void): () => void
  readonly logger: {
    info(message: string): void
    warn(message: string): void
    error(message: string): void
  }
}

function stringArgument(args: Record<string, unknown>, key: string): string | undefined {
  const value = args[key]
  if (value === undefined) return undefined
  if (typeof value !== 'string' || value.length === 0) {
    throw new OntoshipError('BAD_ARGUMENT', `"${key}" must be a non-empty string`)
  }
  return value
}

function recordOf(value: unknown): Record<string, unknown> {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) {
    throw new OntoshipError('BAD_ARGUMENT', 'arguments must be a JSON object')
  }
  return value as Record<string, unknown>
}

function errorMessage(error: unknown): string {
  return error instanceof Error ? error.message : String(error)
}

/** The dsh-launched profile, with the scripted host's explicit no-profile label. */
function profileNameOf(ctx: HostContext): string {
  const profile = ctx.get('profileContext') as { readonly name?: unknown } | undefined
  return typeof profile?.name === 'string' && profile.name !== ''
    ? profile.name
    : 'none (host booted without a profile)'
}

/** The harness home of this profile; the layout data lives under it. */
function harnessHomeOf(ctx: HostContext, config: Config): string {
  if (config.dataDir !== undefined) return config.dataDir
  const profile = ctx.get('profileContext') as { readonly home?: unknown } | undefined
  if (typeof profile?.home !== 'string' || profile.home === '') {
    throw new OntoshipError(
      'NO_PROFILE_CONTEXT',
      'ontoship-layouts requires a dsh-launched profile (no profileContext.home); set config.dataDir for a host booted without a profile',
    )
  }
  return join(profile.home, 'ontoship')
}

/** Mount the plugin. */
export function apply(ctx: HostContext, config: Config = {}): void {
  const dataDir = harnessHomeOf(ctx, config)
  const profileName = profileNameOf(ctx)
  const loader = new LayoutsLoader({ dataDir, examplePath: shippedExamplePath(import.meta.url) })
  const batches = new BatchStore()
  const providerName = config.subagentProvider ?? 'spawn'

  const install = (state: LayoutsState): void => {
    if (state.ok) {
      const layout = state.layouts.layouts.find(entry => entry.active)
      ctx.logger.info(`ontoship: layouts loaded from ${state.path} (layout ${layout?.name ?? 'none'}, sha256 ${state.hash.slice(0, 12)})`)
      return
    }
    ctx.logger.error(`ontoship: ${state.error.message}`)
  }

  install(loader.load())
  ctx.effect(() => loader.watch(
    (state) => {
      install(state)
      if (state.ok) ctx.logger.info('ontoship: layouts file changed; the next batch uses the new document')
    },
    error => ctx.logger.error(`ontoship: layouts watcher failed: ${errorMessage(error)}`),
  ))

  // Provisional batch boundary: one batch per agent turn. A consilium run that
  // spans several turns would re-pin between them; see the TODO in
  // `src/batch.ts` — the operator decision belongs to `BatchStore`'s callers.
  // One batch per agent turn: a turn opens with the document current at that
  // moment, and an edit reaches the next turn, never the run in flight.
  ctx.on('session/event', (session: HostSession, event: { type: string }) => {
    if (event.type === 'turn/start') {
      try {
        batches.open(String(session.id), loader.requireState(), new Date())
      } catch (error) {
        ctx.logger.error(`ontoship: cannot pin the layout batch: ${errorMessage(error)}`)
      }
    } else if (event.type === 'turn/end') {
      batches.close(String(session.id))
    }
  })

  const rolesCheck: HostToolDefinition = {
    name: 'roles_check',
    description:
      'Report the active OntoShip route layout: profile, layout name, pool, every role with its '
      + 'route (provider/model/effort) and the roles the layout leaves uncovered. Calls no model.',
    parameters: {
      type: 'object',
      additionalProperties: false,
      properties: {},
    },
    output: {
      schema: {
        type: 'object',
        additionalProperties: false,
        properties: { report: { type: 'string' } },
        required: ['report'],
      },
      render: (_args, value) => [{ type: 'text', text: (value as { report: string }).report }],
    },
    async execute() {
      const report = checkRoles(loader.requireState(), profileName)
      return { report: report.text }
    },
  }

  const spawnRole: HostToolDefinition = {
    name: 'spawn_role',
    description:
      'Start a subagent on the route the active OntoShip layout assigns to `role`: the provider, '
      + 'model and reasoning effort come from the layout, never from the parent session. The active '
      + 'layout is pinned for the current turn, so a file edit applies to the next turn. Refuses '
      + 'immediately when the role is not described, the route is dead, no layout is active, or the '
      + 'route waits out a peak window; a wait is never performed automatically.',
    parameters: {
      type: 'object',
      additionalProperties: false,
      properties: {
        role: {
          type: 'string',
          description: 'Role name from the active layout, e.g. `critic` or `curator`.',
        },
        prompt: {
          type: 'string',
          description: 'The complete, self-contained task for the child; it does not see this conversation.',
        },
        description: {
          type: 'string',
          description: 'Short (3-5 word) task label for display.',
        },
        name: {
          type: 'string',
          description: 'Optional short child name: lower-case letters, digits, hyphens; at most 32 characters.',
        },
        cwd: {
          type: 'string',
          description: 'Working directory for the child; omit to inherit the parent directory.',
        },
      },
      required: ['role', 'prompt'],
    },
    output: {
      schema: {
        type: 'object',
        additionalProperties: false,
        properties: {
          kind: { type: 'string', const: 'activation' },
          name: { type: 'string' },
          role: { type: 'string' },
          route: { type: 'string' },
          provider: { type: 'string' },
          model: { type: 'string' },
          effort: { type: 'string' },
        },
        required: ['kind', 'name', 'role', 'route', 'provider', 'model', 'effort'],
      },
      render: (_args, value) => {
        const started = value as { name: string; role: string; route: string }
        return [{ type: 'text', text: `started ${started.name} as ${started.role} on route ${started.route}` }]
      },
    },
    async execute(rawArgs, exec) {
      const args = recordOf(rawArgs)
      const role = stringArgument(args, 'role')
      const prompt = stringArgument(args, 'prompt')
      if (role === undefined) throw new OntoshipError('BAD_ARGUMENT', '"role" is required')
      if (prompt === undefined) throw new OntoshipError('BAD_ARGUMENT', '"prompt" is required')
      const parent = exec.agent
      if (parent === undefined) {
        throw new OntoshipError('NO_PARENT_AGENT', 'spawn_role requires a calling agent')
      }
      const now = new Date()
      const batch = batches.getOrOpen(String(parent.session.id), loader.requireState(), now)
      const llm = ctx.get('llm')
      if (llm === undefined || typeof (llm as ModelCatalog).listModels !== 'function') {
        throw new OntoshipError('LLM_UNAVAILABLE', 'the `llm` service is unavailable, so route liveness cannot be verified')
      }
      // Provisional: resolves the role's route only; pool round-robin is the
      // open seam named in `src/resolve.ts`.
      const resolved = await resolveRole({
        state: batch.state,
        role,
        now,
        isAlive: (route: Route) => catalogIsAlive(llm as ModelCatalog, route),
      })
      const label = stringArgument(args, 'description') ?? `spawn_role ${role}`
      const childName = stringArgument(args, 'name')
      const cwd = stringArgument(args, 'cwd')
      let started: { readonly childId: unknown; readonly name: string }
      try {
        started = await ctx.subagents.startActivation({
          provider: providerName,
          label,
          ...childName === undefined ? {} : { name: childName },
          ...cwd === undefined ? {} : { cwd },
          prompt: [{ type: 'text', text: prompt }],
          parent,
          agentOptions: {
            provider: resolved.route.provider,
            model: resolved.route.model,
            reasoningEffort: resolved.route.effort,
          },
          signal: exec.signal,
          delivery: 'parent',
        })
      } catch (error) {
        throw new OntoshipError(
          'SPAWN_FAILED',
          `subagent provider "${providerName}" refused the child on route "${resolved.route.name}": ${errorMessage(error)}`,
        )
      }
      try {
        loader.journal.append({
          role,
          route: resolved.route.name,
          time: now.toISOString(),
          session: String(started.childId),
        })
      } catch (error) {
        throw new OntoshipError(
          'JOURNAL_FAILED',
          `child ${started.name} (${String(started.childId)}) started on route "${resolved.route.name}" `
          + `but the journal append failed: ${errorMessage(error)}`,
        )
      }
      return {
        kind: 'activation' as const,
        name: started.name,
        role,
        route: resolved.route.name,
        provider: resolved.route.provider,
        model: resolved.route.model,
        effort: resolved.route.effort,
      }
    },
  }

  ctx.effect(() => ctx.tools.register(rolesCheck))
  ctx.effect(() => ctx.tools.register(spawnRole))
}

