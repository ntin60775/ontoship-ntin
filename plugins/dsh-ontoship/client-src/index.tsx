/**
 * Browser half of the layouts plugin: one page in the main panel and one
 * sidebar entry that opens it. Data comes only from the Host channel; this
 * module holds no file access.
 */
import { createPanelApi, type ConnectionLike, type PanelApi } from './api.ts'
import { LayoutsPage, type LayoutsPageInjected } from './LayoutsPage.tsx'

/** Services this Client plugin waits for. */
export const inject = ['slots', 'connection']

interface SlotsLike {
  inject(slot: string, callback: () => unknown): unknown
  register(options: Record<string, unknown>, component: unknown): unknown
}

interface ClientContext {
  readonly slots: SlotsLike
  readonly connection?: ConnectionLike
  get(service: string): unknown
}

/** Panel id shared by the main slot and the sidebar entry. */
const PANEL_ID = 'ontoship-layouts'

function LayoutsIcon({ size = 16 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 16 16" fill="none" aria-hidden="true">
      <rect x="2" y="2.5" width="12" height="3.2" rx="1" stroke="currentColor" strokeWidth="1.2" />
      <rect x="2" y="7.2" width="7.2" height="6.3" rx="1" stroke="currentColor" strokeWidth="1.2" />
      <rect x="10.6" y="7.2" width="3.4" height="6.3" rx="1" stroke="currentColor" strokeWidth="1.2" />
    </svg>
  )
}

/**
 * Mount the layouts page and its sidebar entry.
 * @param ctx - Client root context.
 */
export function apply(ctx: ClientContext): void {
  const connection = ctx.connection ?? ctx.get('connection') as ConnectionLike | undefined
  if (connection === undefined) {
    throw new Error('ontoship-layouts: the Client Connection service is unavailable')
  }
  const api: PanelApi = createPanelApi(connection)

  ctx.slots.inject('main', () => ctx.slots.register({
    name: 'main',
    key: PANEL_ID,
    inject: (): LayoutsPageInjected => ({ api }),
  }, LayoutsPage))

  ctx.slots.inject('sidebar.panellist', () => ctx.slots.register({
    name: 'sidebar.panellist',
    id: PANEL_ID,
    order: 30,
    label: () => 'Раскладки Онтошип',
  }, LayoutsIcon))
}