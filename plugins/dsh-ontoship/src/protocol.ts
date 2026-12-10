/**
 * Wire names shared by the Host panel channel and the browser half. A channel
 * is one authenticated prefix; the two endpoints are whole-document read and
 * whole-document write.
 */
export const PANEL_CHANNEL = '/ontoship'
export const PANEL_READ = 'layouts/read'
export const PANEL_WRITE = 'layouts/write'

/** Body of `layouts/write`. `expectedHash` is the sha256 the caller read. */
export interface PanelWriteRequest {
  readonly document: unknown
  readonly expectedHash?: string
}