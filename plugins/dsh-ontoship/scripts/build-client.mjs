/**
 * Build the browser half into the one artifact the DSH Client module loader
 * expects: a `window.__ModuleLoader__.load` call whose factory returns the
 * plugin's exports. React and its JSX runtime stay external to the bundle and
 * come from the page's module table.
 */
import { build, version } from 'esbuild'
import { mkdirSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const outfile = join(root, 'dist', 'client.js')

const result = await build({
  entryPoints: [join(root, 'client-src', 'index.tsx')],
  bundle: true,
  write: false,
  format: 'cjs',
  platform: 'browser',
  target: ['es2022'],
  jsx: 'automatic',
  external: ['react', 'react/jsx-runtime'],
  legalComments: 'none',
  sourcemap: false,
  minify: false,
  logLevel: 'silent',
})

const body = result.outputFiles[0].text
const wrapper = [
  'window.__ModuleLoader__.load({',
  "  id: 'dsh-ontoship',",
  '  factory: require => {',
  '    var module = { exports: {} };',
  '    var exports = module.exports;',
  body,
  '    return module.exports;',
  '  },',
  '});',
  '',
].join('\n')

mkdirSync(dirname(outfile), { recursive: true })
writeFileSync(outfile, wrapper, 'utf8')
console.log(`built ${outfile} (${Buffer.byteLength(wrapper, 'utf8')} bytes, esbuild ${version})`)
console.log(`externals: react, react/jsx-runtime`)