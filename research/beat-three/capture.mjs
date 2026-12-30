// SPDX-License-Identifier: GPL-3.0-only
// Follow Protonk's two strokes (examples/freeboard/check.mjs) and tracer
// order (site/freeboard/play.js), taking both stroke times from the count.
import { World } from 'freeboard/runoff.js'
import { Traces } from 'freeboard/traces.js'
import { scene } from 'freeboard/view.js'

const canvas = document.querySelector('canvas')
const gl = canvas.getContext('webgl2', { preserveDrawingBuffer: true, antialias: true })
const screen = scene(canvas)
let pool, lines

window.openPool = delay => {
  pool = new World()
  lines = new Traces()
  pool.hand.feed(0, 5, 4, true)
  pool.hand.feed(.32, 5, 1)
  pool.hand.feed(delay, 5, 1, true)
  pool.hand.feed(delay + .32, 5, 4)
}

window.readFrame = tick => {
  while (pool.tick < tick) {
    pool.step(lines)
    lines.illuminate(pool)
  }
  screen.draw(pool.time, pool, lines)
  if (gl.isContextLost() || gl.getError() !== gl.NO_ERROR) throw Error('WebGL capture failed')
  return [pool.escaped * 1000, canvas.toDataURL('image/webp', .91).split(',')[1]]
}
