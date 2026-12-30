// SPDX-License-Identifier: GPL-3.0-only
// Capture Freeboard locally. Keep WebGL, simulation time and network access out of playback.
// See ../protonk-2026-12-30.md for sources, credits and build instructions.
const fs = require('node:fs')
const path = require('node:path')
const { execFileSync } = require('node:child_process')
const { chromium } = require('playwright')
const { build } = require('esbuild')
const root = path.resolve(__dirname, '../..')
const pool = path.resolve(root, '../protonk/a-pulso')
const revision = '7104b32667ed5e4e26ea1438cab7ae863fe1f17c'

// Use the named revision even after a session updates the sibling checkout.
function upstream(file) {
  return execFileSync('git', ['-C', pool, 'show', revision + ':' + file], { encoding: 'utf8' })
}

function read(name) {
  const buf = fs.readFileSync(path.join(root, 'audio', 'jam-' + name + '.wav'))
  // These three specific two-second mono fixtures have standard 44-byte headers.
  if (buf.length !== 96044 || buf.readUInt32LE(24) !== 24000 || buf.toString('ascii', 36, 40) !== 'data')
    throw Error('Unexpected WAV format')
  return buf
}

function clicks(mix, piano) {
  const starts = []
  let last = -Infinity
  for (let i = 44; i < mix.length; i += 2) {
    if (mix.readInt16LE(i) === piano.readInt16LE(i)) continue
    const sample = (i - 44) / 2
    if (sample - last > 120) starts.push(sample)
    last = sample
  }
  if (starts.length < 3) throw Error('Missing third click')
  return starts.map(n => (n - starts[0]) / 24000)
}

async function renderer() {
  const result = await build({
    entryPoints: [path.join(__dirname, 'capture.mjs')],
    plugins: [{
      name: 'freeboard',
      setup(builder) {
        builder.onResolve({ filter: /^freeboard\// }, args =>
          ({ path: 'site/' + args.path, namespace: 'pool' }))
        builder.onResolve({ filter: /^\./, namespace: 'pool' }, args =>
          ({ path: path.posix.join(path.posix.dirname(args.importer), args.path), namespace: 'pool' }))
        builder.onLoad({ filter: /.*/, namespace: 'pool' }, args => ({ contents: upstream(args.path) }))
      }
    }],
    bundle: true, write: false
  })
  return result.outputFiles[0].text
}

async function main() {
  const js = await renderer()
  const runs = {}
  const browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--mute-audio'] })
  try {
    const page = await browser.newPage({ offline: true })
    await page.setContent('<canvas style="width:820px;height:530px"></canvas>')
    await page.addScriptTag({ content: js })
    const piano = read('question')
    for (const bpm of [90, 120]) {
      const mix = read(bpm)
      const beats = clicks(mix, piano)
      await page.evaluate(delay => openPool(delay), beats[2])
      const frames = []
      for (let tick = 0; tick <= 420; tick += 4)
        frames.push(await page.evaluate(t => readFrame(t), tick))
      if (new Set(frames.map(f => f[1])).size < 100) throw Error('Check WebGL rendering')
      console.log(bpm, beats, frames.at(-1)[0], 'litres')
      runs[bpm] = { beats, frames, wav: mix.toString('base64') }
    }
  } finally {
    await browser.close()
  }
  const html = fs.readFileSync(path.join(__dirname, 'player.html.in'), 'utf8')
    .replace('MIT_NOTICE', () => upstream('LICENSE'))
    .replace('POOL_RUNS', () => JSON.stringify(runs))
  const out = path.resolve(__dirname, '../_site')
  fs.mkdirSync(out, { recursive: true })
  fs.writeFileSync(path.join(out, 'beat-three.html'), html)
}

main().catch(err => { console.error(err); process.exitCode = 1 })
