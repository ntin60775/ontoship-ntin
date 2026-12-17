/**
 * The layouts panel: one screen over the active document. The operator edits a
 * local draft and presses one Save button; only then does the Host validate the
 * whole document and write it. The panel never writes the file itself and
 * re-reads the Host's answer, so a refused or conflicting edit leaves the file
 * untouched. A draft that comes from a read failure is never shown as current:
 * the panel reports what the Host refused and waits for a readable document.
 */
import { useEffect, useRef, useState } from 'react'
import type { ReactElement, ReactNode } from 'react'
import type { PanelSnapshot } from '../src/panel.ts'
import { panelErrorTitle, panelProblems, type PanelAction } from '../src/panel-messages.ts'
import {
  addLayout as addLayoutToDocument,
  nextLayoutName,
  removeLayout as removeLayoutFromDocument,
  renameLayout as renameLayoutInDocument,
} from '../src/layout-edit.ts'
import { addRole as addRoleToDocument, removeRole as removeRoleFromDocument } from '../src/role-edit.ts'
import {
  addRoute as addRouteToDocument,
  nextRouteName,
  removeRoute as removeRouteFromDocument,
  renameRoute as renameRouteInDocument,
  routeEditsProblem,
  type RouteFields,
} from '../src/route-edit.ts'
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
  peak_windows?: string[]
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

/** The draft and the document it was started from, both immutable snapshots. */
interface Editor {
  readonly draft: Doc
  readonly base: Doc
  readonly hash: string
  /** False while the live file is absent; Save then creates it without a hash. */
  readonly configured: boolean
  /** Routes whose family field the operator edited, so Save can accept the same value back. */
  readonly familyTouched: ReadonlySet<string>
  /** Draft route name to the name the file has, so a rename keeps the route's own rule. */
  readonly origin: ReadonlyMap<string, string>
}

interface Notice {
  readonly title: string
  readonly problems: readonly string[]
  readonly detail?: string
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

/** One row of a {@link Dropdown}. */
interface Choice {
  readonly value: string
  readonly label: string
}

/**
 * A themed replacement for a native `select`: the browser paints the native
 * option popup itself and, on some platforms, ignores the page palette, which
 * leaves light text on a white menu. This control keeps both states in the
 * theme. It closes on Escape or a click elsewhere and returns focus to the
 * trigger; the open menu takes focus on its current row.
 */
function Dropdown({ label, value, choices, placeholder, disabled, title, className = '', onChange }: {
  readonly label: string
  readonly value: string | undefined
  readonly choices: readonly Choice[]
  readonly placeholder?: string
  readonly disabled?: boolean
  readonly title?: string
  readonly className?: string
  readonly onChange: (value: string) => void
}): ReactElement {
  const [open, setOpen] = useState(false)
  const root = useRef<HTMLSpanElement>(null)
  const trigger = useRef<HTMLButtonElement>(null)
  const menu = useRef<HTMLSpanElement>(null)
  const selected = choices.find(choice => choice.value === value)

  useEffect(() => {
    if (!open) return undefined
    const current = menu.current?.querySelector<HTMLButtonElement>('[aria-selected="true"]')
      ?? menu.current?.querySelector<HTMLButtonElement>('button')
    current?.focus({ preventScroll: true })
    // Two frames: the host may restyle the menu after mount (for example scale
    // its fonts), which changes row heights before the selected row is measured.
    let frame = requestAnimationFrame(() => {
      frame = requestAnimationFrame(() => {
        const list = menu.current
        if (list === null || current === null || current === undefined) return
        const option = current.getBoundingClientRect()
        const box = list.getBoundingClientRect()
        if (option.top < box.top) list.scrollTop -= box.top - option.top
        else if (option.bottom > box.bottom) list.scrollTop += option.bottom - box.bottom
      })
    })
    const outside = (event: MouseEvent): void => {
      if (event.target instanceof Node && root.current?.contains(event.target) === true) return
      setOpen(false)
    }
    const escape = (event: KeyboardEvent): void => {
      if (event.key !== 'Escape') return
      setOpen(false)
      trigger.current?.focus()
    }
    document.addEventListener('mousedown', outside)
    document.addEventListener('keydown', escape)
    return () => {
      cancelAnimationFrame(frame)
      document.removeEventListener('mousedown', outside)
      document.removeEventListener('keydown', escape)
    }
  }, [open])

  return (
    <span
      className={`ont-dd ${className}`.trim()}
      ref={root}
      onBlur={(event) => {
        if (event.relatedTarget instanceof Node && root.current?.contains(event.relatedTarget) === true) return
        setOpen(false)
      }}
    >
      <button
        ref={trigger}
        type="button"
        className="ont-dd-btn"
        disabled={disabled}
        title={title}
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-label={label}
        onClick={() => setOpen(value => !value)}
      >
        <span className="ont-dd-value">{selected?.label ?? placeholder ?? ''}</span>
        <span className="ont-dd-caret" aria-hidden="true">▾</span>
      </button>
      {open && (
        <span className="ont-dd-menu" role="listbox" aria-label={label} ref={menu}>
          {choices.map(choice => (
            <button
              key={choice.value}
              type="button"
              role="option"
              aria-selected={choice.value === value}
              className={`ont-dd-opt${choice.value === value ? ' on' : ''}`}
              onClick={() => {
                setOpen(false)
                onChange(choice.value)
                trigger.current?.focus()
              }}
            >
              {choice.label}
            </button>
          ))}
        </span>
      )}
    </span>
  )
}

/**
 * An editable name for a route or a layout. Enter or leaving the field commits,
 * Escape cancels; a taken name is refused here because two rows with one name
 * would make the next edit land in the wrong row. The route variant shows where
 * the route is used under the field. `focus` lets a caller put the caret into a
 * freshly added row (selecting the generated name) or into the row that took a
 * deleted one's place (keeping the text unselected).
 */
function NameField({ label, name, className, editable, focus, hint, title, duplicate, onRename }: {
  readonly label: string
  readonly name: string
  readonly className: string
  readonly editable: boolean
  readonly focus?: 'select' | 'caret'
  readonly hint?: string
  readonly title: string
  readonly duplicate: string
  readonly onRename: (from: string, to: string) => boolean
}): ReactElement {
  const [value, setValue] = useState(name)
  const [problem, setProblem] = useState<string | undefined>(undefined)
  /** Escape asks the commit that follows the blur to do nothing. */
  const cancelled = useRef(false)
  const input = useRef<HTMLInputElement>(null)
  useEffect(() => {
    setValue(name)
    setProblem(undefined)
    cancelled.current = false
  }, [name])
  useEffect(() => {
    const node = input.current
    if (focus === undefined || node === null) return
    node.focus()
    if (focus === 'select') node.select()
  }, [focus])

  function commit(): void {
    const next = value.trim()
    if (cancelled.current) {
      cancelled.current = false
      setValue(name)
      setProblem(undefined)
      return
    }
    if (next === '' || next === name) {
      setValue(name)
      setProblem(undefined)
      return
    }
    if (!onRename(name, next)) {
      setValue(name)
      setProblem(`имя уже занято ${duplicate}`)
      return
    }
    setValue(next)
    setProblem(undefined)
  }

  return (
    <span className={`ont-namebox ${className}`}>
      <input
        ref={input}
        className="ont-namefield"
        value={value}
        disabled={!editable}
        aria-label={`${label} ${name}`}
        aria-invalid={problem !== undefined}
        title={title}
        onChange={(event) => {
          setValue(event.target.value)
          setProblem(undefined)
        }}
        onBlur={commit}
        onKeyDown={(event) => {
          if (event.key === 'Enter') {
            commit()
          } else if (event.key === 'Escape') {
            cancelled.current = true
            setValue(name)
            event.currentTarget.blur()
          }
        }}
      />
      {problem !== undefined
        ? <span className="ont-name-error" role="alert">{problem}</span>
        : hint === undefined ? null : <span className="ont-rused">{hint}</span>}
    </span>
  )
}

function clone<T>(value: T): T {
  return JSON.parse(JSON.stringify(value)) as T
}

function editorOf(snapshot: PanelSnapshot): Editor {
  const document = clone(snapshot.document) as unknown as Doc
  return {
    draft: document,
    base: clone(document),
    hash: snapshot.hash,
    configured: snapshot.configured,
    familyTouched: new Set(),
    origin: new Map(document.routes.map(route => [route.name, route.name])),
  }
}

function sameDocument(left: Doc, right: Doc): boolean {
  return JSON.stringify(left) === JSON.stringify(right)
}

/** The draft as it is written: route fields lose surrounding spaces, an empty purpose is dropped. */
function writeable(draft: Doc): Doc {
  const next = clone(draft)
  for (const route of next.routes) {
    route.provider = route.provider.trim()
    route.model = route.model.trim()
    route.effort = route.effort.trim()
    route.family = route.family.trim()
  }
  for (const layout of next.layouts) {
    if (layout.purpose === undefined) continue
    const purpose = layout.purpose.trim()
    if (purpose === '') delete layout.purpose
    else layout.purpose = purpose
  }
  return next
}

function noticeOf(error: unknown, action: PanelAction): Notice {
  const code = error instanceof PanelError ? error.code : undefined
  const problems = error instanceof PanelError ? panelProblems(error.details) : []
  const detail = error instanceof Error ? error.message : String(error)
  return { title: panelErrorTitle(code, action), problems, detail }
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
  const inScope = peak !== null
    && (route.peak_windows === undefined || route.peak_windows.includes(peak.name))
  if (peak !== null && inScope && route.peak === 'route' && route.peak_target !== undefined) {
    return `${routeName} → в пик ${route.peak_target}`
  }
  return routeName
}

function routeLevel(routeName: string | null, routes: readonly DocRoute[]): string {
  if (routeName === null) return ''
  return routes.find(candidate => candidate.name === routeName)?.effort ?? ''
}

/** The role count in the operator's language: «1 роль», «2 роли», «9 ролей». */
function roleCountLabel(count: number): string {
  const lastTwo = count % 100
  if (lastTwo >= 11 && lastTwo <= 14) return `${count} ролей`
  const last = count % 10
  if (last === 1) return `${count} роль`
  if (last >= 2 && last <= 4) return `${count} роли`
  return `${count} ролей`
}

function usedBy(routeName: string, layouts: readonly DocLayout[], routes: readonly DocRoute[]): string {
  const places = layouts
    .filter(layout =>
      layout.pool.includes(routeName)
      || Object.values(layout.roles).some(route => route === routeName))
    .map(layout => layout.name)
  const twins = routes
    .filter(route => route.peak_target === routeName)
    .map(route => `пик → ${route.name}`)
  const all = [...places, ...twins]
  return all.length === 0 ? 'нигде не используется' : all.join(' · ')
}

/**
 * Routes that can stand in for the given one: the same family, not waiting out
 * peak, and never the route itself. A target the draft already holds stays
 * listed even after its family moved, so Save can point at what is really written.
 */
function twinNames(route: DocRoute, routes: readonly DocRoute[]): string[] {
  const names = routes
    .filter(candidate =>
      candidate.name !== route.name
      && candidate.family === route.family
      && candidate.peak !== 'wait')
    .map(candidate => candidate.name)
  const current = route.peak_target
  if (current !== undefined && current !== route.name && !names.includes(current)
    && routes.some(candidate => candidate.name === current)) {
    names.unshift(current)
  }
  return names
}

/** One refusal, in the operator's language: a headline, the named violations, and the raw detail. */
function NoticeView({ notice }: { notice: Notice }): ReactElement {
  return (
    <div className="ont-banner error" role="alert">
      <div className="ont-banner-title">{notice.title}</div>
      {notice.problems.length > 0 && (
        <ul className="ont-problems">
          {notice.problems.map((problem, index) => <li key={`${index}:${problem}`}>{problem}</li>)}
        </ul>
      )}
      {notice.detail !== undefined && (
        <details className="ont-detail">
          <summary>технические подробности</summary>
          <pre>{notice.detail}</pre>
        </details>
      )}
    </div>
  )
}

/**
 * Render the layouts panel.
 * @param props - injected Host API.
 */
export function LayoutsPage({ api }: LayoutsPageInjected) {
  const [snapshot, setSnapshot] = useState<PanelSnapshot | undefined>(undefined)
  const [editor, setEditor] = useState<Editor | undefined>(undefined)
  const [readError, setReadError] = useState<Notice | undefined>(undefined)
  const [saveError, setSaveError] = useState<Notice | undefined>(undefined)
  const [busy, setBusy] = useState(false)
  const [savedAt, setSavedAt] = useState<string | undefined>(undefined)
  /** The layout whose purpose line is open for editing. */
  const [purposeEdit, setPurposeEdit] = useState<string | undefined>(undefined)
  /** The just-added route whose name input takes focus, selecting the generated name. */
  const [focusRoute, setFocusRoute] = useState<string | undefined>(undefined)
  /** Where the caret goes after a layout is added (select the name) or removed (keep it). */
  const [focusLayout, setFocusLayout] = useState<{
    readonly name: string
    readonly mode: 'select' | 'caret'
  } | undefined>(undefined)
  /** What the last layout removal did, said inside the card. */
  const [layoutNote, setLayoutNote] = useState<string | undefined>(undefined)
  /** The add-role form: open or closed, the typed name and the chosen route. */
  const [roleForm, setRoleForm] = useState(false)
  const [roleDraftName, setRoleDraftName] = useState('')
  const [roleDraftRoute, setRoleDraftRoute] = useState<string | undefined>(undefined)
  /** What the last role edit did or refused, said inside the roles card. */
  const [roleError, setRoleError] = useState<Notice | undefined>(undefined)
  const [roleNote, setRoleNote] = useState<string | undefined>(undefined)
  const busyRef = useRef(false)
  const mounted = useRef(true)
  /** When the last accepted write landed; a read that began before it is stale. */
  const lastWrite = useRef(0)
  /** The add controls that take focus after a row is removed. */
  const addRouteButton = useRef<HTMLButtonElement>(null)
  const addRoleButton = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    mounted.current = true
    const controller = new AbortController()
    let timer: ReturnType<typeof setTimeout> | undefined
    const load = async (): Promise<void> => {
      if (busyRef.current) return
      const startedAt = Date.now()
      try {
        const next = await api.read(controller.signal)
        if (!mounted.current || startedAt < lastWrite.current) return
        setSnapshot(next)
        setReadError(undefined)
        setEditor((current) => {
          if (current === undefined) return editorOf(next)
          // The file is unchanged: the draft and the counter both stay.
          if (next.configured === current.configured && next.hash === current.hash) return current
          // An external edit follows only into a clean draft; a draft with
          // unsaved edits is never replaced under the operator's hands.
          if (!sameDocument(current.draft, current.base)) return current
          return editorOf(next)
        })
      } catch (cause) {
        if (!mounted.current || controller.signal.aborted) return
        setReadError(noticeOf(cause, 'read'))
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

  async function save(): Promise<void> {
    if (editor === undefined || busyRef.current) return
    const next = writeable(editor.draft)
    // The local rules stay client-side because only the panel knows what the
    // operator touched; the schema checks everything else on the Host.
    const problems = routeEditsProblem(editor.base.routes, next.routes, editor.familyTouched, editor.origin)
    if (problems.length > 0) {
      setSaveError({ title: 'Не сохранено: проверьте маршруты', problems })
      return
    }
    busyRef.current = true
    setBusy(true)
    setSaveError(undefined)
    setSavedAt(undefined)
    try {
      const written = await api.write(next, editor.configured ? editor.hash : undefined)
      if (!mounted.current) return
      lastWrite.current = Date.now()
      setSnapshot(written)
      setEditor(editorOf(written))
      setReadError(undefined)
      setSavedAt(currentClock(written.now, written.displayZone))
      setLayoutNote(undefined)
      setRoleForm(false)
      setRoleDraftName('')
      setRoleDraftRoute(undefined)
      setRoleError(undefined)
      setRoleNote(undefined)
    } catch (cause) {
      if (!mounted.current) return
      setSaveError(noticeOf(cause, 'save'))
    } finally {
      busyRef.current = false
      if (mounted.current) setBusy(false)
    }
  }

  /** Apply one edit to a copy of the draft and drop the stale success state. */
  function change(edit: (document: Doc) => void, familyOf?: string): void {
    setEditor((current) => {
      if (current === undefined) return current
      const draft = clone(current.draft)
      edit(draft)
      return {
        ...current,
        draft,
        familyTouched: familyOf === undefined
          ? current.familyTouched
          : new Set(current.familyTouched).add(familyOf),
      }
    })
    setSaveError(undefined)
    setSavedAt(undefined)
  }

  /** Drop the draft and take the freshly read file, the way out of a conflict. */
  function reloadFile(): void {
    if (snapshot === undefined) return
    setEditor(editorOf(snapshot))
    setReadError(undefined)
    setSaveError(undefined)
    setSavedAt(undefined)
    setPurposeEdit(undefined)
    setLayoutNote(undefined)
    setRoleForm(false)
    setRoleDraftName('')
    setRoleDraftRoute(undefined)
    setRoleError(undefined)
    setRoleNote(undefined)
  }

  const doc = editor?.draft
  const active = doc?.layouts.find(layout => layout.active)
  const routes = doc?.routes ?? []
  const notConfigured = snapshot !== undefined && !snapshot.configured
  // Without a file the panel starts from an empty draft: routes and the first
  // layout are edited without an active layout until the operator adds one.
  const editable = !busy && doc !== undefined && (active !== undefined || editor?.configured === false)
  const dirty = editor !== undefined && !sameDocument(editor.draft, editor.base)
  /** The file moved on while the draft holds unapplied edits. */
  const stale = editor !== undefined && snapshot !== undefined && (
    editor.configured !== snapshot.configured
    || (editor.configured && editor.hash !== snapshot.hash)
  )
  const baseActive = editor?.base.layouts.find(layout => layout.active)
  const baseRoutes = editor?.base.routes ?? []

  useEffect(() => {
    if (!dirty) return undefined
    const leaving = (event: BeforeUnloadEvent): void => {
      event.preventDefault()
      event.returnValue = ''
    }
    window.addEventListener('beforeunload', leaving)
    return () => window.removeEventListener('beforeunload', leaving)
  }, [dirty])

  // The added row mounted with autoFocus; the flag only serves that one mount.
  useEffect(() => {
    if (focusRoute === undefined) return
    setFocusRoute(undefined)
  }, [focusRoute])
  useEffect(() => {
    if (focusLayout === undefined) return
    setFocusLayout(undefined)
  }, [focusLayout])

  function activateLayout(name: string): void {
    if (active?.name === name) return
    change((document) => {
      for (const layout of document.layouts) layout.active = layout.name === name
    })
    setLayoutNote(undefined)
  }

  function addLayoutRow(): void {
    if (editor === undefined) return
    const name = nextLayoutName(editor.draft.layouts.map(layout => layout.name))
    change((document) => {
      addLayoutToDocument(document)
    })
    setFocusLayout({ name, mode: 'select' })
    setLayoutNote(undefined)
  }

  function renameLayoutName(from: string, to: string): boolean {
    if (editor === undefined || editor.draft.layouts.some(layout => layout.name === to)) return false
    setEditor((current) => {
      if (current === undefined) return current
      const draft = clone(current.draft)
      if (!renameLayoutInDocument(draft, from, to)) return current
      return { ...current, draft }
    })
    if (purposeEdit === from) setPurposeEdit(to)
    setSaveError(undefined)
    setSavedAt(undefined)
    setLayoutNote(undefined)
    return true
  }

  function removeLayoutRow(name: string): void {
    if (editor === undefined) return
    const layouts = editor.draft.layouts
    const index = layouts.findIndex(layout => layout.name === name)
    const removed = layouts[index]
    const remaining = layouts.filter(layout => layout.name !== name)
    // The last layout stays: the delete control is disabled and the pure edit refuses it.
    if (removed === undefined || remaining.length === 0) return
    setEditor((current) => {
      if (current === undefined) return current
      const draft = clone(current.draft)
      if (!removeLayoutFromDocument(draft, name)) return current
      return { ...current, draft }
    })
    if (purposeEdit === name) setPurposeEdit(undefined)
    setSaveError(undefined)
    setSavedAt(undefined)
    const nowActive = removed.active ? remaining[0] : undefined
    setLayoutNote(
      `Раскладка «${name}» удалена из черновика`
      + `${nowActive === undefined ? '' : ` · активной стала «${nowActive.name}»`}.`,
    )
    // The focused "×" is reused by the next row; the name field is a safe place
    // to land, and the row that took the removed one's place is the neighbour.
    const neighbour = remaining[Math.min(index, remaining.length - 1)]
    if (neighbour !== undefined) setFocusLayout({ name: neighbour.name, mode: 'caret' })
  }

  function setRoleRoute(role: string, value: string): void {
    change((document) => {
      const layout = document.layouts.find(candidate => candidate.active)
      if (layout !== undefined) layout.roles[role] = value === '__none__' ? null : value
    })
  }

  /** Close the add-role form and forget the name and route typed into it. */
  function resetRoleForm(): void {
    setRoleForm(false)
    setRoleDraftName('')
    setRoleDraftRoute(undefined)
    setRoleError(undefined)
  }

  /** Add the typed role through the pure rule; its refusal is shown in place. */
  function submitRole(): void {
    // A write in flight rebuilds the editor from the file when it lands, so a
    // role added into the draft meanwhile would vanish without a word.
    if (!editable || editor === undefined) return
    if (editor.draft.layouts.length === 0) {
      setRoleError({
        title: 'Роль не добавлена',
        problems: ['сначала добавьте раскладку кнопкой «+ раскладка»'],
      })
      return
    }
    const name = roleDraftName.trim()
    const draft = clone(editor.draft)
    try {
      addRoleToDocument(draft, name, roleDraftRoute ?? '')
    } catch (cause) {
      setRoleError({
        title: 'Роль не добавлена',
        problems: [cause instanceof Error ? cause.message : String(cause)],
      })
      return
    }
    setEditor((current) => current === undefined ? current : { ...current, draft })
    setRoleError(undefined)
    setRoleNote(`Роль «${name}» добавлена во все раскладки черновика: в файл уйдёт по «Сохранить».`)
    setRoleForm(false)
    setRoleDraftName('')
    setRoleDraftRoute(undefined)
    setSaveError(undefined)
    setSavedAt(undefined)
    addRoleButton.current?.focus({ preventScroll: true })
  }

  /** Remove one role from every layout of the draft. */
  function removeRoleRow(role: string): void {
    if (editor === undefined) return
    const draft = clone(editor.draft)
    if (!removeRoleFromDocument(draft, role)) return
    setEditor((current) => current === undefined ? current : { ...current, draft })
    setRoleError(undefined)
    setRoleNote(`Роль «${role}» убрана из всех раскладок черновика: в файл уйдёт по «Сохранить».`)
    setSaveError(undefined)
    setSavedAt(undefined)
    // The focused "×" would be reused by the next row; keep focus on the add control.
    addRoleButton.current?.focus({ preventScroll: true })
  }

  function setPurpose(layoutName: string, value: string): void {
    change((document) => {
      const layout = document.layouts.find(candidate => candidate.name === layoutName)
      if (layout !== undefined) layout.purpose = value
    })
  }

  /** Escape while editing a purpose: put back the value the file has. */
  function revertPurpose(layoutName: string): void {
    if (editor === undefined) return
    const saved = editor.base.layouts.find(layout => layout.name === layoutName)
    change((document) => {
      const layout = document.layouts.find(candidate => candidate.name === layoutName)
      if (layout === undefined) return
      if (saved?.purpose === undefined) delete layout.purpose
      else layout.purpose = saved.purpose
    })
  }

  function setRouteField(routeName: string, field: keyof RouteFields, value: string): void {
    change((document) => {
      const route = document.routes.find(candidate => candidate.name === routeName)
      if (route !== undefined) route[field] = value
    }, field === 'family' ? routeName : undefined)
  }

  function setPeak(routeName: string, value: string): void {
    change((document) => {
      const route = document.routes.find(candidate => candidate.name === routeName)
      if (route === undefined) return
      route.peak = value
      if (value === 'normal') delete route.peak_windows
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
    })
  }

  function setPeakTarget(routeName: string, target: string): void {
    change((document) => {
      const route = document.routes.find(candidate => candidate.name === routeName)
      if (route === undefined) return
      if (target === '') delete route.peak_target
      else route.peak_target = target
    })
  }

  function addPool(routeName: string): void {
    if (routeName === '') return
    change((document) => {
      const layout = document.layouts.find(candidate => candidate.active)
      if (layout !== undefined && !layout.pool.includes(routeName)) layout.pool.push(routeName)
    })
  }

  function removePool(index: number): void {
    change((document) => {
      const layout = document.layouts.find(candidate => candidate.active)
      if (layout !== undefined) layout.pool.splice(index, 1)
    })
  }

  function addRouteRow(): void {
    if (editor === undefined) return
    const name = nextRouteName(editor.draft.routes.map(route => route.name))
    change((document) => {
      addRouteToDocument(document)
    })
    setFocusRoute(name)
  }

  function removeRouteRow(name: string): void {
    setEditor((current) => {
      if (current === undefined) return current
      const draft = clone(current.draft)
      if (!removeRouteFromDocument(draft, name)) return current
      const origin = new Map(current.origin)
      origin.delete(name)
      const familyTouched = new Set(current.familyTouched)
      familyTouched.delete(name)
      return { ...current, draft, origin, familyTouched }
    })
    setSaveError(undefined)
    setSavedAt(undefined)
    // The focused "×" would be reused by the next row and a second Enter
    // would delete it; keep focus on the add control instead.
    addRouteButton.current?.focus({ preventScroll: true })
  }

  function renameRouteName(from: string, to: string): boolean {
    if (editor === undefined || editor.draft.routes.some(route => route.name === to)) return false
    setEditor((current) => {
      if (current === undefined) return current
      if (current.draft.routes.some(route => route.name === to)) return current
      const draft = clone(current.draft)
      if (!renameRouteInDocument(draft, from, to)) return current
      const origin = new Map(current.origin)
      const source = origin.get(from) ?? from
      origin.delete(from)
      origin.set(to, source)
      const familyTouched = new Set(current.familyTouched)
      if (familyTouched.delete(from)) familyTouched.add(to)
      return { ...current, draft, origin, familyTouched }
    })
    setSaveError(undefined)
    setSavedAt(undefined)
    return true
  }

  const roleNames = Object.keys(active?.roles ?? {}).sort()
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
            {snapshot === undefined || readError !== undefined
              ? 'нет свежих данных'
              : (
                <>
                  <span className={`ont-dot${snapshot.activePeak === null ? '' : ' peak'}`} />
                  {currentClock(snapshot.now, snapshot.displayZone)} · {statusText(snapshot)}
                </>
              )}
          </span>
        </div>

        {readError !== undefined && <NoticeView notice={readError} />}
        {notConfigured && (
          <div className="ont-banner info" role="status">
            <div className="ont-banner-title">Раскладка не настроена</div>
            Файла раскладок ещё нет. Заведите маршруты, раскладку, пул и роли и нажмите
            «Сохранить» — первое сохранение создаст файл.
          </div>
        )}

        {doc === undefined
          ? <div className="ont-empty">{readError === undefined ? 'загрузка раскладок…' : 'раскладки не открыты — см. ошибку выше'}</div>
          : (
            <>
              <div className="ont-grid">
                <div className="ont-card">
                  <h2>
                    Раскладки Онтошип
                    <Hint label="что делает «+ раскладка» и как переключить активную">
                      {active === undefined
                        ? 'Файла раскладок ещё нет: первая раскладка создаётся пустой, не копией активной; маршруты, пул и роли заводит оператор. '
                        : 'Новая раскладка — копия активной: пул и таблица ролей наследуются. '}
                      Имя по умолчанию layout-1, layout-2, …, новая раскладка сразу активна в черновике.
                      Сделать активной — кружок слева от имени; после «Сохранить» следующая
                      сборка берёт пул и роли активной раскладки. Дальше правьте имя, пул, роли
                      и назначение; файл меняется только по «Сохранить». Единственную раскладку
                      удалить нельзя, у удалённой активной активность переходит первой оставшейся.
                    </Hint>
                    <span className="cnt">{doc.layouts.length}</span>
                    <button
                      type="button"
                      className="ont-addroute"
                      disabled={!editable}
                      aria-label={active === undefined ? 'добавить первую раскладку' : 'добавить раскладку — копию активной'}
                      title={active === undefined
                        ? 'первая раскладка создаётся пустой: маршруты, пул и роли заводит оператор'
                        : 'копия активной раскладки: пул и роли наследуются, копия сразу становится активной'}
                      onClick={addLayoutRow}
                    >
                      + раскладка
                    </button>
                  </h2>
                  <div className="ont-presets">
                    {doc.layouts.map((layout, index) => (
                      <div
                        key={index}
                        className={`ont-preset${layout.active ? ' active' : ''}`}
                      >
                        <div className="ont-preset-row">
                          <button
                            type="button"
                            className="ont-preset-mark"
                            aria-pressed={layout.active}
                            aria-label={layout.active
                              ? `раскладка ${layout.name} уже активна`
                              : `сделать активной раскладку ${layout.name}`}
                            title={layout.active
                              ? 'раскладка уже активна'
                              : 'сделать активной: следующая сборка возьмёт пул и роли этой раскладки'}
                            disabled={!editable || layout.active}
                            onClick={() => activateLayout(layout.name)}
                          >
                            <span className="mark" />
                          </button>
                          <NameField
                            label="имя раскладки"
                            name={layout.name}
                            className="ont-lrename"
                            editable={editable}
                            focus={focusLayout?.name === layout.name ? focusLayout.mode : undefined}
                            duplicate="другой раскладкой"
                            title="имя раскладки правится здесь: Enter или уход из поля сохраняют его в черновике, Escape отменяет"
                            onRename={renameLayoutName}
                          />
                          {layout.active && <span className="tag">активен</span>}
                          <span className="ont-rolecount" title="сколько ролей объявлено в раскладке">
                            {roleCountLabel(Object.keys(layout.roles).length)}
                          </span>
                          <button
                            type="button"
                            className="ont-del"
                            disabled={!editable || doc.layouts.length === 1}
                            aria-label={`удалить раскладку ${layout.name}`}
                            title={doc.layouts.length === 1
                              ? 'единственную раскладку удалить нельзя'
                              : 'удалить раскладку из черновика; файл меняется только по «Сохранить»'}
                            onClick={() => removeLayoutRow(layout.name)}
                          >
                            ×
                          </button>
                        </div>
                        {purposeEdit === layout.name
                          ? (
                            <textarea
                              className="ont-purpose"
                              aria-label={`назначение раскладки ${layout.name}`}
                              rows={2}
                              autoFocus
                              value={layout.purpose ?? ''}
                              onChange={event => setPurpose(layout.name, event.target.value)}
                              onBlur={() => setPurposeEdit(undefined)}
                              onKeyDown={(event) => {
                                if (event.key === 'Escape') {
                                  revertPurpose(layout.name)
                                  setPurposeEdit(undefined)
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
                              className={`ont-purpose${(layout.purpose ?? '') === '' ? ' empty' : ''}`}
                              aria-label={`назначение раскладки ${layout.name}: изменить`}
                              disabled={!editable}
                              onClick={() => setPurposeEdit(layout.name)}
                            >
                              {(layout.purpose ?? '') === '' ? 'назначение: когда выбирать' : layout.purpose}
                            </button>
                          )}
                      </div>
                    ))}
                  </div>
                  {layoutNote !== undefined && (
                    <div className="ont-layout-note" role="status">{layoutNote}</div>
                  )}
                </div>

                <div className="ont-right">
                  <div className="ont-card">
                    <h2>
                      Роли раскладки «{active?.name ?? '—'}»
                      <Hint label="почему роль меняется во всех раскладках файла">
                        Роль — строка каждой раскладки файла: набор ролей обязан совпадать,
                        иначе схема не пропустит файл. «+ роль» пишет имя и выбранный маршрут
                        во все раскладки, «×» убирает имя отовсюду. Правки копятся в черновике
                        и уходят в файл по «Сохранить»; удалить роль ядра панель не запрещает,
                        отказ придёт позже и громко.
                      </Hint>
                      <span className="cnt">{roleCountLabel(roleNames.length)}</span>
                      <button
                        ref={addRoleButton}
                        type="button"
                        className="ont-addroute"
                        disabled={!editable || active === undefined}
                        aria-label="добавить роль во все раскладки файла"
                        title={active === undefined
                          ? 'сначала добавьте раскладку'
                          : 'добавить роль: имя и маршрут, строка появится во всех раскладках файла; в файл уйдёт по «Сохранить»'}
                        onClick={() => {
                          setRoleForm(true)
                          setRoleError(undefined)
                          setRoleNote(undefined)
                        }}
                      >
                        + роль
                      </button>
                    </h2>
                    <table className="ont-table">
                      <thead>
                        <tr><th>Роль</th><th>Маршрут</th><th>Уровень</th><th>Сейчас</th><th /></tr>
                      </thead>
                      <tbody>
                        {roleNames.map(role => {
                          const routeName = active?.roles[role] ?? null
                          return (
                            <tr key={role}>
                              <td className="ont-role">{role}</td>
                              <td>
                                <Dropdown
                                  label={`маршрут роли ${role}`}
                                  value={routeName ?? '__none__'}
                                  choices={[
                                    { value: '__none__', label: '(нет маршрута)' },
                                    ...routes.map(route => ({ value: route.name, label: route.name })),
                                  ]}
                                  disabled={!editable}
                                  onChange={value => setRoleRoute(role, value)}
                                />
                              </td>
                              <td className="ont-lvl">{routeLevel(routeName, routes)}</td>
                              <td className="ont-now" title="как записано в файле сейчас">
                                {snapshot === undefined
                                  ? ''
                                  : roleRoute(baseActive?.roles[role] ?? null, baseRoutes, snapshot.activePeak)}
                              </td>
                              <td className="ont-delcell">
                                <button
                                  type="button"
                                  className="ont-del"
                                  disabled={!editable}
                                  aria-label={`удалить роль ${role}`}
                                  title="удалить роль во всех раскладках файла: в файл уйдёт по «Сохранить»"
                                  onClick={() => removeRoleRow(role)}
                                >
                                  ×
                                </button>
                              </td>
                            </tr>
                          )
                        })}
                      </tbody>
                    </table>
                    {roleForm && (
                      <div className="ont-roleform">
                        <input
                          className="ont-input"
                          autoFocus
                          value={roleDraftName}
                          placeholder="имя роли"
                          disabled={!editable}
                          aria-label="имя новой роли"
                          onChange={(event) => {
                            setRoleDraftName(event.target.value)
                            setRoleError(undefined)
                          }}
                          onKeyDown={(event) => {
                            if (event.key === 'Enter') submitRole()
                            else if (event.key === 'Escape') resetRoleForm()
                          }}
                        />
                        <Dropdown
                          label="маршрут новой роли"
                          value={roleDraftRoute}
                          placeholder="— маршрут —"
                          choices={routes.map(route => ({ value: route.name, label: route.name }))}
                          disabled={!editable}
                          onChange={(value) => {
                            setRoleDraftRoute(value)
                            setRoleError(undefined)
                          }}
                        />
                        <button type="button" className="ont-cta" disabled={!editable} onClick={submitRole}>
                          Добавить
                        </button>
                        <button type="button" className="ont-second" onClick={resetRoleForm}>
                          Отмена
                        </button>
                      </div>
                    )}
                    {roleError !== undefined && (
                      <div className="ont-roleform-error"><NoticeView notice={roleError} /></div>
                    )}
                    {roleNote !== undefined && (
                      <div className="ont-layout-note" role="status">{roleNote}</div>
                    )}
                    <div className="ont-pool">
                      <span className="lbl">Пул консилиума</span>
                      <Hint label="что такое пул консилиума">
                        Консилиум проверяет спеку с нескольких углов — по одному субагенту на угол;
                        маршруты берутся из пула по кругу. Нужно минимум два разных семейства
                        моделей, иначе все углы смотрит одна модель. Маршрут со значением «переждать»
                        в пул не годится: в окно пика роль на нём не стартовала бы.
                      </Hint>
                      {(active?.pool ?? []).map((name, index) => (
                        <span className="ont-chip" key={`${name}:${index}`}>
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
                      <Dropdown
                        className="add"
                        label="добавить маршрут в пул"
                        value={undefined}
                        placeholder="+ в пул"
                        choices={poolCandidates.map(name => ({ value: name, label: name }))}
                        disabled={!editable || poolCandidates.length === 0}
                        onChange={addPool}
                      />
                    </div>
                  </div>
                </div>
              </div>

              <div className="ont-card" style={{ marginTop: '14px' }}>
                <h2>
                  Маршруты · редактируются здесь и живут во всех раскладках
                  <Hint label="как работает имя и удаление маршрута">
                    Имя маршрута — идентификатор: на него ссылаются пул, роли и пиковый
                    двойник. Enter или уход из поля переименовывают маршрут и переносят эти
                    ссылки, Escape отменяет правку. «×» удаляет маршрут из черновика: он уходит
                    из пулов, роли остаются без маршрута, а пиковые двойники возвращаются к
                    «как обычно». Файл меняется только по «Сохранить».
                  </Hint>
                  <span className="cnt">{routes.length}</span>
                  <button
                    type="button"
                    ref={addRouteButton}
                    className="ont-addroute"
                    disabled={!editable}
                    aria-label="добавить маршрут"
                    onClick={addRouteRow}
                  >
                    + маршрут
                  </button>
                </h2>
                <table className="ont-table">
                  <thead>
                    <tr>
                      <th>Имя</th><th>Провайдер</th><th>Модель</th><th>Семейство</th>
                      <th>Уровень</th><th>В пик</th><th /><th />
                    </tr>
                  </thead>
                  <tbody>
                    {routes.map((route, index) => {
                      const twins = twinNames(route, routes)
                      return (
                        <tr key={index}>
                          <td>
                            <NameField
                              label="имя маршрута"
                              name={route.name}
                              className="ont-rename"
                              editable={editable}
                              focus={route.name === focusRoute ? 'select' : undefined}
                              hint={usedBy(route.name, doc.layouts, routes)}
                              duplicate="другим маршрутом"
                              title="имя маршрута — идентификатор: пул, роли и пиковый двойник ссылаются на него; переименование переносит ссылки"
                              onRename={renameRouteName}
                            />
                          </td>
                          <td>
                            <input
                              className="ont-input wide"
                              size={Math.max(18, route.provider.length + 2)}
                              value={route.provider}
                              disabled={!editable}
                              aria-label={`провайдер маршрута ${route.name}`}
                              onChange={event => setRouteField(route.name, 'provider', event.target.value)}
                            />
                          </td>
                          <td>
                            <input
                              className="ont-input wide"
                              size={Math.max(18, route.model.length + 2)}
                              value={route.model}
                              disabled={!editable}
                              aria-label={`модель маршрута ${route.name}`}
                              onChange={event => setRouteField(route.name, 'model', event.target.value)}
                            />
                          </td>
                          <td>
                            <input
                              className="ont-input wide"
                              size={Math.max(14, route.family.length + 2)}
                              value={route.family}
                              disabled={!editable}
                              aria-label={`семейство маршрута ${route.name}`}
                              title="семейство не выводится из идентификатора модели: меняйте его вместе с провайдером и моделью"
                              onChange={event => setRouteField(route.name, 'family', event.target.value)}
                            />
                          </td>
                          <td>
                            <input
                              className="ont-input sm"
                              size={Math.max(8, route.effort.length + 2)}
                              value={route.effort}
                              disabled={!editable}
                              aria-label={`уровень маршрута ${route.name}`}
                              onChange={event => setRouteField(route.name, 'effort', event.target.value)}
                            />
                          </td>
                          <td>
                            <Dropdown
                              className="sm"
                              label={`пик маршрута ${route.name}`}
                              value={route.peak}
                              choices={[
                                { value: 'normal', label: 'как обычно' },
                                { value: 'route', label: '→ маршрут' },
                                { value: 'wait', label: 'переждать' },
                              ]}
                              disabled={!editable}
                              onChange={value => setPeak(route.name, value)}
                            />
                          </td>
                          <td>
                            {route.peak === 'route' && (
                              <Dropdown
                                className="sm"
                                label={`пиковый двойник ${route.name}`}
                                value={route.peak_target ?? ''}
                                placeholder="— двойник —"
                                choices={[
                                  { value: '', label: '— двойник —' },
                                  ...twins.map(name => ({ value: name, label: name })),
                                ]}
                                disabled={!editable || twins.length === 0}
                                title={twins.length === 0
                                  ? 'нет другого маршрута того же семейства — верните «как обычно»'
                                  : undefined}
                                onChange={value => setPeakTarget(route.name, value)}
                              />
                            )}
                          </td>
                          <td className="ont-delcell">
                            <button
                              type="button"
                              className="ont-del"
                              disabled={!editable}
                              aria-label={`удалить маршрут ${route.name}`}
                              title="удалить маршрут из черновика: уйдёт из пулов, роли останутся без маршрута, пиковые двойники вернутся к «как обычно»"
                              onClick={() => removeRouteRow(route.name)}
                            >
                              ×
                            </button>
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>

              <div className="ont-foot">
                <span>Пик:</span>
                <span className="w">{snapshot?.peakText ?? '—'}</span>
                <span className="tail">Изменения применяются к следующему спавну · текущие прогоны не переключаются</span>
              </div>

              <div className="ont-actions">
                <div className="ont-savebox">
                  {saveError !== undefined && <NoticeView notice={saveError} />}
                  <div className="ont-savebar">
                    <span className={`ont-dirty${dirty || readError !== undefined || stale ? ' on' : ''}`} aria-live="polite">
                      {busy
                        ? 'сохраняю…'
                        : readError !== undefined
                          ? 'файл не прочитан — сохранение недоступно'
                          : stale
                            ? 'файл изменился снаружи — черновик не обновлён'
                            : dirty
                              ? 'есть несохранённые правки'
                              : notConfigured
                                ? 'раскладка не настроена — первое сохранение создаст файл'
                                : savedAt === undefined ? 'изменений нет' : `сохранено в ${savedAt}`}
                    </span>
                    {(stale || dirty) && (
                      <button
                        type="button"
                        className="ont-second"
                        aria-label={stale ? 'перечитать файл и отбросить черновик' : 'отменить правки и вернуть файл'}
                        title="черновик будет отброшен"
                        onClick={reloadFile}
                      >
                        {stale ? 'Перечитать файл' : 'Отменить правки'}
                      </button>
                    )}
                    <button
                      type="button"
                      className="ont-cta"
                      disabled={!editable || !dirty || busy || readError !== undefined}
                      aria-label="сохранить раскладки"
                      onClick={() => void save()}
                    >
                      Сохранить
                    </button>
                  </div>
                </div>
              </div>
            </>
          )}
      </div>
    </div>
  )
}
