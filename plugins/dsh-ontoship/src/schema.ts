/**
 * Layout schema: reads the untrusted YAML document and returns the normalized
 * model, or throws one loud refusal listing every violation. The schema is the
 * invariant carrier of the unit plan (decision 6 and 10, Г3): the pool is at
 * least two routes with distinct `family` values, a pool route never waits out
 * peak, the chairman is the `chairman` role, and a peak twin keeps its family.
 * It also carries the role-set invariant (Г2): every role declared in at least
 * one layout of the file is declared in every layout, so switching layouts
 * never drops coverage. The comparison runs on the normalized layouts and is
 * by keys: a role declared with `null` counts as declared.
 *
 * Every violation carries two texts: the machine one, `path: message`, for logs
 * and tools, and one sentence in the operator's language for the panel. The
 * panel shows the second and never parses the first.
 */
import { OntoshipError } from './errors.ts'
import type { Layout, LayoutsFile, PeakMode, PeakWindow, Route } from './types.ts'

/** One name rule for windows, routes, layouts and roles, shared with the panel's role edit. */
export const NAME = /^[a-z0-9][a-z0-9-]*$/
const CLOCK = /^([01][0-9]|2[0-3]):[0-5][0-9]$/
const WEEKDAYS = new Set(['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'])
const PEAK_MODES = new Set<PeakMode>(['normal', 'route', 'wait'])

/** The operator's wording of {@link NAME}, shown by the schema and the panel alike. */
export const NAME_RULE = 'допустимы строчные латинские буквы, цифры и дефис, первый символ — буква или цифра'
const CLOCK_RULE = 'время записывается как ЧЧ:ММ'

class Violations {
  readonly items: string[] = []
  readonly problems: string[] = []

  add(path: string, message: string, problem: string): void {
    this.items.push(`${path}: ${message}`)
    this.problems.push(problem)
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function checkKeys(
  value: Record<string, unknown>,
  allowed: readonly string[],
  path: string,
  v: Violations,
  subject: string,
): void {
  for (const key of Object.keys(value)) {
    if (!allowed.includes(key)) {
      v.add(
        path,
        `unknown key "${key}"`,
        `${subject}: неизвестное поле «${key}»; допустимы ${allowed.join(', ')}.`,
      )
    }
  }
}

function requiredString(
  value: unknown,
  path: string,
  v: Violations,
  subject: string,
  pattern?: RegExp,
  patternRule?: string,
): string {
  if (typeof value !== 'string' || value.length === 0) {
    v.add(path, 'must be a non-empty string', `${subject}: поле обязательное, пустое значение не подходит.`)
    return ''
  }
  if (pattern !== undefined && !pattern.test(value)) {
    v.add(path, `must match ${pattern}`, `${subject}: ${patternRule ?? 'значение не подходит по формату'}.`)
  }
  return value
}

function optionalString(value: unknown, path: string, v: Violations, subject: string): string | undefined {
  if (value === undefined) return undefined
  if (typeof value !== 'string' || value.length === 0) {
    v.add(path, 'must be a non-empty string', `${subject}: пустая строка не допускается — уберите поле, чтобы очистить.`)
    return undefined
  }
  return value
}

function checkTimeZone(value: string, path: string, v: Violations, subject: string): void {
  try {
    new Intl.DateTimeFormat('en-US', { timeZone: value }).format(new Date(0))
  } catch {
    v.add(
      path,
      `unknown IANA time zone "${value}"`,
      `${subject}: часовой пояс «${value}» неизвестен; нужен пояс из базы IANA, например Europe/Kaliningrad.`,
    )
  }
}

function normalizeWindows(raw: unknown, v: Violations): PeakWindow[] {
  if (!Array.isArray(raw)) {
    v.add('peak_windows', 'must be a list', 'Окна пика: нужен список окон, сейчас записано не то.')
    return []
  }
  const seen = new Set<string>()
  const windows: PeakWindow[] = []
  raw.forEach((entry, index) => {
    const path = `peak_windows[${index}]`
    const where = `Окно пика №${index + 1}`
    if (!isRecord(entry)) {
      v.add(
        path,
        'must be an object',
        `${where}: запись должна состоять из полей name, timezone, weekdays, start, end.`,
      )
      return
    }
    checkKeys(entry, ['name', 'timezone', 'weekdays', 'start', 'end'], path, v, where)
    const name = requiredString(entry.name, `${path}.name`, v, `${where}, имя`, NAME, NAME_RULE)
    if (name !== '') {
      if (seen.has(name)) {
        v.add(`${path}.name`, `duplicate window name "${name}"`, `${where}: имя «${name}» уже занято другим окном.`)
      }
      seen.add(name)
    }
    const timezone = requiredString(entry.timezone, `${path}.timezone`, v, `${where}, часовой пояс`)
    if (timezone !== '') checkTimeZone(timezone, `${path}.timezone`, v, `${where}, часовой пояс`)
    const start = requiredString(entry.start, `${path}.start`, v, `${where}, начало`, CLOCK, CLOCK_RULE)
    const end = requiredString(entry.end, `${path}.end`, v, `${where}, конец`, CLOCK, CLOCK_RULE)
    if (start !== '' && end !== '' && start >= end) {
      v.add(
        path,
        'start must be earlier than end (a window does not cross local midnight)',
        `${where}: начало должно быть раньше конца — окно не переходит через полночь.`,
      )
    }
    const weekdaysRaw = entry.weekdays
    const weekdays: string[] = []
    if (!Array.isArray(weekdaysRaw) || weekdaysRaw.length === 0) {
      v.add(`${path}.weekdays`, 'must be a non-empty list', `${where}: перечислите хотя бы один день недели.`)
    } else {
      weekdaysRaw.forEach((day, dayIndex) => {
        if (typeof day !== 'string' || !WEEKDAYS.has(day)) {
          v.add(
            `${path}.weekdays[${dayIndex}]`,
            `must be one of ${[...WEEKDAYS].join('/')}`,
            `${where}: день «${String(day)}» не из списка mon, tue, wed, thu, fri, sat, sun.`,
          )
          return
        }
        if (weekdays.includes(day)) {
          v.add(`${path}.weekdays[${dayIndex}]`, `duplicate weekday "${day}"`, `${where}: день «${day}» повторяется.`)
        }
        weekdays.push(day)
      })
    }
    windows.push({ name, timezone, weekdays, start, end })
  })
  return windows
}

function normalizeRoutes(raw: unknown, v: Violations): Route[] {
  if (!Array.isArray(raw) || raw.length === 0) {
    v.add('routes', 'must be a non-empty list', 'Маршруты: нужен хотя бы один маршрут.')
    return []
  }
  const seen = new Set<string>()
  const routes: Route[] = []
  raw.forEach((entry, index) => {
    const path = `routes[${index}]`
    const at = `Маршрут №${index + 1}`
    if (!isRecord(entry)) {
      v.add(
        path,
        'must be an object',
        `${at}: запись должна состоять из полей name, provider, model, effort, family, peak.`,
      )
      return
    }
    checkKeys(entry, ['name', 'provider', 'model', 'effort', 'family', 'peak', 'peak_target', 'peak_windows'], path, v, at)
    const entered = typeof entry.name === 'string' && entry.name !== '' ? ` («${entry.name}»)` : ''
    const name = requiredString(entry.name, `${path}.name`, v, `${at}${entered}, имя`, NAME, NAME_RULE)
    const where = name === '' ? at : `Маршрут «${name}»`
    if (name !== '') {
      if (seen.has(name)) {
        v.add(`${path}.name`, `duplicate route name "${name}"`, `${at}: имя «${name}» уже занято другим маршрутом.`)
      }
      seen.add(name)
    }
    const provider = requiredString(entry.provider, `${path}.provider`, v, `${where}, провайдер`)
    const model = requiredString(entry.model, `${path}.model`, v, `${where}, модель`)
    const effort = requiredString(entry.effort, `${path}.effort`, v, `${where}, уровень`)
    const family = requiredString(entry.family, `${path}.family`, v, `${where}, семейство`)
    const peakRaw = entry.peak ?? 'normal'
    if (typeof peakRaw !== 'string' || !PEAK_MODES.has(peakRaw as PeakMode)) {
      v.add(`${path}.peak`, 'must be one of normal/route/wait', `${where}, пик: допустимы normal, route или wait.`)
    }
    const peak = PEAK_MODES.has(peakRaw as PeakMode) ? peakRaw as PeakMode : 'normal'
    const peakTarget = optionalString(entry.peak_target, `${path}.peak_target`, v, `${where}, пиковый двойник`)
    if (peak === 'route' && peakTarget === undefined) {
      v.add(
        `${path}.peak_target`,
        'is required when peak is "route"',
        `${where}: выбран пик «маршрут», укажите пикового двойника того же семейства.`,
      )
    }
    if (peak !== 'route' && peakTarget !== undefined) {
      v.add(
        `${path}.peak_target`,
        'is only allowed when peak is "route"',
        `${where}: пиковый двойник допустим только при пике «маршрут»; сейчас пик «${peak}».`,
      )
    }
    let peakWindows: string[] | undefined
    if (entry.peak_windows !== undefined) {
      const raw = entry.peak_windows
      if (!Array.isArray(raw) || raw.length === 0 || raw.some(item => typeof item !== 'string' || item === '')) {
        v.add(
          `${path}.peak_windows`,
          'must be a non-empty list of window names',
          `${where}, окна пика: нужен непустой список имён окон.`,
        )
      } else {
        const names = raw as string[]
        if (new Set(names).size !== names.length) {
          v.add(`${path}.peak_windows`, 'duplicate window name', `${where}, окна пика: имя окна повторяется.`)
        }
        peakWindows = [...names]
      }
      if (peak === 'normal') {
        v.add(
          `${path}.peak_windows`,
          'is only allowed when peak is "route" or "wait"',
          `${where}: окна пика указывают только при пике «маршрут» или «переждать».`,
        )
      }
    }
    routes.push({
      name,
      provider,
      model,
      effort,
      family,
      peak,
      ...peakTarget === undefined ? {} : { peakTarget },
      ...peakWindows === undefined ? {} : { peakWindows },
    })
  })
  return routes
}

function normalizeLayouts(raw: unknown, v: Violations): Layout[] {
  if (!Array.isArray(raw) || raw.length === 0) {
    v.add('layouts', 'must be a non-empty list', 'Раскладки: нужна хотя бы одна раскладка.')
    return []
  }
  const seen = new Set<string>()
  const layouts: Layout[] = []
  raw.forEach((entry, index) => {
    const path = `layouts[${index}]`
    const at = `Раскладка №${index + 1}`
    if (!isRecord(entry)) {
      v.add(
        path,
        'must be an object',
        `${at}: запись должна состоять из полей name, active, pool, roles.`,
      )
      return
    }
    const entered = typeof entry.name === 'string' && entry.name !== '' ? ` («${entry.name}»)` : ''
    const name = requiredString(entry.name, `${path}.name`, v, `${at}${entered}, имя`, NAME, NAME_RULE)
    const where = name === '' ? at : `Раскладка «${name}»`
    if (name !== '') {
      if (seen.has(name)) {
        v.add(`${path}.name`, `duplicate layout name "${name}"`, `${at}: имя «${name}» уже занято другой раскладкой.`)
      }
      seen.add(name)
    }
    if (typeof entry.active !== 'boolean') {
      v.add(`${path}.active`, 'must be a boolean', `${where}: активность записывается как true или false.`)
    }
    const pool: string[] = []
    if (!Array.isArray(entry.pool)) {
      v.add(`${path}.pool`, 'must be a list of route names', `${where}, пул консилиума: нужен список имён маршрутов, например [q38, qmax].`)
    } else {
      entry.pool.forEach((routeName, routeIndex) => {
        if (typeof routeName !== 'string' || routeName.length === 0) {
          v.add(
            `${path}.pool[${routeIndex}]`,
            'must be a route name',
            `${where}, пул консилиума, элемент №${routeIndex + 1}: имя маршрута — непустая строка.`,
          )
          return
        }
        if (pool.includes(routeName)) {
          v.add(
            `${path}.pool[${routeIndex}]`,
            `duplicate route "${routeName}"`,
            `${where}, пул консилиума: маршрут «${routeName}» указан дважды.`,
          )
        }
        pool.push(routeName)
      })
    }
    if (pool.length < 2) {
      v.add(
        `${path}.pool`,
        'must list at least two routes',
        `${where}, пул консилиума: нужно минимум два маршрута разных семейств — сейчас в пуле ${pool.length}.`,
      )
    }
    const roles: Record<string, string | null> = {}
    if (!isRecord(entry.roles)) {
      v.add(`${path}.roles`, 'must be an object of role -> route', `${where}: роли — это пары «роль: маршрут».`)
    } else {
      for (const [role, routeName] of Object.entries(entry.roles)) {
        if (!NAME.test(role)) {
          v.add(
            `${path}.roles.${role}`,
            'role name must match [a-z0-9][a-z0-9-]*',
            `${where}: имя роли «${role}» не по формату — ${NAME_RULE}.`,
          )
        }
        if (routeName === null) {
          roles[role] = null
          continue
        }
        if (typeof routeName !== 'string' || routeName.length === 0) {
          v.add(
            `${path}.roles.${role}`,
            'must be a route name or null (an explicitly uncovered role)',
            `${where}, роль «${role}»: нужен маршрут или null, если роль намеренно без маршрута.`,
          )
          continue
        }
        roles[role] = routeName
      }
      if (!Object.hasOwn(roles, 'chairman')) {
        v.add(
          `${path}.roles`,
          'must describe the chairman role "chairman"',
          `${where}: нет роли chairman — она председатель консилиума и обязательна.`,
        )
      } else if (roles.chairman === null) {
        v.add(
          `${path}.roles.chairman`,
          'is the chairman role and cannot be left without a route',
          `${where}, роль chairman: председатель не может остаться без маршрута.`,
        )
      }
    }
    const purpose = optionalString(entry.purpose, `${path}.purpose`, v, `${where}, назначение`)
    layouts.push({
      name,
      active: entry.active === true,
      ...purpose === undefined ? {} : { purpose },
      pool,
      roles,
    })
  })
  return layouts
}

function routeMap(routes: readonly Route[]): Map<string, Route> {
  return new Map(routes.map(route => [route.name, route]))
}

function familyOf(name: string, routes: Map<string, Route>, v: Violations, path: string, where: string): string | undefined {
  const route = routes.get(name)
  if (route === undefined) {
    v.add(path, `unknown route "${name}"`, `${where}: маршрута «${name}» нет среди маршрутов.`)
    return undefined
  }
  return route.family
}

function checkPoolFamilies(
  layouts: readonly Layout[],
  routes: Map<string, Route>,
  v: Violations,
): void {
  layouts.forEach(layout => {
    const where = `Раскладка «${layout.name}», пул консилиума`
    const families = new Set<string>()
    layout.pool.forEach((name, index) => {
      const family = familyOf(name, routes, v, `layouts.${layout.name}.pool[${index}]`, where)
      if (family === undefined) return
      if (families.has(family)) {
        v.add(
          `layouts.${layout.name}.pool[${index}]`,
          `repeats family "${family}" (the pool is distinct by family)`,
          `${where}: маршрут «${name}» повторяет семейство «${family}» — в пуле нужны разные семейства моделей.`,
        )
      }
      families.add(family)
    })
    layout.pool.forEach((name, index) => {
      const route = routes.get(name)
      if (route?.peak === 'wait') {
        v.add(
          `layouts.${layout.name}.pool[${index}]`,
          `route "${name}" waits out peak and cannot join the pool`,
          `${where}: маршрут «${name}» пережидает пик и в пул не годится.`,
        )
      }
    })
  })
}

/**
 * Pool diversity inside every peak window, evaluated on the route each member
 * actually uses then (its peak twin when it has one). This is the check of
 * decision 10: a pool that is diverse by base route but collapses onto one
 * family during peak is refused.
 */
function checkPeakWindowNames(
  routes: readonly Route[],
  windows: readonly PeakWindow[],
  v: Violations,
): void {
  const known = new Set(windows.map(window => window.name))
  for (const route of routes) {
    for (const name of route.peakWindows ?? []) {
      if (!known.has(name)) {
        v.add(
          `routes.${route.name}.peak_windows`,
          `unknown peak window "${name}"`,
          `Маршрут «${route.name}», окна пика: окна «${name}» нет в peak_windows.`,
        )
      }
    }
  }
}

function checkWindowDiversity(
  layouts: readonly Layout[],
  routes: Map<string, Route>,
  windows: readonly PeakWindow[],
  v: Violations,
): void {
  for (const window of windows) {
    for (const layout of layouts) {
      const families = new Set<string>()
      for (const name of layout.pool) {
        const route = routes.get(name)
        if (route === undefined) continue
        const applies = route.peak === 'route'
          && (route.peakWindows === undefined || route.peakWindows.includes(window.name))
        const effective = applies ? routes.get(route.peakTarget ?? '') : route
        if (effective === undefined) continue
        if (families.has(effective.family)) {
          v.add(
            `peak_windows.${window.name}`,
            `collapses layout "${layout.name}" pool onto family "${effective.family}" via route "${name}"`,
            `Окно пика «${window.name}»: в раскладке «${layout.name}» маршрут «${name}» идёт в это окно на семейство «${effective.family}», которое уже занято другим маршрутом пула — две роли получат одну модель.`,
          )
        }
        families.add(effective.family)
      }
      if (families.size < 2) {
        v.add(
          `peak_windows.${window.name}`,
          `layout "${layout.name}" pool has fewer than two families during the window`,
          `Окно пика «${window.name}»: в пуле раскладки «${layout.name}» во время окна меньше двух семейств моделей.`,
        )
      }
    }
  }
}

function checkTwinFamilies(routes: readonly Route[], map: Map<string, Route>, v: Violations): void {
  for (const route of routes) {
    if (route.peak !== 'route') continue
    const target = map.get(route.peakTarget ?? '')
    if (target === undefined) {
      v.add(
        `routes.${route.name}.peak_target`,
        `unknown route "${route.peakTarget ?? ''}"`,
        `Маршрут «${route.name}», пиковый двойник: маршрута «${route.peakTarget ?? ''}» нет.`,
      )
      continue
    }
    if (target.name === route.name) {
      v.add(
        `routes.${route.name}.peak_target`,
        'a peak twin must be a different route',
        `Маршрут «${route.name}», пиковый двойник: нельзя указать сам маршрут — в пик он остался бы тем же.`,
      )
      continue
    }
    if (target.family !== route.family) {
      v.add(
        `routes.${route.name}.peak_target`,
        `peak twin "${target.name}" must carry the same family "${route.family}", got "${target.family}"`,
        `Маршрут «${route.name}», пиковый двойник «${target.name}»: семейство должно совпадать с «${route.family}», а сейчас «${target.family}».`,
      )
    }
    if (target.peak === 'wait') {
      v.add(
        `routes.${route.name}.peak_target`,
        `peak twin "${target.name}" waits out peak and cannot be the route used inside a window`,
        `Маршрут «${route.name}», пиковый двойник «${target.name}»: он пережидает пик, в окне на него не перейти.`,
      )
    }
  }
}

/** One violation per (layout, missing role) pair. */
function checkRoleSets(layouts: readonly Layout[], v: Violations): void {
  const declared = new Set<string>()
  for (const layout of layouts) {
    for (const role of Object.keys(layout.roles)) declared.add(role)
  }
  for (const layout of layouts) {
    for (const role of declared) {
      if (Object.hasOwn(layout.roles, role)) continue
      v.add(
        `layouts.${layout.name}.roles`,
        `missing role "${role}" (every layout of the file declares the same roles)`,
        `Раскладка «${layout.name}»: нет роли «${role}» — набор ролей должен совпадать во всех раскладках файла.`,
      )
    }
  }
}

function checkRoleRoutes(layouts: readonly Layout[], map: Map<string, Route>, v: Violations): void {
  for (const layout of layouts) {
    for (const [role, routeName] of Object.entries(layout.roles)) {
      if (routeName === null) continue
      if (!map.has(routeName)) {
        v.add(
          `layouts.${layout.name}.roles.${role}`,
          `unknown route "${routeName}"`,
          `Раскладка «${layout.name}», роль «${role}»: маршрута «${routeName}» нет среди маршрутов.`,
        )
      }
    }
  }
}

function checkActiveLayoutCount(layouts: readonly Layout[], v: Violations): void {
  const active = layouts.filter(layout => layout.active)
  if (active.length !== 1) {
    v.add(
      'layouts',
      `exactly one layout must be active, found ${active.length}`,
      `Активных раскладок ${active.length}, а нужна ровно одна: включите active: true у одной раскладки.`,
    )
  }
}

/** Validate and normalize one parsed YAML document. */
export function validateLayouts(raw: unknown): LayoutsFile {
  const v = new Violations()
  if (!isRecord(raw)) {
    throw new OntoshipError('LAYOUTS_INVALID', 'layouts document must be a YAML mapping', {
      violations: ['document: must be a YAML mapping'],
      problems: ['Файл раскладок должен быть YAML-словарём с ключами version, peak_windows, routes и layouts.'],
    })
  }
  checkKeys(raw, ['version', 'peak_windows', 'routes', 'layouts'], 'document', v, 'Файл раскладок')
  if (raw.version !== 1) {
    v.add('version', 'must be 1', 'Файл раскладок: version должен быть 1.')
  }
  const peakWindows = normalizeWindows(raw.peak_windows, v)
  const routes = normalizeRoutes(raw.routes, v)
  const layouts = normalizeLayouts(raw.layouts, v)
  const map = routeMap(routes)
  checkRoleSets(layouts, v)
  checkActiveLayoutCount(layouts, v)
  checkRoleRoutes(layouts, map, v)
  checkPoolFamilies(layouts, map, v)
  // Window diversity is checked before the per-twin family rule so a pool that
  // collapses onto one family is named as such, not as a single bad twin.
  checkPeakWindowNames(routes, peakWindows, v)
  checkWindowDiversity(layouts, map, peakWindows, v)
  checkTwinFamilies(routes, map, v)
  if (v.items.length > 0) {
    throw new OntoshipError(
      'LAYOUTS_INVALID',
      `layouts document is invalid:\n- ${v.items.join('\n- ')}`,
      { violations: v.items, problems: v.problems },
    )
  }
  return { version: 1, peakWindows, routes, layouts }
}

/** The single active layout of a validated document. */
export function activeLayout(layouts: LayoutsFile): Layout {
  const active = layouts.layouts.filter(layout => layout.active)
  if (active.length !== 1) {
    throw new OntoshipError('LAYOUTS_INVALID', `exactly one layout must be active, found ${active.length}`, {
      problems: [`Активных раскладок ${active.length}, а нужна ровно одна.`],
    })
  }
  return active[0]!
}

/** The route a role resolves to, or null when the role is declared but uncovered. */
export function routeOfRole(layout: Layout, role: string): string | null | undefined {
  if (!Object.hasOwn(layout.roles, role)) return undefined
  return layout.roles[role] ?? null
}
