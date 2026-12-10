/**
 * The layouts panel: one screen over the active document. Every interaction
 * sends a whole validated document to the Host channel; the panel never writes
 * the file itself and re-reads the Host's answer, so a refused or conflicting
 * edit leaves the file untouched.
 */
import { useEffect, useRef, useState } from 'react'
import type { ReactElement, ReactNode } from 'react'
import type { PanelSnapshot } from '../src/panel.ts'
import { routeEditProblem, type RouteFields } from '../src/route-edit.ts'
import type { PanelApi } from './api.ts'
import { PanelError } from './api.ts'
import { PANEL_CSS } from './styles.ts'

interface DocRoute {
  name: string
  provider: string
  model: string
  effort: string
  family: string
  peak: string
  peak_target?: string
}

interface DocLayout {
  name: string
  active: boolean
  purpose?: string
  pool: string[]
  roles: Record<string, string | null>
}

interface DocWindow {
  name: string
  timezone: string
  weekdays: string[]
  start: string
  end: string
}

interface Doc {
  version: 1
  peak_windows: DocWindow[]
  routes: DocRoute[]
  layouts: DocLayout[]
}

interface Notice {
  readonly kind: 'ok' | 'error'
  readonly text: string
  readonly code?: string
}

/** Injected into the page slot. */
export interface LayoutsPageInjected {
  readonly api: PanelApi
}

/**
 * A "?" next to a label: the explanation stays hidden until the reader asks for
 * it, and closes on Escape or a click anywhere else.
 */
function Hint({ label, children }: { label: string; children: ReactNode }): ReactElement {
  const [open, setOpen] = useState(false)
  const ref = useRef<HTMLSpanElement>(null)
  useEffect(() => {
    if (!open) return undefined
    const outside = (event: MouseEvent): void => {
      if (event.target instanceof Node && ref.current?.contains(event.target) === true) return
      setOpen(false)
    }
    const escape = (event: KeyboardEvent): void => {
      if (event.key === 'Escape') setOpen(false)
    }
    document.addEventListener('mousedown', outside)
    document.addEventListener('keydown', escape)
    return () => {
      document.removeEventListener('mousedown', outside)
      document.removeEventListener('keydown', escape)
    }
  }, [open])
  return (
    <span className="ont-help" ref={ref}>
      <button
        type="button"
        className="ont-help-btn"
        aria-label={label}
        aria-expanded={open}
        onClick={() => setOpen(value => !value)}
      >
        ?
      </button>
      {open && <span className="ont-help-pop" role="tooltip">{children}</span>}
    </span>
  )
}

function cloneDoc(snapshot: PanelSnapshot): Doc {
  return JSON.parse(JSON.stringify(snapshot.document)) as Doc
}

function errorOf(error: unknown): Notice {
  if (error instanceof PanelError) return { kind: 'error', text: error.message, code: error.code }
  return { kind: 'error', text: error instanceof Error ? error.message : String(error) }
}

function clockOf(iso: string): string {
  return iso.slice(11, 16)
}

function dateOf(iso: string): string {
  return `${iso.slice(8, 10)}.${iso.slice(5, 7)}`
}

function currentClock(now: string, zone: string): string {
  return new Intl.DateTimeFormat('ru-RU', {
    timeZone: zone,
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(now))
}

function statusText(snapshot: PanelSnapshot): string {
  if (snapshot.activePeak !== null) {
    return `пик «${snapshot.activePeak.name}» до ${clockOf(snapshot.activePeak.closesAt)}`
  }
  if (snapshot.nextPeak !== null) {
    return `не пик · следующий ${dateOf(snapshot.nextPeak.opensAt)} в ${clockOf(snapshot.nextPeak.opensAt)}`
  }
  return 'не пик · окон нет'
}

function roleRoute(routeName: string | null, routes: readonly DocRoute[], peak: PanelSnapshot['activePeak']): string {
  if (routeName === null) return '—'
  const route = routes.find(candidate => candidate.name === routeName)
  if (route === undefined) return `${routeName} (нет такого маршрута)`
  if (peak !== null && route.peak === 'route' && route.peak_target !== undefined) {
    return `${routeName} → в пик ${route.peak_target}`
  }
  return routeName
}

function routeLevel(routeName: string | null, routes: readonly DocRoute[]): string {
  if (routeName === null) return ''
  return routes.find(candidate => candidate.name === routeName)?.effort ?? ''
}

function usedBy(routeName: string, layouts: readonly DocLayout[]): string {
  return layouts
    .filter(layout =>
      layout.pool.includes(routeName)
      || Object.values(layout.roles).some(route => route === routeName))
    .map(layout => layout.name)
    .join(' · ')
}

function fieldsOf(route: DocRoute): RouteFields {
  return { provider: route.provider, model: route.model, effort: route.effort, family: route.family }
}

/** A route row's identity fields: edited as one draft and written together. */
function RouteIdentity({ route, editable, onSave }: {
  readonly route: DocRoute
  readonly editable: boolean
  readonly onSave: (name: string, fields: RouteFields) => void
}) {
  const [draft, setDraft] = useState<RouteFields>(() => fieldsOf(route))
  const [familyTouched, setFamilyTouched] = useState(false)
  const [problem, setProblem] = useState<string | undefined>(undefined)

  useEffect(() => {
    setDraft(fieldsOf(route))
    setFamilyTouched(false)
    setProblem(undefined)
  }, [route.name, route.provider, route.model, route.effort, route.family])

  const dirty = (['provider', 'model', 'effort', 'family'] as const)
    .some(field => draft[field] !== route[field])

  function edit(field: keyof RouteFields, value: string): void {
    setDraft(current => ({ ...current, [field]: value }))
    if (field === 'family') setFamilyTouched(true)
    setProblem(undefined)
  }

  function save(): void {
    const refusal = routeEditProblem(fieldsOf(route), draft, familyTouched)
    if (refusal !== undefined) {
      setProblem(refusal)
      return
    }
    onSave(route.name, {
      provider: draft.provider.trim(),
      model: draft.model.trim(),
      effort: draft.effort.trim(),
      family: draft.family.trim(),
    })
  }

  return (
    <>
      <td>
        <input
          className="ont-input wide"
          size={Math.max(18, draft.provider.length + 2)}
          value={draft.provider}
          disabled={!editable}
          aria-label={`провайдер маршрута ${route.name}`}
          onChange={event => edit('provider', event.target.value)}
        />
      </td>
      <td>
        <input
          className="ont-input wide"
          size={Math.max(18, draft.model.length + 2)}
          value={draft.model}
          disabled={!editable}
          aria-label={`модель маршрута ${route.name}`}
          onChange={event => edit('model', event.target.value)}
        />
      </td>
      <td>
        <input
          className="ont-input wide"
          size={Math.max(14, draft.family.length + 2)}
          value={draft.family}
          disabled={!editable}
          aria-label={`семейство маршрута ${route.name}`}
          title="семейство не выводится из идентификатора модели: правь его вместе с провайдером и моделью"
          onChange={event => edit('family', event.target.value)}
        />
      </td>
      <td>
        <input
          className="ont-input sm"
          size={Math.max(8, draft.effort.length + 2)}
          value={draft.effort}
          disabled={!editable}
          aria-label={`уровень маршрута ${route.name}`}
          onChange={event => edit('effort', event.target.value)}
        />
      </td>
      <td className="ont-savecell">
        <button
          type="button"
          className="ont-save"
          disabled={!editable || !dirty}
          aria-label={`сохранить маршрут ${route.name}`}
          onClick={save}
        >
          сохранить
        </button>
        {problem !== undefined && <span className="ont-problem" role="alert">{problem}</span>}
      </td>
    </>
  )
}

/**
 * Render the layouts panel.
 * @param props - injected Host API.
 */
export function LayoutsPage({ api }: LayoutsPageInjected) {
  const [snapshot, setSnapshot] = useState<PanelSnapshot | undefined>(undefined)
  const [error, setError] = useState<Notice | undefined>(undefined)
  const [notice, setNotice] = useState<Notice | undefined>(undefined)
  const [busy, setBusy] = useState(false)
  const [tick, setTick] = useState(0)
  /** The layout whose purpose line is open for editing. */
  const [purposeEdit, setPurposeEdit] = useState<string | undefined>(undefined)
  const busyRef = useRef(false)
  const mounted = useRef(true)

  useEffect(() => {
    mounted.current = true
    const controller = new AbortController()
    let timer: ReturnType<typeof setTimeout> | undefined
    const load = async (): Promise<void> => {
      if (busyRef.current) return
      try {
        const next = await api.read(controller.signal)
        if (!mounted.current) return
        setSnapshot(next)
        setError(undefined)
      } catch (cause) {
        if (!mounted.current || controller.signal.aborted) return
        // A broken layouts file must not leave the previous document on
        // screen pretending to be current; a lost connection may.
        if (cause instanceof PanelError && cause.code.startsWith('LAYOUTS_')) setSnapshot(undefined)
        setError(errorOf(cause))
      }
    }
    const tickLoop = (): void => {
      void load().finally(() => {
        if (!mounted.current) return
        timer = setTimeout(tickLoop, 1500)
      })
    }
    tickLoop()
    return () => {
      mounted.current = false
      controller.abort()
      if (timer !== undefined) clearTimeout(timer)
    }
  }, [api])

  async function commit(next: Doc, okText: string): Promise<void> {
    if (snapshot === undefined || busyRef.current) return
    busyRef.current = true
    setBusy(true)
    setNotice(undefined)
    try {
      const written = await api.write(next, snapshot.hash)
      if (!mounted.current) return
      setSnapshot(written)
      setError(undefined)
      setNotice({ kind: 'ok', text: okText })
    } catch (cause) {
      if (!mounted.current) return
      setNotice(errorOf(cause))
      setTick(value => value + 1)
    } finally {
      busyRef.current = false
      if (mounted.current) setBusy(false)
    }
  }

  const doc = snapshot === undefined ? undefined : cloneDoc(snapshot)
  const active = doc?.layouts.find(layout => layout.active)
  const routes = doc?.routes ?? []
  const editable = !busy && doc !== undefined && active !== undefined

  function mutate(change: (document: Doc, layout: DocLayout) => void, okText: string): void {
    if (doc === undefined || active === undefined) return
    const next: Doc = JSON.parse(JSON.stringify(doc)) as Doc
    const layout = next.layouts.find(candidate => candidate.active)
    if (layout === undefined) return
    change(next, layout)
    void commit(next, okText)
  }

  function activateLayout(name: string): void {
    if (doc === undefined || snapshot === undefined || active?.name === name) return
    const next: Doc = JSON.parse(JSON.stringify(doc)) as Doc
    for (const layout of next.layouts) layout.active = layout.name === name
    void commit(next, `раскладка «${name}» активна`)
  }

  function setRoleRoute(role: string, value: string): void {
    mutate((_document, layout) => {
      layout.roles[role] = value === '__none__' ? null : value
    }, `маршрут роли «${role}» сохранён`)
  }

  /** The layout's "when to choose" line: an empty value drops the key. */
  function savePurpose(layoutName: string, value: string): void {
    const layout = doc?.layouts.find(candidate => candidate.name === layoutName)
    if (layout === undefined || doc === undefined) return
    const next = value.trim()
    if ((layout.purpose ?? '') === next) return
    const copy: Doc = JSON.parse(JSON.stringify(doc)) as Doc
    const target = copy.layouts.find(candidate => candidate.name === layoutName)
    if (target === undefined) return
    if (next === '') delete target.purpose
    else target.purpose = next
    void commit(copy, next === ''
      ? `назначение раскладки «${layoutName}» очищено`
      : `назначение раскладки «${layoutName}» сохранено`)
  }

  function saveRoute(routeName: string, fields: RouteFields): void {
    const route = routes.find(candidate => candidate.name === routeName)
    if (route === undefined) return
    if ((['provider', 'model', 'effort', 'family'] as const).every(field => route[field] === fields[field])) return
    mutate((document) => {
      const target = document.routes.find(candidate => candidate.name === routeName)
      if (target === undefined) return
      target.provider = fields.provider
      target.model = fields.model
      target.effort = fields.effort
      target.family = fields.family
    }, `маршрут «${routeName}» сохранён`)
  }

  function setPeak(routeName: string, value: string): void {
    mutate((document) => {
      const route = document.routes.find(candidate => candidate.name === routeName)
      if (route === undefined) return
      route.peak = value
      if (value !== 'route') {
        delete route.peak_target
        return
      }
      const sameFamily = document.routes.find(candidate =>
        candidate.name !== routeName
        && candidate.family === route.family
        && candidate.peak !== 'wait')
      if (sameFamily !== undefined) route.peak_target = sameFamily.name
      else delete route.peak_target
    }, `пик маршрута «${routeName}» сохранён`)
  }

  function setPeakTarget(routeName: string, target: string): void {
    mutate((document) => {
      const route = document.routes.find(candidate => candidate.name === routeName)
      if (route !== undefined) route.peak_target = target
    }, `пиковый двойник «${routeName}» сохранён`)
  }

  function addPool(routeName: string): void {
    if (routeName === '') return
    mutate((_document, layout) => {
      if (!layout.pool.includes(routeName)) layout.pool.push(routeName)
    }, `маршрут «${routeName}» добавлен в пул`)
  }

  function removePool(index: number): void {
    mutate((_document, layout) => {
      layout.pool.splice(index, 1)
    }, 'маршрут убран из пула')
  }

  const poolFamilies = new Set((active?.pool ?? [])
    .map(name => routes.find(route => route.name === name)?.family)
    .filter((family): family is string => family !== undefined))
  const poolCandidates = active === undefined ? [] : routes
    .filter(route =>
      !active.pool.includes(route.name)
      && route.peak !== 'wait'
      && !poolFamilies.has(route.family))
    .map(route => route.name)

  return (
    <div className="ont-panel">
      <style>{PANEL_CSS}</style>
      <div className="ont-shell">
        <div className="ont-head">
          <h1>Раскладки Онтошип</h1>
          <span className="ont-crumb">OntoShip · машинные настройки</span>
          <span className="ont-clock">
            {snapshot === undefined
              ? 'нет данных'
              : (
                <>
                  <span className={`ont-dot${snapshot.activePeak === null ? '' : ' peak'}`} />
                  {currentClock(snapshot.now, snapshot.displayZone)} · {statusText(snapshot)}
                </>
              )}
          </span>
        </div>

        {error !== undefined && (
          <div className="ont-banner error" role="alert">
            {error.code !== undefined && <span className="code">[{error.code}] </span>}
            <span className="ont-error-text">{error.text}</span>
          </div>
        )}
        {notice !== undefined && (
          <div className={`ont-banner ${notice.kind}`} role="status" aria-live="polite">
            {notice.code !== undefined && <span className="code">[{notice.code}] </span>}
            <span className="ont-error-text">{notice.text}</span>
          </div>
        )}

        {snapshot === undefined
          ? <div className="ont-empty">{error === undefined ? 'загрузка раскладок…' : 'раскладки не прочитаны — см. ошибку выше'}</div>
          : (
            <>
              <div className="ont-grid">
                <div className="ont-card">
                  <h2>Раскладки Онтошип</h2>
                  <div className="ont-presets">
                    {snapshot.document.layouts.map(layout => (
                      <div
                        key={`${layout.name}:${snapshot.hash}:${tick}`}
                        className={`ont-preset${layout.active ? ' active' : ''}`}
                      >
                        <button
                          type="button"
                          className="ont-preset-head"
                          aria-pressed={layout.active}
                          disabled={busy}
                          onClick={() => activateLayout(layout.name)}
                        >
                          <span className="mark" />
                          <span className="name">{layout.name}</span>
                          {layout.active && <span className="tag">активен</span>}
                        </button>
                        {purposeEdit === layout.name
                          ? (
                            <textarea
                              className="ont-purpose"
                              aria-label={`назначение раскладки ${layout.name}`}
                              rows={2}
                              autoFocus
                              defaultValue={layout.purpose ?? ''}
                              onBlur={(event) => {
                                setPurposeEdit(undefined)
                                savePurpose(layout.name, event.target.value)
                              }}
                              onKeyDown={(event) => {
                                if (event.key === 'Escape') {
                                  event.currentTarget.value = layout.purpose ?? ''
                                  event.currentTarget.blur()
                                } else if (event.key === 'Enter' && !event.shiftKey) {
                                  event.preventDefault()
                                  event.currentTarget.blur()
                                }
                              }}
                            />
                          )
                          : (
                            <button
                              type="button"
                              className={`ont-purpose${layout.purpose === undefined ? ' empty' : ''}`}
                              aria-label={`назначение раскладки ${layout.name}: изменить`}
                              disabled={!editable}
                              onClick={() => setPurposeEdit(layout.name)}
                            >
                              {layout.purpose ?? 'назначение: когда выбирать'}
                            </button>
                          )}
                      </div>
                    ))}
                  </div>
                </div>

                <div className="ont-right">
                  <div className="ont-card">
                    <h2>Роли раскладки «{active?.name ?? '—'}»</h2>
                    <table className="ont-table">
                      <thead>
                        <tr><th>Роль</th><th>Маршрут</th><th>Уровень</th><th>Сейчас</th></tr>
                      </thead>
                      <tbody>
                        {Object.keys(active?.roles ?? {}).sort().map(role => {
                          const routeName = active?.roles[role] ?? null
                          return (
                            <tr key={`${role}:${snapshot.hash}:${tick}`}>
                              <td className="ont-role">{role}</td>
                              <td>
                                <select
                                  className="ont-select"
                                  aria-label={`маршрут роли ${role}`}
                                  value={routeName ?? '__none__'}
                                  disabled={!editable}
                                  onChange={event => setRoleRoute(role, event.target.value)}
                                >
                                  <option value="__none__">(нет маршрута)</option>
                                  {routes.map(route => (
                                    <option key={route.name} value={route.name}>{route.name}</option>
                                  ))}
                                </select>
                              </td>
                              <td className="ont-lvl">{routeLevel(routeName, routes)}</td>
                              <td className="ont-now">{roleRoute(routeName, routes, snapshot.activePeak)}</td>
                            </tr>
                          )
                        })}
                      </tbody>
                    </table>
                    <div className="ont-pool">
                      <span className="lbl">Пул консилиума</span>
                      <Hint label="что такое пул консилиума">
                        Консилиум проверяет спеку с нескольких углов — по одному субагенту на угол;
                        маршруты берутся из пула по кругу. Нужно минимум два разных семейства
                        моделей, иначе все углы смотрит одна модель. Маршрут со значением «переждать»
                        в пул не годится: в окно пика роль на нём не стартовала бы.
                      </Hint>
                      {(active?.pool ?? []).map((name, index) => (
                        <span className="ont-chip" key={`${name}:${index}:${snapshot.hash}`}>
                          {name}
                          <button
                            type="button"
                            aria-label={`убрать ${name} из пула`}
                            disabled={!editable}
                            onClick={() => removePool(index)}
                          >
                            ×
                          </button>
                        </span>
                      ))}
                      <select
                        className="ont-add"
                        aria-label="добавить маршрут в пул"
                        value=""
                        disabled={!editable || poolCandidates.length === 0}
                        onChange={event => addPool(event.target.value)}
                      >
                        <option value="">+ маршрут</option>
                        {poolCandidates.map(name => <option key={name} value={name}>{name}</option>)}
                      </select>
                    </div>
                  </div>
                </div>
              </div>

              <div className="ont-card" style={{ marginTop: '14px' }}>
                <h2>
                  Маршруты · редактируются здесь и живут во всех раскладках
                  <span className="cnt">{routes.length}</span>
                </h2>
                <table className="ont-table">
                  <thead>
                    <tr>
                      <th>Имя</th><th>Провайдер</th><th>Модель</th><th>Семейство</th>
                      <th>Уровень</th><th /><th>В пик</th><th />
                    </tr>
                  </thead>
                  <tbody>
                    {routes.map(route => (
                      <tr key={`${route.name}:${snapshot.hash}:${tick}`}>
                        <td>
                          <span className="ont-mono ont-rname">{route.name}</span>
                          <span className="ont-rused">{usedBy(route.name, doc?.layouts ?? [])}</span>
                        </td>
                        <RouteIdentity route={route} editable={editable} onSave={saveRoute} />
                        <td>
                          <select
                            className="ont-select sm"
                            aria-label={`пик маршрута ${route.name}`}
                            value={route.peak}
                            disabled={!editable}
                            onChange={event => setPeak(route.name, event.target.value)}
                          >
                            <option value="normal">как обычно</option>
                            <option value="route">→ маршрут</option>
                            <option value="wait">переждать</option>
                          </select>
                        </td>
                        <td>
                          {route.peak === 'route' && (
                            <select
                              className="ont-select sm"
                              aria-label={`пиковый двойник ${route.name}`}
                              value={route.peak_target ?? ''}
                              disabled={!editable}
                              onChange={event => setPeakTarget(route.name, event.target.value)}
                            >
                              <option value="">— двойник —</option>
                              {routes
                                .filter(candidate => candidate.family === route.family && candidate.peak !== 'wait')
                                .map(candidate => (
                                  <option key={candidate.name} value={candidate.name}>{candidate.name}</option>
                                ))}
                            </select>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div className="ont-foot">
                <span>Пик:</span>
                <span className="w">{snapshot.peakText}</span>
                <span className="tail">Изменения применяются к следующему спавну · текущие прогоны не переключаются</span>
              </div>
            </>
          )}
      </div>
    </div>
  )
}