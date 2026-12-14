import * as T from 'three'
import {
  RoundedBoxGeometry
} from 'three/addons/geometries/RoundedBoxGeometry.js'
export const pi = Math.PI,
  V = (...a) => new T.Vector3(...a),
  clamp = (t) => Math.max(0, Math.min(1, t)),
  s = (t) => clamp(t) ** 2 * (3 - 2 * clamp(t)),
  mix = (a, b, t) => a + (b - a) * t
export const gold = '#ffc263',
  pink = '#e8265a',
  wine = '#8e1639',
  cream = '#fff4de',
  navy = '#193656',
  ink = '#2A1D17',
  white = '#fffafa',
  leaf = '#128374'
export function put(p, m, x = 0, y = 0, z = 0) {
  p.add(m)
  m.position.set(x, y, z)
  return m
}
export function group(p, ...a) {
  return put(p, new T.Group(), ...a)
}
const mats = new Map(),
  geos = new Map()

function geo(key, build) {
  if (!geos.has(key)) geos.set(key, build())
  return geos.get(key)
}
export function mat(c) {
  if (c.isMaterial) return c
  if (!mats.has(c))
    mats.set(
      c,
      new T.MeshPhongMaterial({
        color: c,
        shininess: c == gold ? 42 : 19,
        specular: c == gold ? 0xffcb80 : 0x151112,
      }),
    )
  return mats.get(c)
}
export function mesh(p, g, c, ...a) {
  const m = put(p, new T.Mesh(g, mat(c)), ...a)
  m.castShadow = m.receiveShadow = true
  return m
}
export function ball(p, c, x, y, z, w, h = w, d = w, n = 20) {
  let m = mesh(
    p,
    geo('s' + n, () => new T.SphereGeometry(1, n, n * 0.67)),
    c,
    x,
    y,
    z,
  )
  m.scale.set(w, h, d)
  return m
}
export function box(p, c, x, y, z, w, h, d, r = 0.01) {
  return mesh(
    p,
    geo([w, h, d, r].join('/'), () =>
      r ? new RoundedBoxGeometry(w, h, d, 3, r) : new T.BoxGeometry(w, h, d),
    ),
    c,
    x,
    y,
    z,
  )
}
export function cyl(p, c, x, y, z, r, h, b = r, n = 40) {
  return mesh(
    p,
    geo([r, h, b, n, 'c'].join('/'), () => new T.CylinderGeometry(r, b, h, n)),
    c,
    x,
    y,
    z,
  )
}
export function hoop(p, c, x, y, z, r, t, flat = false) {
  let m = mesh(
    p,
    geo('t' + r + ',' + t, () => new T.TorusGeometry(r, t, 10, 52)),
    c,
    x,
    y,
    z,
  )
  if (flat) m.rotation.x = pi / 2
  return m
}
export function line(p, c, pts, r, n = 20) {
  return mesh(p, new T.TubeGeometry(new T.CatmullRomCurve3(pts.map((a) => V(...a))), n, r, 8, false), c)
}
export function link(m, a, b) {
  m.position.copy(a).lerp(b, 0.5)
  m.scale.y = a.distanceTo(b) / 2 + 0.055
  m.quaternion.setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize())
}
export function canvas(w = 512, h = w) {
  let el = document.createElement('canvas')
  el.width = w
  el.height = h
  return el.getContext('2d')
}
export function texture(ctx) {
  let t = new T.CanvasTexture(ctx.canvas)
  t.colorSpace = T.SRGBColorSpace
  return t
}
export function sign(p, txt, x, y, z, w, h, color, base, font = 'Microsoft YaHei') {
  let ctx = canvas(768, 256)
  ctx.fillStyle = base
  ctx.fillRect(0, 0, 768, 256)
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  ctx.fillStyle = color
  ctx.font = '800 ' + Math.min(185, 680 / txt.length) + 'px ' + font
  ctx.fillText(txt, 384, 131)
  return mesh(
    p,
    new T.PlaneGeometry(w, h),
    new T.MeshPhongMaterial({
      map: texture(ctx),
      specular: 0
    }),
    x,
    y,
    z,
  )
}
let shade
export function shadow(p, x, y, z, w, d, opacity = 0.34) {
  if (!shade) {
    let ctx = canvas(128),
      g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64)
    g.addColorStop(0, '#210421')
    g.addColorStop(0.5, '#21042170')
    g.addColorStop(1, '#21042100')
    ctx.fillStyle = g
    ctx.fillRect(0, 0, 128, 128)
    shade = texture(ctx)
  }
  let m = mesh(
    p,
    new T.PlaneGeometry(w * 2, d * 2),
    new T.MeshBasicMaterial({
      map: shade,
      transparent: true,
      opacity,
      depthWrite: false
    }),
    x,
    y,
    z,
  )
  m.rotation.x = -pi / 2
  m.castShadow = m.receiveShadow = false
  return m
}
export function flower(p, x, y, z, r, c = pink) {
  let f = group(p, x, y, z)
  for (let i = 0; i < 6; i++) {
    let a = (i * pi) / 3
    ball(
      f,
      c,
      r * 0.53 * Math.cos(a),
      r * 0.53 * Math.sin(a),
      0,
      r * 0.51,
      r * 0.38,
      r * 0.28,
      10,
    ).rotation.z = a
  }
  ball(f, gold, 0, 0, r * 0.23, r * 0.32, r * 0.32, r * 0.3, 12)
  return f
}
export function bow(p, x, y, z, k, c) {
  let b = group(p, x, y, z)
  b.scale.setScalar(k)
  for (let i of [-1, 1]) {
    ball(b, c, 0.107 * i, 0, 0, 0.109, 0.091, 0.054).rotation.z = 0.17 * i
    ball(b, wine, 0.09 * i, 0.009, 0.047, 0.043, 0.012, 0.009).rotation.z = i * 0.36
  }
  box(b, c, 0, 0, 0.023, 0.103, 0.115, 0.088, 0.033)
}
export function heart(p, c, x, y, z, k) {
  let sh = new T.Shape()
  sh.moveTo(0, 0.35)
  sh.bezierCurveTo(-0.48, 1.16, -1.53, 0.23, 0, -0.86)
  sh.bezierCurveTo(1.53, 0.23, 0.48, 1.16, 0, 0.35)
  let m = mesh(
    p,
    new T.ExtrudeGeometry(sh, {
      depth: 0.14,
      bevelThickness: 0.075,
      bevelSize: 0.065,
      bevelSegments: 4
    }),
    c,
    x,
    y,
    z,
  )
  m.scale.setScalar(k)
  return m
}
export function plate(p, x, y, z, r) {
  let g = group(p, x, y, z)
  shadow(g, 0, 0.004, 0, r * 1.25, r * 1.25, 0.57)
  cyl(g, cream, 0, 0.04, 0, r, 0.064, r * 0.8, 60)
  hoop(g, cream, 0, 0.064, 0, r * 0.966, 0.024, true)
  hoop(g, gold, 0, 0.086, 0, r * 0.98, 0.009, true)
  hoop(g, gold, 0, 0.074, 0, r * 0.78, 0.006, true)
  for (let i = 0; i < 12; i++) {
    let a = (i * pi) / 6
    ball(
      g,
      pink,
      Math.sin(a) * r * 0.87,
      0.072,
      Math.cos(a) * r * 0.87,
      r * 0.025,
      0.005,
      r * 0.05,
      10,
    ).rotation.y = a
  }
  return g
}
