/**
 * Ишью 35: текстовое правило ask-вопроса не соблюдалось, поэтому его форма
 * проверяется механически до показа карточки. Тест воспроизводит реальный
 * сбой из сессии и охраняет границы: длину не проверяем, вне проекта
 * OntoShip не вмешиваемся.
 */
import assert from 'node:assert/strict'
import { mkdirSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { test } from 'node:test'
import { askFormatViolations, isOntoshipProject } from '../src/ask-format.ts'
import { apply } from '../src/host.ts'
import { tempDir } from './helpers.ts'

const FAILING_QUESTION = 'Задумка тикета 4, как я её понял: после функциональных тикетов обновляем README трёх пакетов, страницы подсистем workspace/web-client, upgrade guide и запись выпуска (включая откат и потерю раскладки), проверяем полноту всех восьми словарей и сгенерированные каталоги; обновляем затронутые web-ожидания по механическому критерию; делаем одну живую пробу с GIF и скриншотами; прогоняем охранные гейты, включая fork:invariants и focused ui-sidebar/ui-theme; финальную приёмку делает оператор по GIF и отчёту. Верно?'

function askArgs(question: string, options: Array<{ label: string; description?: string }> = []): unknown {
  return { questions: [{ header: 'Понимание тикета 4', question, options }] }
}

test('real one-line semicolon question is refused', () => {
  const violations = askFormatViolations(askArgs(FAILING_QUESTION, [
    { label: 'Верно', description: 'Границы и проверка поняты правильно.' },
    { label: 'Поправить', description: 'Уточню границу или проверку.' },
  ]))
  assert.equal(violations.length, 1, violations.join('; '))
  assert.match(violations[0], /перечисление.*«;».*с новой строки/)
})

test('a long question without a semicolon passes: length is not gated', () => {
  const long = 'Нужно ли перенести запуск на завтра, если сегодня уже заняты все три рабочих места и два проверяющих, а перенос добавит к выпуску один рабочий день и потребует повторно прогнать все проверки этого среза перед приёмкой?'
  assert.deepEqual(askFormatViolations(askArgs(long, [{ label: 'Перенести' }, { label: 'Не переносить' }])), [])
})

test('a multiline list passes even when items end with a semicolon', () => {
  const question = 'Задумка тикета 1, как я её понял:\n- первое;\n- второе;\nВерно?'
  assert.deepEqual(askFormatViolations(askArgs(question, [{ label: 'Верно' }])), [])
})

test('a markdown table in the question is refused', () => {
  const question = 'Выбрать раскладку?\n| вариант | маршрут |\n| --- | --- |\n| fresh | q38 |'
  const violations = askFormatViolations(askArgs(question, [{ label: 'Да' }]))
  assert.ok(violations.some(violation => violation.includes('таблица')), violations.join('; '))
})

test('option label longer than four words is refused', () => {
  const violations = askFormatViolations(askArgs('Принять срез?', [
    { label: 'Принять срез целиком как есть' },
  ]))
  assert.ok(violations.some(violation => violation.includes('длиннее 4 слов')), violations.join('; '))
})

test('recommended option must be first', () => {
  const notFirst = askFormatViolations(askArgs('Принять срез?', [
    { label: 'Изменить' },
    { label: 'Принять (Recommended)' },
  ]))
  assert.ok(notFirst.some(violation => violation.includes('Рекомендованный')), notFirst.join('; '))
  const first = askFormatViolations(askArgs('Принять срез?', [
    { label: 'Принять (Recommended)' },
    { label: 'Изменить' },
  ]))
  assert.deepEqual(first, [])
})

// spec: docs/plans/utr-adoption.md#Г3 — распознанный маркер — отдельный литерал
test('recognized recommendation markers do not count as label words', () => {
  for (const marker of ['(Recommended)', '(推荐)']) {
    const label = `Принять срез целиком сейчас ${marker}`
    const violations = askFormatViolations(askArgs('Принять срез?', [{ label }]))
    assert.deepEqual(violations, [], `${marker}: ${violations.join('; ')}`)
  }
  const tooLong = askFormatViolations(askArgs('Принять срез?', [{
    label: 'Принять срез целиком как есть (Recommended)',
  }]))
  assert.ok(tooLong.some(violation => violation.includes('длиннее 4 слов')),
    tooLong.join('; '))
})

// spec: docs/plans/utr-adoption.md#Г3 — русские пометки и иные хвосты отвергаются
test('unknown recommendation tails are refused', () => {
  // Отрицательный пример собран из частей намеренно: в живых правилах и
  // примерах русская пометка не остаётся.
  const russian = 'Принять (' + ['рекоменд', 'ую'].join('') + ')'
  const russianViolations = askFormatViolations(askArgs('Принять срез?', [{
    label: russian,
  }]))
  assert.ok(russianViolations.some(violation =>
    violation.includes('не распознана') && violation.includes('(Recommended)')),
  russianViolations.join('; '))

  for (const label of ['Принять (Recommend)', 'Принять (a (b))']) {
    const violations = askFormatViolations(askArgs('Принять срез?', [{ label }]))
    assert.ok(violations.some(violation => violation.includes('не распознана')),
      `${label}: ${violations.join('; ')}`)
  }
  const period = askFormatViolations(askArgs('Принять срез?', [{
    label: 'Принять (Recommended).',
  }]))
  assert.ok(period.some(violation => violation.includes('не в конце')),
    period.join('; '))
  const duplicate = askFormatViolations(askArgs('Принять срез?', [{
    label: 'Принять (Recommended) (Recommended)',
  }]))
  assert.ok(duplicate.some(violation => violation.includes('повторяется')),
    duplicate.join('; '))
})

test('option description must be one line', () => {
  const violations = askFormatViolations(askArgs('Принять срез?', [
    { label: 'Принять', description: 'первая строка\nвторая строка' },
  ]))
  assert.ok(violations.some(violation => violation.includes('одной строкой')), violations.join('; '))
})

test('project detection uses the nearest .git root and the managed marker', (t) => {
  const dir = tempDir(t)
  mkdirSync(join(dir, '.git'))
  mkdirSync(join(dir, 'nested'))
  writeFileSync(join(dir, 'AGENTS.md'), '# Project\n\n<!-- BEGIN ontoship -->\n')
  assert.equal(isOntoshipProject(dir), true)
  assert.equal(isOntoshipProject(join(dir, 'nested')), true)

  const other = tempDir(t)
  mkdirSync(join(other, '.git'))
  writeFileSync(join(other, 'AGENTS.md'), '# Project\n')
  assert.equal(isOntoshipProject(other), false)
})

interface GateHost {
  readonly listener: (exec: unknown, next: () => Promise<unknown>) => Promise<unknown>
  close(): void
}

function gateHost(dir: string): GateHost {
  let listener: ((exec: unknown, next: () => Promise<unknown>) => Promise<unknown>) | undefined
  const disposers: Array<() => void> = []
  const ctx = {
    tools: { register: () => () => undefined },
    subagents: { startActivation: async () => ({ childId: 'child', name: 'child' }) },
    get(service: string) {
      if (service === 'profileContext') return { name: 'test' }
      if (service === 'workingDirectory') return { get: () => dir }
      return undefined
    },
    on(event: string, registered: typeof listener) {
      if (event === 'tools/pre-execute') listener = registered
      return () => undefined
    },
    inject(_services: readonly string[], callback: (scope: unknown) => void) {
      callback(ctx)
    },
    effect(callback: () => (() => void) | void) {
      const dispose = callback()
      if (typeof dispose === 'function') disposers.push(dispose)
      return () => undefined
    },
    logger: { info: () => undefined, warn: () => undefined, error: () => undefined },
  }
  apply(ctx as never, { dataDir: dir })
  assert.ok(listener !== undefined, 'the plugin did not register the ask gate')
  return {
    listener,
    close() {
      for (const dispose of disposers) dispose()
    },
  }
}

function pretendAsk(question: string): unknown {
  return {
    name: 'ask_user_question',
    arguments: askArgs(question, [{ label: 'Верно' }, { label: 'Поправить' }]),
    agent: { session: { id: 'parent-session' } },
    signal: new AbortController().signal,
  }
}

test('the host gate refuses the real question in an OntoShip project before the card', async (t) => {
  const dir = tempDir(t)
  mkdirSync(join(dir, '.git'))
  writeFileSync(join(dir, 'AGENTS.md'), '# Project\n\n<!-- BEGIN ontoship -->\n')
  const host = gateHost(dir)
  t.after(() => host.close())
  let nextCalled = false
  const decision = await host.listener(pretendAsk(FAILING_QUESTION), async () => {
    nextCalled = true
    return { kind: 'allow' }
  }) as { kind: string; reason?: string }
  assert.equal(decision.kind, 'deny')
  assert.match(decision.reason ?? '', /перечисление.*«;»/)
  assert.equal(nextCalled, false)
})

test('the host gate lets a long valid question through', async (t) => {
  const dir = tempDir(t)
  mkdirSync(join(dir, '.git'))
  writeFileSync(join(dir, 'AGENTS.md'), '# Project\n\n<!-- BEGIN ontoship -->\n')
  const host = gateHost(dir)
  t.after(() => host.close())
  let nextCalled = false
  const question = 'Нужно ли перенести запуск на завтра, если сегодня уже заняты все три рабочих места и два проверяющих, а перенос добавит к выпуску один рабочий день?'
  const decision = await host.listener(pretendAsk(question), async () => {
    nextCalled = true
    return { kind: 'allow' }
  }) as { kind: string }
  assert.equal(decision.kind, 'allow')
  assert.equal(nextCalled, true)
})

test('the host gate stays out of projects without the OntoShip block and non-ask tools', async (t) => {
  const dir = tempDir(t)
  mkdirSync(join(dir, '.git'))
  writeFileSync(join(dir, 'AGENTS.md'), '# Project\n')
  const host = gateHost(dir)
  t.after(() => host.close())
  let nextCalled = false
  const decision = await host.listener(pretendAsk(FAILING_QUESTION), async () => {
    nextCalled = true
    return { kind: 'allow' }
  }) as { kind: string }
  assert.equal(decision.kind, 'allow')
  assert.equal(nextCalled, true)

  nextCalled = false
  const otherTool = await host.listener({ ...pretendAsk(FAILING_QUESTION), name: 'bash' }, async () => {
    nextCalled = true
    return { kind: 'allow' }
  }) as { kind: string }
  assert.equal(otherTool.kind, 'allow')
  assert.equal(nextCalled, true)
})
