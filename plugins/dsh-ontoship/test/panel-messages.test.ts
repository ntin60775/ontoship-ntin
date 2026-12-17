/**
 * spec: docs/plans/layouts-panel-creation.md#Г2 — the panel names the not-configured refusal
 * The panel's wording: a refusal keeps one stable Host code, and the panel turns
 * it into a sentence the operator can act on without reading the English
 * journal detail. The schema's per-violation sentences travel in `details`.
 */
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { panelErrorTitle, panelProblems } from '../src/panel-messages.ts'

test('a read refusal names the action and the reason', () => {
  assert.equal(panelErrorTitle('LAYOUTS_INVALID', 'read'), 'Раскладки не прочитаны: файл не прошёл проверку')
  assert.equal(panelErrorTitle('PANEL_OFFLINE', 'read'), 'Раскладки не прочитаны: нет связи с хостом DSH')
})

test('a save refusal names the edits, not the untouched file', () => {
  assert.equal(panelErrorTitle('LAYOUTS_INVALID', 'save'), 'Не сохранено: правки не прошли проверку')
  assert.equal(panelErrorTitle('LAYOUTS_CONFLICT', 'save'), 'Не сохранено: файл изменился снаружи — правки не записаны')
  assert.equal(panelErrorTitle('LAYOUTS_LOCKED', 'save'), 'Не сохранено: файл сейчас пишет другой процесс — повторите через несколько секунд')
})

test('every refusal the panel can meet has its own reason', () => {
  for (const code of [
    'LAYOUTS_CONFLICT',
    'LAYOUTS_LOCKED',
    'LAYOUTS_LOCK_FAILED',
    'LAYOUTS_YAML',
    'LAYOUTS_RENDER',
    'LAYOUTS_UNREADABLE',
    'LAYOUTS_NOT_LOADED',
    'LAYOUTS_NOT_CONFIGURED',
    'NO_ACTIVE_LAYOUT',
    'PANEL_OFFLINE',
    'PANEL_FORBIDDEN',
    'PANEL_ENDPOINT',
    'PANEL_FAILED',
  ]) {
    const title = panelErrorTitle(code, 'save')
    assert.doesNotMatch(title, /операция не удалась/, `no reason for ${code}`)
    assert.match(title, /^Не сохранено: \S/, `unexpected header for ${code}: ${title}`)
  }
})

test('an unknown failure stays a truthful headline', () => {
  assert.equal(panelErrorTitle(undefined, 'save'), 'Не сохранено: операция не удалась')
  assert.equal(panelErrorTitle('SOMETHING_NEW', 'read'), 'Раскладки не прочитаны: операция не удалась')
})

test('the per-violation sentences are read from the refusal details', () => {
  assert.deepEqual(
    panelProblems({ problems: ['Первая.', '', 42, 'Вторая.'] }),
    ['Первая.', 'Вторая.'],
  )
  assert.deepEqual(panelProblems({ violations: ['layouts[0].pool: must list at least two routes'] }), [])
  assert.deepEqual(panelProblems(undefined), [])
  assert.deepEqual(panelProblems(null), [])
  assert.deepEqual(panelProblems('ошибка'), [])
})
