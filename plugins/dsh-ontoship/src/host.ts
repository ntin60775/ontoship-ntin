/**
 * Host adapter: registers the batch, spawn and coverage tools on the Cordis
 * tool registry and starts a child through the live `subagents` provider with
 * the route's explicit provider, model and effort. Every decision that can be
 * tested lives in the pure modules; this file only wires them to the host.
 */
import { join } from 'node:path'
import { askFormatViolations, isOntoshipProject } from './ask-format.ts'
import { BatchStore } from './batch.ts'
import { OntoshipError } from './errors.ts'
import { LayoutsLoader, refuseNotConfigured } from './loader.ts'
import { panelSnapshot } from './panel.ts'
import { PANEL_CHANNEL, PANEL_READ, PANEL_WRITE } from './protocol.ts'
import { catalogIsAlive, resolveRole } from './resolve.ts'
import { checkRoles, rolesCheckResult } from './roles-check.ts'
import type { LayoutsState, ModelCatalog, Route } from './types.ts'
import { writeLayouts } from './writer.ts'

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

/** Model-facing parameters of `spawn_batch_begin`. */
export const BATCH_BEGIN_PARAMETERS = {
  type: 'object',
  additionalProperties: false,
  properties: {},
} as const

/** Model-facing parameters of `spawn_batch_end`. */
export const BATCH_END_PARAMETERS = {
  type: 'object',
  additionalProperties: false,
  properties: {},
} as const

/**
 * Model-facing parameters of `spawn_role`. The skill names the role and the
 * slot, never a provider, a model or an effort.
 */
export const SPAWN_ROLE_PARAMETERS = {
  type: 'object',
  additionalProperties: false,
  properties: {
    role: {
      type: 'string',
      description: 'Role name from the active layout, declared in its `roles` table.',
    },
    slot: {
      type: 'string',
      enum: ['role', 'pool'],
      description: '`role` uses the role route; `pool` takes the next pool route round-robin within the batch.',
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
} as const

interface HostSession {
  readonly id: unknown
}

interface HostAgent {
  readonly session: HostSession
}

/** A `tools/pre-execute` call before dispatch and approval. */
interface HostPreToolExecution {
  readonly name: string
  readonly arguments: unknown
  readonly agent?: HostAgent
  readonly signal: AbortSignal
}

/** The pre-execute decision subset this plugin returns. */
type HostPreToolDecision =
  | { readonly kind: 'allow' }
  | { readonly kind: 'deny'; readonly reason: string }
  | { readonly kind: 'cancel' }
  | { readonly kind: 'ask'; readonly reason?: string }

/** The session working directory the host exposes for project detection. */
interface HostWorkingDirectory {
  get(session: HostSession): string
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

interface HostConnection {
  readonly rpc: {
    handle(
      channel: string,
      handler: (
        endpoint: string,
        payload: unknown,
        signal: AbortSignal,
        peer: { readonly principal: { readonly kind: string } },
      ) => Promise<
        | { readonly ok: true; readonly value: unknown }
        | { readonly ok: false; readonly error: { readonly code: string; readonly message: string; readonly details: object } }
      >,
    ): () => Promise<void>
  }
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
  on(
    event: 'tools/pre-execute',
    listener: (exec: HostPreToolExecution, next: () => Promise<HostPreToolDecision>) => Promise<HostPreToolDecision>,
  ): () => void
  inject(services: readonly string[], callback: (scope: HostContext) => void): void
  effect(callback: () => (() => void) | void): () => void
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

function sessionIdOf(exec: ToolExec): string {
  if (exec.agent === undefined) {
    throw new OntoshipError('NO_PARENT_AGENT', 'this tool requires a calling agent (exec.agent was undefined)')
  }
  return String(exec.agent.session.id)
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
  const loader = new LayoutsLoader({ dataDir })
  const batches = new BatchStore()
  const providerName = config.subagentProvider ?? 'spawn'

  const install = (state: LayoutsState): void => {
    if (state.ok) {
      const layout = state.layouts.layouts.find(entry => entry.active)
      ctx.logger.info(`ontoship: layouts loaded from ${state.path} (layout ${layout?.name ?? 'none'}, sha256 ${state.hash.slice(0, 12)})`)
      return
    }
    if (!state.configured) {
      ctx.logger.info(`ontoship: раскладка не настроена: ${state.path}; создайте раскладку в панели «Раскладки Онтошип»`)
      return
    }
    ctx.logger.error(`ontoship: ${state.error.message}`)
  }

  install(loader.load())
  ctx.on('tools/pre-execute', async (exec, next) => {
    if (exec.name !== 'ask_user_question' || exec.agent === undefined) return next()
    const workingDirectory = ctx.get('workingDirectory') as HostWorkingDirectory | undefined
    if (workingDirectory === undefined) return next()
    if (!isOntoshipProject(workingDirectory.get(exec.agent.session))) return next()
    const violations = askFormatViolations(exec.arguments)
    if (violations.length === 0) return next()
    return { kind: 'deny', reason: violations.join(' ') }
  })
  ctx.effect(() => loader.watch(
    (state) => {
      install(state)
      if (state.ok) ctx.logger.info('ontoship: layouts file changed; the next batch uses the new document')
    },
    error => ctx.logger.error(`ontoship: layouts watcher failed: ${errorMessage(error)}`),
  ))

  // The browser panel reaches the same loader through one authenticated
  // channel; both endpoints return the panel read model, so the browser never
  // parses or writes the file itself.
  //
  // `webServer` is declared together with `connection` on purpose: the channel
  // route is mounted on the web server, so registering it before that service
  // exists leaves the panel without a route until the plugin is re-activated.
  ctx.inject(['connection', 'webServer'], (scope) => {
    const connection = scope.get('connection') as HostConnection | undefined
    if (connection === undefined) return
    connection.rpc.handle(PANEL_CHANNEL, async (endpoint, payload, _signal, peer) => {
      if (peer.principal.kind !== 'owner') {
        return {
          ok: false as const,
          error: { code: 'PANEL_FORBIDDEN', message: 'the layouts panel requires owner access', details: {} },
        }
      }
      try {
        if (endpoint === PANEL_READ) {
          return { ok: true as const, value: panelSnapshot(loader.requireState(), profileName) }
        }
        if (endpoint === PANEL_WRITE) {
          const args = recordOf(payload)
          const rawExpected = args.expectedHash
          let expectedHash: string | undefined
          if (rawExpected !== undefined) {
            if (typeof rawExpected !== 'string' || rawExpected.length === 0) {
              throw new OntoshipError('BAD_ARGUMENT', '"expectedHash" must be a non-empty string')
            }
            expectedHash = rawExpected
          }
          const written = writeLayouts(loader, args.document, expectedHash)
          ctx.logger.info(`ontoship: layouts written through the panel (sha256 ${written.hash.slice(0, 12)}, ${written.bytes} bytes)`)
          return { ok: true as const, value: panelSnapshot(written.state, profileName) }
        }
        return {
          ok: false as const,
          error: { code: 'PANEL_ENDPOINT', message: `unknown layouts endpoint "${endpoint}"`, details: {} },
        }
      } catch (error) {
        return {
          ok: false as const,
          error: {
            code: error instanceof OntoshipError ? error.code : 'PANEL_FAILED',
            message: errorMessage(error).replace(/^\[[^\]]+\] /, ''),
            details: error instanceof OntoshipError ? error.details : {},
          },
        }
      }
    })
  })

  const rolesCheck: HostToolDefinition = {
    name: 'roles_check',
    description:
      'Report the active OntoShip route layout: profile, layout name, pool, every role with its '
      + 'route (provider/model/effort) and the roles the layout leaves uncovered. Calls no model. '
      + 'Fails when the report names a gap, so a clean status means full coverage.',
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
      return rolesCheckResult(checkRoles(loader.requireState(), profileName))
    },
  }

  const batchBegin: HostToolDefinition = {
    name: 'spawn_batch_begin',
    description:
      'Open one spawn run. Pins the active OntoShip layout and the layouts.yaml sha256 for the whole '
      + 'run: an edit to the file between this call and spawn_batch_end changes neither a role route '
      + 'nor a pool slot; the next batch applies it. Refuses while a batch is already open.',
    parameters: BATCH_BEGIN_PARAMETERS,
    output: {
      schema: {
        type: 'object',
        additionalProperties: false,
        properties: {
          kind: { type: 'string', const: 'batch_begin' },
          batch: { type: 'string' },
          layout: { type: 'string' },
          hash: { type: 'string' },
          opened_at: { type: 'string' },
        },
        required: ['kind', 'batch', 'layout', 'hash', 'opened_at'],
      },
      render: (_args, value) => {
        const started = value as { batch: string; layout: string }
        return [{ type: 'text', text: `opened spawn batch ${started.batch} on layout ${started.layout}` }]
      },
    },
    async execute(_args, exec) {
      const sessionId = sessionIdOf(exec)
      const batch = batches.open(sessionId, loader.requireState(), new Date())
      return {
        kind: 'batch_begin' as const,
        batch: batch.id,
        layout: batch.layout,
        hash: batch.hash,
        opened_at: batch.openedAt,
      }
    },
  }

  const batchEnd: HostToolDefinition = {
    name: 'spawn_batch_end',
    description:
      'Close the current spawn run. After it, the next spawn_batch_begin pins the layouts.yaml as it '
      + 'is then. Refuses when no batch is open.',
    parameters: BATCH_END_PARAMETERS,
    output: {
      schema: {
        type: 'object',
        additionalProperties: false,
        properties: {
          kind: { type: 'string', const: 'batch_end' },
          batch: { type: 'string' },
          closed_at: { type: 'string' },
        },
        required: ['kind', 'batch', 'closed_at'],
      },
      render: (_args, value) => {
        const closed = value as { batch: string }
        return [{ type: 'text', text: `closed spawn batch ${closed.batch}` }]
      },
    },
    async execute(_args, exec) {
      const batch = batches.close(sessionIdOf(exec))
      return { kind: 'batch_end' as const, batch: batch.id, closed_at: new Date().toISOString() }
    },
  }

  const spawnRole: HostToolDefinition = {
    name: 'spawn_role',
    description:
      'Start a subagent inside the open spawn batch on a route from the active OntoShip layout: the '
      + 'provider, model and reasoning effort come from the layout, never from the parent session. '
      + '`slot: "pool"` takes the next route of the layout pool round-robin within the batch; '
      + '`slot: "role"` (default) uses the role route. A peak twin applies to the chosen base route. '
      + 'Refuses immediately when the role is not described, the route is dead, no batch is open, or '
      + 'the route waits out a peak window; a wait is never performed automatically.',
    parameters: SPAWN_ROLE_PARAMETERS,
    output: {
      schema: {
        type: 'object',
        additionalProperties: false,
        properties: {
          kind: { type: 'string', const: 'activation' },
          name: { type: 'string' },
          role: { type: 'string' },
          slot: { type: 'string', enum: ['role', 'pool'] },
          route: { type: 'string' },
          provider: { type: 'string' },
          model: { type: 'string' },
          effort: { type: 'string' },
        },
        required: ['kind', 'name', 'role', 'slot', 'route', 'provider', 'model', 'effort'],
      },
      render: (_args, value) => {
        const started = value as { name: string; role: string; route: string; slot: string }
        return [{ type: 'text', text: `started ${started.name} as ${started.role} (${started.slot} slot) on route ${started.route}` }]
      },
    },
    async execute(rawArgs, exec) {
      const args = recordOf(rawArgs)
      const role = stringArgument(args, 'role')
      const prompt = stringArgument(args, 'prompt')
      if (role === undefined) throw new OntoshipError('BAD_ARGUMENT', '"role" is required')
      if (prompt === undefined) throw new OntoshipError('BAD_ARGUMENT', '"prompt" is required')
      const slot = args.slot ?? 'role'
      if (slot !== 'role' && slot !== 'pool') {
        throw new OntoshipError('BAD_ARGUMENT', '"slot" must be "role" or "pool"')
      }
      const parent = exec.agent
      if (parent === undefined) {
        throw new OntoshipError('NO_PARENT_AGENT', 'spawn_role requires a calling agent (exec.agent was undefined)')
      }
      refuseNotConfigured(loader.requireState())
      const batch = batches.require(String(parent.session.id))
      const poolRoute = slot === 'pool' ? batch.peekPoolRoute() : undefined
      const now = new Date()
      const llm = ctx.get('llm')
      if (llm === undefined || typeof (llm as ModelCatalog).listModels !== 'function') {
        throw new OntoshipError('LLM_UNAVAILABLE', 'the `llm` service is unavailable, so route liveness cannot be verified')
      }
      const resolved = await resolveRole({
        state: batch.state,
        role,
        now,
        isAlive: (route: Route) => catalogIsAlive(llm as ModelCatalog, route),
        ...poolRoute === undefined ? {} : { poolRoute },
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
      if (slot === 'pool') batch.commitPoolSlot()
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
        slot,
        route: resolved.route.name,
        provider: resolved.route.provider,
        model: resolved.route.model,
        effort: resolved.route.effort,
      }
    },
  }

  ctx.effect(() => ctx.tools.register(rolesCheck))
  ctx.effect(() => ctx.tools.register(batchBegin))
  ctx.effect(() => ctx.tools.register(batchEnd))
  ctx.effect(() => ctx.tools.register(spawnRole))
}
