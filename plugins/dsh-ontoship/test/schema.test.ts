/**
spec: docs/plans/delegation-roles.md#Г2 — the role set is identical in every layout of the file
*/

/**
 * К2.1 (Г2): the layout schema refuses a file whose layouts carry different
 * role sets and names the layout and the role. It keeps the earlier checks:
 * a one-route pool, a duplicated family, a pool route that waits out peak, a
 * peak window that collapses the pool onto one family, and the chairman
 * `chairman` role. К2.3 guards the shared fixture's own role set.
 */
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { OntoshipError } from '../src/errors.ts'
import { activeLayout, validateLayouts } from '../src/schema.ts'
import { validLayouts } from './helpers.ts'

function refusal(mutate: (document: Record<string, unknown>) => void): OntoshipError {
  const document = validLayouts()
  mutate(document)
  try {
    validateLayouts(document)
  } catch (error) {
    assert.ok(error instanceof OntoshipError, `expected OntoshipError, got ${String(error)}`)
    const violations = error.details.violations as unknown as string[]
    const problems = error.details.problems as unknown as string[]
    assert.ok(Array.isArray(violations), 'the refusal must keep its machine violations')
    assert.ok(Array.isArray(problems), 'the refusal must carry one sentence per violation for the panel')
    assert.equal(problems.length, violations.length, 'every violation needs exactly one panel sentence')
    for (const problem of problems) {
      assert.match(problem, /[А-Яа-яЁё]/, `panel sentence is not in the operator's language: ${problem}`)
      assert.doesNotMatch(
        problem,
        /\bmust\b|\bunknown\b|\bduplicate\b|^[a-z_]+\[\d+\]/,
        `panel sentence leaks the machine message: ${problem}`,
      )
    }
    return error
  }
  assert.fail('expected the schema to refuse the document')
}

function layouts(document: Record<string, unknown>): Array<Record<string, unknown>> {
  return document.layouts as Array<Record<string, unknown>>
}

function routes(document: Record<string, unknown>): Array<Record<string, unknown>> {
  return document.routes as Array<Record<string, unknown>>
}

test('a valid document passes and names its active layout and chairman route', () => {
  const document = validLayouts()
  const parsed = validateLayouts(document)
  assert.equal(activeLayout(parsed).name, 'fresh')
  assert.equal(parsed.layouts[0]!.roles.chairman, 'glm-high')
  assert.deepEqual(parsed.layouts[0]!.pool, ['q38', 'glm-high', 'qmax'])
})

test('a layout purpose is optional free text and an empty one is refused', () => {
  const document = validLayouts()
  layouts(document)[0]!.purpose = 'обычная работа: дешёвый пул'
  const parsed = validateLayouts(document)
  assert.equal(parsed.layouts[0]!.purpose, 'обычная работа: дешёвый пул')
  assert.equal(parsed.layouts[1]!.purpose, undefined)

  const error = refusal((broken) => {
    layouts(broken)[0]!.purpose = ''
  })
  assert.match(error.message, /layouts\[0\]\.purpose: must be a non-empty string/)
})

test('an omitted peak value normalizes to normal', () => {
  const document = validLayouts()
  delete routes(document)[0]!.peak
  const parsed = validateLayouts(document)
  assert.equal(parsed.routes[0]!.peak, 'normal')
})

test('a pool of one route is refused', () => {
  const error = refusal(document => {
    layouts(document)[0]!.pool = ['q38']
  })
  assert.match(error.message, /must list at least two routes/)
})

test('a pool that repeats a family is refused', () => {
  const error = refusal(document => {
    routes(document)[1]!.family = 'qwen3.8-flash'
  })
  assert.match(error.message, /repeats family "qwen3.8-flash"/)
})

test('a pool route that waits out peak is refused', () => {
  const error = refusal(document => {
    ;(layouts(document)[0]!.pool as string[]).push('cash-wait')
  })
  assert.match(error.message, /waits out peak and cannot join the pool/)
})

test('a peak window that collapses the pool onto one family is refused', () => {
  const error = refusal(document => {
    layouts(document)[0]!.pool = ['cash', 'q38']
    const q38 = routes(document)[0]!
    q38.peak = 'route'
    q38.peak_target = 'cash-plan'
  })
  assert.match(error.message, /collapses layout "fresh" pool onto family "deepseek-flash"/)
})

test('a peak twin must carry the family of its base route', () => {
  const error = refusal(document => {
    const wait = routes(document).find(route => route.name === 'cash-wait')!
    wait.peak = 'route'
    wait.peak_target = 'q38'
  })
  assert.match(error.message, /must carry the same family "deepseek-flash", got "qwen3.8-flash"/)
})

test('a peak twin that waits out peak is refused', () => {
  const error = refusal(document => {
    const wait = routes(document).find(route => route.name === 'cash-wait')!
    wait.family = 'deepseek-flash'
    const cash = routes(document).find(route => route.name === 'cash')!
    cash.peak_target = 'cash-wait'
    wait.peak = 'wait'
  })
  assert.match(error.message, /waits out peak and cannot be the route used inside a window/)
})

test('the chairman role chairman is required', () => {
  const error = refusal(document => {
    delete (layouts(document)[0]!.roles as Record<string, unknown>).chairman
  })
  assert.match(error.message, /must describe the chairman role "chairman"/)
})

test('the chairman role cannot be left without a route', () => {
  const error = refusal(document => {
    ;(layouts(document)[0]!.roles as Record<string, unknown>).chairman = null
  })
  assert.match(error.message, /is the chairman role and cannot be left without a route/)
})

test('the shared fixture declares the same seven roles in every layout (К2.3)', () => {
  // К2.3 (Г2): the fixture itself satisfies the invariant every schema test leans on.
  const parsed = validateLayouts(validLayouts())
  const roles = Object.keys(parsed.layouts[0]!.roles).sort()
  assert.equal(roles.length, 7)
  for (const layout of parsed.layouts) {
    assert.deepEqual(Object.keys(layout.roles).sort(), roles, `layout ${layout.name} must carry the same roles`)
  }
})

test('a layout that drops a role another layout declares is refused by layout and role', () => {
  // Precondition only: the fixture declares the role we drop from the other
  // layout, so the deletion is exactly the divergence the invariant forbids.
  assert.ok(
    Object.hasOwn(layouts(validLayouts())[0]!.roles as Record<string, unknown>, 'reviewer-spec'),
    'precondition: the fixture declares reviewer-spec',
  )

  const error = refusal((document) => {
    delete (layouts(document)[1]!.roles as Record<string, unknown>)['reviewer-spec']
  })
  assert.ok(
    (error.details.violations as string[]).some(violation =>
      violation.startsWith('layouts.other.roles: missing role "reviewer-spec"')),
    `machine violation must name the layout and the role: ${String(error.details.violations)}`,
  )
  assert.ok(
    (error.details.problems as string[]).includes(
      'Раскладка «other»: нет роли «reviewer-spec» — набор ролей должен совпадать во всех раскладках файла.',
    ),
    `panel sentence must name the layout and the role: ${String(error.details.problems)}`,
  )
})

test('a role declared with null counts as declared, since the set is compared by keys', () => {
  // Г2: «Файл, в одной из раскладок которого нет роли из объединения ролей
  // этого файла, отвергается». `null` — объявленная роль без маршрута,
  // поэтому набор сравнивается по ключам, а не по значениям.
  const document = validLayouts()
  ;(layouts(document)[0]!.roles as Record<string, unknown>).worker = null
  ;(layouts(document)[1]!.roles as Record<string, unknown>).worker = null
  assert.doesNotThrow(() => validateLayouts(document), 'a role declared as null in every layout is a declared role')

  const error = refusal((broken) => {
    ;(layouts(broken)[0]!.roles as Record<string, unknown>).worker = null
  })
  assert.ok(
    (error.details.violations as string[]).some(violation =>
      violation.startsWith('layouts.other.roles: missing role "worker"')),
    `the null role of the first layout must still be required in the other: ${String(error.details.violations)}`,
  )
  assert.ok(
    (error.details.problems as string[]).includes(
      'Раскладка «other»: нет роли «worker» — набор ролей должен совпадать во всех раскладках файла.',
    ),
    `panel sentence: ${String(error.details.problems)}`,
  )
})

test('zero active layouts is refused', () => {
  const error = refusal(document => {
    layouts(document)[0]!.active = false
  })
  assert.match(error.message, /exactly one layout must be active, found 0/)
})

test('two active layouts are refused', () => {
  const error = refusal(document => {
    layouts(document)[1]!.active = true
  })
  assert.match(error.message, /exactly one layout must be active, found 2/)
})

test('an unknown role route is refused', () => {
  const error = refusal(document => {
    ;(layouts(document)[0]!.roles as Record<string, unknown>).curator = 'ghost'
  })
  assert.match(error.message, /unknown route "ghost"/)
})

test('an unknown peak target is refused', () => {
  const error = refusal(document => {
    routes(document).find(route => route.name === 'cash')!.peak_target = 'ghost'
  })
  assert.match(error.message, /peak_target: unknown route "ghost"/)
})

test('a window that ends before it starts is refused', () => {
  const error = refusal(document => {
    ;(document.peak_windows as Array<Record<string, unknown>>)[0]!.end = '08:00'
  })
  assert.match(error.message, /start must be earlier than end/)
})

test('an unknown time zone and an unknown key are refused', () => {
  const zone = refusal(document => {
    ;(document.peak_windows as Array<Record<string, unknown>>)[0]!.timezone = 'Mars/Olympus'
  })
  assert.match(zone.message, /unknown IANA time zone/)
  const key = refusal(document => {
    ;(routes(document)[0] as Record<string, unknown>).speed = 'fast'
  })
  assert.match(key.message, /unknown key "speed"/)
})
test('the panel gets one plain sentence per violation, named by layout and window', () => {
  const error = refusal((document) => {
    layouts(document)[0]!.pool = ['q38']
  })
  const problems = error.details.problems as string[]
  assert.ok(problems.includes(
    'Раскладка «fresh», пул консилиума: нужно минимум два маршрута разных семейств — сейчас в пуле 1.',
  ), `pool sentence: ${problems.join(' | ')}`)
  assert.ok(problems.includes(
    'Окно пика «morning»: в пуле раскладки «fresh» во время окна меньше двух семейств моделей.',
  ), `window sentence: ${problems.join(' | ')}`)
})

test('a document that is not a mapping is explained for the panel too', () => {
  assert.throws(
    () => validateLayouts('нет'),
    (error: unknown) => {
      assert.ok(error instanceof OntoshipError)
      assert.equal(error.code, 'LAYOUTS_INVALID')
      assert.deepEqual(error.details.problems, [
        'Файл раскладок должен быть YAML-словарём с ключами version, peak_windows, routes и layouts.',
      ])
      return true
    },
  )
})

test('a rejected name repeats the name the operator typed', () => {
  const layout = refusal((document) => {
    layouts(document)[0]!.name = 'Моя раскладка'
  })
  assert.ok(
    (layout.details.problems as string[]).some(problem => problem.includes('«Моя раскладка»')),
    `layout problem must name the typed layout: ${String(layout.details.problems)}`,
  )

  const route = refusal((document) => {
    ;(routes(document)[0] as Record<string, unknown>).name = 'Q_38'
  })
  assert.ok(
    (route.details.problems as string[]).some(problem => problem.includes('«Q_38»')),
    `route problem must name the typed route: ${String(route.details.problems)}`,
  )
})

test('a route cannot be its own peak twin', () => {
  const error = refusal((document) => {
    const q38 = routes(document)[0]!
    q38.peak = 'route'
    q38.peak_target = 'q38'
  })
  assert.match(error.message, /a peak twin must be a different route/)
})
