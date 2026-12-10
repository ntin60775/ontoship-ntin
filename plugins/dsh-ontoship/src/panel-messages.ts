/**
 * The panel's wording for host refusals. The Host keeps one stable error code
 * and one English detail for the journal and tools; the panel needs a line an
 * operator can act on and the schema's per-violation sentences. The panel never
 * re-reads or edits the detail: it shows what the Host named.
 */

/** Which panel action the refusal answers. */
export type PanelAction = 'read' | 'save'

const REASONS: Readonly<Record<string, string>> = {
  LAYOUTS_CONFLICT: 'файл изменился снаружи — правки не записаны',
  LAYOUTS_LOCKED: 'файл сейчас пишет другой процесс — повторите через несколько секунд',
  LAYOUTS_LOCK_FAILED: 'не удалось заблокировать файл',
  LAYOUTS_YAML: 'файл не разбирается как YAML',
  LAYOUTS_RENDER: 'файл не удалось записать без потери комментариев',
  LAYOUTS_UNREADABLE: 'файл не удалось прочитать',
  LAYOUTS_MISSING: 'файл раскладок пропал',
  LAYOUTS_NOT_LOADED: 'файл раскладок ещё не прочитан',
  LAYOUTS_EXAMPLE_MISSING: 'не найден образец раскладок для первого запуска',
  LAYOUTS_SEED_FAILED: 'не удалось создать файл раскладок из образца',
  NO_ACTIVE_LAYOUT: 'в файле нет активной раскладки',
  PANEL_OFFLINE: 'нет связи с хостом DSH',
  PANEL_FORBIDDEN: 'нужен доступ владельца',
  PANEL_ENDPOINT: 'хост не знает эту операцию панели',
  PANEL_FAILED: 'хост не смог выполнить операцию',
}

/**
 * The banner headline of a refused panel action.
 * @param code - the Host's stable refusal code, when the failure came from it.
 * @param action - what the operator was doing.
 * @returns one Russian sentence naming the action and the reason.
 */
export function panelErrorTitle(code: string | undefined, action: PanelAction): string {
  const lead = action === 'read' ? 'Раскладки не прочитаны' : 'Не сохранено'
  if (code === 'LAYOUTS_INVALID') {
    // A read is refused by the file, a write by the draft: the same code names
    // a different culprit depending on the action.
    return action === 'read'
      ? `${lead}: файл не прошёл проверку`
      : `${lead}: правки не прошли проверку`
  }
  return `${lead}: ${code === undefined ? 'операция не удалась' : REASONS[code] ?? 'операция не удалась'}`
}

/**
 * The per-violation sentences the schema attached to a refusal, ready to show.
 * @param details - the refusal details as they crossed the channel.
 * @returns the Russian sentences, in the order the schema found the violations.
 */
export function panelProblems(details: unknown): readonly string[] {
  if (typeof details !== 'object' || details === null) return []
  const raw = (details as { problems?: unknown }).problems
  if (!Array.isArray(raw)) return []
  return raw.filter((item): item is string => typeof item === 'string' && item.length > 0)
}
