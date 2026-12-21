/**
 * Mechanical format checks for the OntoShip operator-text rule on
 * `ask_user_question`. Only shape is judged here: a one-line `;` enumeration,
 * option label length, recognized recommendation markers, recommended order,
 * a single-line description, and a markdown table. Length, meaning, plain
 * wording, internal codes, and comma-separated enumerations stay with the
 * written rule in `AGENTS.md`.
 */
import { existsSync, readFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'

/** Recommendation suffix the host ask tool and its UI recognize. */
const RECOMMENDED_SUFFIX = /\s*(?:\((?:recommended|推荐)\)|（(?:recommended|推荐)）)\s*$/i

/** A markdown table separator row after a pipe-bearing row. */
const TABLE_SEPARATOR = /^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*$/u

function recordOf(value: unknown): Record<string, unknown> | undefined {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
    ? value as Record<string, unknown>
    : undefined
}

function hasMarkdownTable(text: string): boolean {
  const lines = text.split(/\r?\n/u)
  return lines.some((line, index) => index > 0
    && lines[index - 1].includes('|')
    && TABLE_SEPARATOR.test(line))
}

function labelWords(label: string): number {
  return label.replace(RECOMMENDED_SUFFIX, '').trim().split(/\s+/u).filter(Boolean).length
}

function unknownTail(label: string): string | undefined {
  const marker = label.match(RECOMMENDED_SUFFIX)
  const base = marker ? label.slice(0, label.length - marker[0].length) : label
  const trimmed = base.replace(/[\s.,;:!?…]+$/u, '')
  if (!/[)）]$/u.test(trimmed)) return undefined
  const open = Math.max(trimmed.lastIndexOf('('), trimmed.lastIndexOf('（'))
  return open < 0 ? undefined : trimmed.slice(open)
}

/**
 * Report every mechanical format violation in one `ask_user_question` call.
 * Non-conforming arguments are skipped here: the tool schema owns their own
 * failures and this gate must not replace it.
 * @param args - parsed tool arguments as the model sent them.
 * @returns readable reasons, empty when the call passes the shape checks.
 */
export function askFormatViolations(args: unknown): string[] {
  const root = recordOf(args)
  const questions = root?.questions
  if (!Array.isArray(questions)) return []
  const violations = new Set<string>()
  for (const rawQuestion of questions) {
    const question = recordOf(rawQuestion)
    if (question === undefined) continue
    if (typeof question.question === 'string') {
      if (question.question.includes(';') && !question.question.includes('\n')) {
        violations.add('Поле вопроса: перечисление идёт строкой через «;»; пункты должны быть с новой строки.')
      }
      if (hasMarkdownTable(question.question)) {
        violations.add('Поле вопроса: таблица не читается; подробности перенеси в чат до вызова.')
      }
    }
    if (!Array.isArray(question.options)) continue
    const options = question.options.map(recordOf).filter((option): option is Record<string, unknown> => option !== undefined)
    const labels = options.map(option => typeof option.label === 'string' ? option.label : '')
    for (const label of labels) {
      if (label === '') continue
      const words = labelWords(label)
      if (words > 4) {
        violations.add(`Название варианта «${label}» длиннее 4 слов.`)
      }
      const tail = unknownTail(label)
      if (tail !== undefined) {
        if (/(?:recommended|推荐)/iu.test(tail)) {
          violations.add(`Пометка «${tail}» стоит не в конце названия или повторяется: допустим один литерал (Recommended) в конце.`)
        } else {
          violations.add(`Пометка «${tail}» не распознана: допустим только машинный литерал (Recommended).`)
        }
      }
    }
    if (labels.findIndex(label => RECOMMENDED_SUFFIX.test(label)) > 0) {
      violations.add('Рекомендованный вариант должен быть первым.')
    }
    for (const option of options) {
      if (typeof option.description === 'string' && option.description.includes('\n')) {
        violations.add('Описание варианта должно быть одной строкой.')
      }
    }
  }
  return [...violations]
}

/**
 * Whether the session directory belongs to an OntoShip project. Mirrors the
 * host instruction loader's root walk (the nearest `.git`) and then checks the
 * managed OntoShip marker in the root `AGENTS.md`.
 * @param cwd - current working directory of the session.
 * @returns true only when the project carries the OntoShip instruction block.
 */
export function isOntoshipProject(cwd: string): boolean {
  let dir = resolve(cwd)
  let root = dir
  for (;;) {
    if (existsSync(join(dir, '.git'))) {
      root = dir
      break
    }
    const parent = dirname(dir)
    if (parent === dir) break
    dir = parent
  }
  try {
    return readFileSync(join(root, 'AGENTS.md'), 'utf8').includes('<!-- BEGIN ontoship -->')
  } catch {
    return false
  }
}
