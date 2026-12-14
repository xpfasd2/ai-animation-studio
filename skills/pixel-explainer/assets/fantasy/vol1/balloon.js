import * as T from 'three'
import {
  RoundedBoxGeometry
} from 'three/addons/geometries/RoundedBoxGeometry.js'

const tau = 2 * Math.PI,
  V = (...a) => new T.Vector3(...a),
  {
    sin,
    cos,
    pow,
    abs
  } = Math
const styles = [
  ['#242074', '#9845c6', '#ffc967', '#24132e', '#493682', '#51d5f7', 16],
  ['#b81916', '#fff3d8', '#d9a153', '#241d23', '#56372c', '#b81710', 14],
  ['#07c4de', '#88ffe7', '#d9ebff', '#1a416a', '#258da0', '#fa89f9', 12],
  ['#f33e9f', '#181578', '#ffb7af', '#220f42', '#2c4f93', '#4cfff9', 18],
  ['#ff2624', '#134ad4', '#ffdc17', '#191526', '#fff3da', '#ff999c', 8]
]

function texture(ctx) {
  const m = new T.CanvasTexture(ctx.canvas)
  m.colorSpace = T.SRGBColorSpace;
  m.wrapS = m.wrapT = T.RepeatWrapping;
  m.anisotropy = 4
  return m
}

function paper(w, h) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h
  return c.getContext('2d')
}

function paint(style) {
  const [a, b, trim, L, W, accent, N] = styles[style - 1], c = paper(2048, 1536)
  let seed = 89
  const rand = () => ((seed = Math.imul(1664525, seed) + 1013904223 >>> 0) / 4294967296)

  function bg(...colors) {
    const g = c.createLinearGradient(0, 0, 0, 1536)
    colors.forEach((x, i) => g.addColorStop(i / (colors.length - 1), x))
    c.fillStyle = g;
    c.fillRect(0, 0, 2048, 1536)
  }

  function dot(x, y, r, color) {
    c.beginPath();
    c.arc(x, y, r, 0, tau);
    c.fillStyle = color;
    c.fill()
  }
  if (style === 1) {
    bg('#160b40', '#131849', '#26236e', '#462389', '#140d39')
    for (let i = 0; i < 520; i++) {
      let x = rand() * 2048,
        y = 677 + 196 * sin(x * tau / 2048) + 390 * (rand() - .5),
        r = rand() * 150 + 43
      let g = c.createRadialGradient(x, y, .01, x, y, r)
      g.addColorStop(0, ['#ff52fa24', '#593afc29', '#26bcff18'][i % 3]);
      g.addColorStop(1, '#3923fc00')
      dot(x, y, r, g)
    }
    for (let j = 0; j < 1700; j++) {
      let x = rand() * 2048,
        y = rand() * 1536,
        r = .4 + rand() * 2
      dot(x, y, r, '#fffcde')
      if (j % 31 === 0) {
        c.fillStyle = trim;
        c.beginPath()
        for (let k = 0; k < 8; k++) {
          let d = k % 2 ? 4 : r * 11 + 11
          c.lineTo(x + d * sin(tau * k / 8), y + d * cos(tau * k / 8))
        }
        c.fill()
      }
    }
  } else if (style === 2) {
    bg('#d4bf9e', '#fffae7', '#fff6d8', '#f8ebca', '#241c23')
    for (let x of [0, 1024, 2048]) dot(x, 510, 221, '#db281c')
    for (let layer = 0; layer < 5; layer++) {
      let q = ['#887f73', '#615e56', '#444446', '#282c2c', '#171618'][layer]
      for (let x = 0; x < 2048; x++) {
        const y = 692 + layer * 143 + 138 * sin(tau * x / 1024 + layer * 3) + 41 * cos(tau * x / 341 - 3 *
          layer) + 17 * sin(x * .055 + layer) + 13 * rand()
        let g = c.createLinearGradient(0, y, 0, y + 230);
        g.addColorStop(0, q);
        g.addColorStop(1, '#f8ecc7')
        c.fillStyle = g;
        c.fillRect(x, y, 1, 240)
        if (rand() < .081)
          for (let k = 0; k < 7; k++) {
            c.fillStyle = q;
            c.fillRect(x - k * .46, y - 32 + 5 * k, k * .99 + 1, 6)
          }
      }
    }
    c.strokeStyle = L;
    c.lineWidth = 4
    for (let i = 0; i < 20; i++) {
      let x = rand() * 2048,
        y = 282 + rand() * 210
      c.beginPath();
      c.moveTo(x - 17, y - 10);
      c.lineTo(x, y);
      c.lineTo(x + 17, y - 8);
      c.stroke()
    }
    for (let j = 0; j < 98000; j++) dot(rand() * 2048, rand() * 1536, rand() * 2, '#3d251411')
  } else if (style === 3) {
    bg('#dbfffa', '#59d5fe', '#b286fb', '#ffd1fe', '#37f8e6', '#097eec', '#fc9cfa')
    for (let j = 0; j < 6; j++)
      for (let k = 0; k < 7; k++) {
        let x = k * 2048 / 6,
          y = j * 256
        c.fillStyle = (j + k) % 2 ? '#fffdfd58' : '#124bc042'
        c.beginPath();
        c.moveTo(x, y);
        c.lineTo(x + 171, y + 256);
        c.lineTo(x + 341, y);
        c.fill()
      }
  } else if (style === 4) {
    bg('#ffb2e4', '#e442ab', '#8133b9', '#232c9d', '#061242', '#2dfafb')
    for (let i = 0; i < 900; i++) {
      let x = rand() * 2048,
        y = rand() * 1536,
        r = rand() ** 3 * 13 + 1
      dot(x, y, r, i % 3 ? '#ffb6f693' : '#92f6ffcc')
    }
  } else {
    bg('#ffcd23', '#ffcd23')
    for (let j = 0; j < 12; j++)
      for (let k = 0; k < 16; k++) {
        c.fillStyle = (j < 3 || j > 8 || k > 9) ? ((j + k) % 2 ? '#101019' : '#fff8ee') :
          (k > 5 ? b : k < 3 ? a : trim)
        c.fillRect(k * 128, j * 128, 128, 128)
        if (j > 2 && j < 9 && k < 10 && k % 2 === 0) dot(k * 128 + 64, j * 128 + 64, 32, '#171526')
      }
  }
  return texture(c)
}
// Indexed surfaces with the first parameter running around the axis.
function surface(n, m, f) {
  const geo = new T.BufferGeometry(),
    p = [],
    uv = [],
    ix = []
  for (let j = 0; j <= m; j++)
    for (let i = 0; i <= n; i++) {
      const u = i / n,
        v = j / m
      p.push(...f(u, v));
      uv.push(u, v)
      if (j < m && i < n) {
        let k = j * (n + 1) + i;
        ix.push(k, k + 1, k + n + 1, k + 1, k + n + 2, k + n + 1)
      }
    }
  geo.setAttribute('position', new T.Float32BufferAttribute(p, 3));
  geo.setAttribute('uv', new T.Float32BufferAttribute(uv, 2))
  geo.setIndex(ix);
  geo.computeVertexNormals()
  return geo
}
// Bake the fixed assembly into material batches, retaining indexed vertices.
function batch(parts, parent) {
  for (const [m, items] of parts) {
    let n = 0,
      k = 0
    for (let [g] of items) {
      n += g.attributes.position.count;
      k += g.index?.count ?? g.attributes.position.count
    }
    const p = new Float32Array(3 * n),
      norm = new Float32Array(3 * n),
      col = new Float32Array(3 * n),
      idx = new Uint32Array(k)
    let q = 0,
      e = 0
    for (let [geom, c, object] of items) {
      object.updateMatrix();
      geom.applyMatrix4(object.matrix)
      const a = geom.attributes.position.count
      p.set(geom.attributes.position.array, q * 3);
      norm.set(geom.attributes.normal.array, q * 3)
      for (let j = 0; j < a; j++) {
        c.toArray(col, (q + j) * 3)
      }
      const start = e
      if (geom.index)
        for (let j of geom.index.array) idx[e++] = j + q
      else
        for (let j = 0; j < a; j++) idx[e++] = q + j
      if (object.matrix.determinant() < 0)
        for (let j = start; j < e; j += 3) {
          const tmp = idx[j];
          idx[j] = idx[j + 1];
          idx[j + 1] = tmp
        }
      q += a
    }
    const g = new T.BufferGeometry()
    for (let [key, b] of [
        ['position', p],
        ['normal', norm],
        ['color', col]
      ]) g.setAttribute(key, new T.BufferAttribute(b, 3))
    g.setIndex(new T.BufferAttribute(idx, 1))
    let mesh = new T.Mesh(g, m);
    mesh.castShadow = mesh.receiveShadow = true;
    parent.add(mesh)
  }
}

export function balloon(g, style = 1) {
  const [a, b, trim, L, W, accent, N] = styles[style - 1]
  const parts = new Map(),
    root = new T.Group();
  g.add(root)
  const mat = (metalness, roughness, options = {}) => new T.MeshStandardMaterial({
    metalness,
    roughness,
    vertexColors: true,
    ...options
  })
  const iron = mat(.74, .27),
    clay = mat(.02, .77),
    burn = mat(.06, .27, {
      emissive: 0xff9e39,
      emissiveIntensity: 2.9
    }),
    brass = mat(.54, .36)
  const copper = trim,
    dark = '#262327',
    rope = style === 2 ? L : trim

  function add(geo, c, x = 0, y = 0, z = 0, m = clay) {
    let o = new T.Object3D();
    o.position.set(x, y, z)
    if (!parts.has(m)) parts.set(m, [])
    parts.get(m).push([geo, new T.Color(c), o])
    return o
  }
  const cube = (c, x, y, z, w, h, d, m = clay, r = 0) => add(r ? new RoundedBoxGeometry(w, h, d, 1, r) : new T
    .BoxGeometry(w, h, d), c, x, y, z, m)
  const ball = (c, x, y, z, r, m = clay) => add(new T.SphereGeometry(r, 10, 7), c, x, y, z, m)
  const tube = (c, path, r, m = clay, n = 14) => add(new T.TubeGeometry(new T.CatmullRomCurve3(path.map(p =>
    V(...p))), n, r, 7), c, 0, 0, 0, m)
  const bar = (c, P, Q, r, m = clay, k = 10) => {
    let v = V(...P),
      w = V(...Q),
      t = v.clone().lerp(w, .5)
    let o = add(new T.CylinderGeometry(r, r, v.distanceTo(w), k), c, ...t, m)
    o.quaternion.setFromUnitVectors(V(0, 1, 0), w.sub(v).normalize())
    return o
  }
  const ring = (c, x, y, z, r, t, m = brass, flat = false, n = 36) => {
    let o = add(new T.TorusGeometry(r, t, 7, n), c, x, y, z, m)
    if (flat) o.rotation.x = Math.PI / 2
    return o
  }
  const fixed = (geo, material) => {
    let o = new T.Mesh(geo, material);
    root.add(o);
    o.castShadow = o.receiveShadow = true;
    return o
  }
  const profiles = [
    [.92, 1.32, 2.56, 4.23, 5.25, 5.22, 4.35, 2.98, .18],
    [.92, 2.2, 3.92, 4.26, 4.33, 4.26, 3.96, 3.14, .18],
    [.92, 1.92, 2.97, 4.08, 5.14, 5.55, 4.86, 2.86, .18],
    [.92, 1.11, 1.7, 4.95, 5.31, 5.24, 4.52, 3.22, .18],
    [.92, 1.64, 3.78, 4.12, 4.18, 4.38, 4.12, 3.89, .18],
  ]
  const profile = new T.CatmullRomCurve3(profiles[style - 1].map((r, k) => V(r, 5.45 + 1.628 * k, 0)))
  const shell = (u, v) => {
    let ang = tau * u,
      p = profile.getPoint(v),
      r = p.x
    if (style === 5) r /= pow(pow(abs(cos(ang)), 6) + pow(abs(sin(ang)), 6), 1 / 6)
    if (style === 4) r *= 1 + .052 * cos(ang * N) * sin(v * Math.PI)
    return [sin(ang) * r, p.y, cos(ang) * r]
  }
  const atlas = paint(style);
  atlas.repeat.x = 2
  const lit = style !== 2 && style !== 5
  const skin = new T.MeshStandardMaterial({
    map: atlas,
    emissiveMap: atlas,
    emissive: 0xffffff,
    emissiveIntensity: lit ? .47 : .08,
    side: T.DoubleSide,
    roughness: style === 3 ? .16 : .67,
    metalness: style === 3 ? .28 : .08,
    flatShading: style === 3
  })
  fixed(surface(style === 3 ? 12 : N * 11, style === 3 ? 8 : 80, shell), skin)
  for (let i = 0; i < N; i++) {
    const u = i / N
    if (style === 1 || style === 3)
      tube(style === 1 ? W : trim, Array.from({
        length: 9
      }, (_, j) => shell(u, j / 8)), style === 3 ? .027 : .013, brass, 38)
    if (i % 2 === 0) {
      const target = shell(u, .137)
      bar(rope, [.86 * sin(u * tau), 5.41, .86 * cos(u * tau)], target, .021)
      ball(trim, ...target, .067, brass)
    }
  }
  batch(parts, root);
  parts.clear()
  const mobile = new T.Group(),
    animate = []
  root.add(mobile)
  const glow = mat(.19, .17, {
    emissive: [0xffab23, 0xff2505, 0x47ffee, 0xff1e84, 0xffb100][style - 1],
    emissiveIntensity: 1
  })
  const jewel = mat(.31, .19, {
    emissive: [0x6459d9, 0xe91502, 0x10d7fb, 0x6531ea, 0x321baa][style - 1],
    emissiveIntensity: .24
  })
  const satellite = (c, x, y, z, r, h, m = glow) => {
    let o = add(new T.OctahedronGeometry(1), c, x, y, z, m)
    o.scale.set(r, h, r);
    return o
  }
  mobile.position.y = 12.57
  if (style === 1) {
    for (let j = 0; j < 3; j++) {
      let o = ring(j === 2 ? accent : trim, 0, 0, 0, 5.93 + j * .44, .049 + j * .009, j === 1 ? glow : brass,
        true, 100)
      o.rotation.y = [-.36, -.36, .51][j]
      for (let k = 0; k < 8; k++) {
        let p = V(cos(k * tau / 8), sin(k * tau / 8), 0).multiplyScalar(5.93 + j * .44).applyQuaternion(o
          .quaternion)
        ball(k % 2 ? a : trim, ...p, k % 2 ? .142 : .22, k % 2 ? jewel : glow)
      }
    }
    animate.push(t => mobile.rotation.y = .19 * sin(t * .7))
  } else if (style === 2) {
    for (let j of [0, 3, 4]) {
      let y = 16.25 - j * 2.04,
        r = 5.34 - j * .17
      ring(L, 0, y - 12.57, 0, r, .098, iron, true, 84)
      ring(a, 0, y - 12.72, 0, r, .052, glow, true, 84)
      for (let k = 0; k < 14; k++) {
        let q = tau * k / 14
        bar(L, [sin(q) * (r - 1.8), y - 12.85, cos(q) * (r - 1.8)], [sin(q) * r, y - 12.57, cos(q) * r], .048)
      }
    }
    animate.push(t => mobile.rotation.y = .055 * t)
  } else if (style === 3) {
    for (let k = 0; k < 12; k++) {
      let q = tau * k / 12,
        x = 5.23 * sin(q),
        z = 5.23 * cos(q)
      const H = k % 2 ? 2.92 : 2.19
      let j = satellite(k % 2 ? accent : b, x, -1, z, .95, H, jewel)
      j.rotation.order = 'YXZ';
      j.rotation.y = q;
      j.rotation.x = .48
      satellite(trim, x, -H - 1.32, z, .22, .73, glow)
    }
    animate.push(t => {
      mobile.rotation.y = t * .16;
      mobile.position.y = 12.57 + .38 * sin(t * 1.5)
    })
  } else if (style === 4) {
    for (let k = 0; k < 24; k++) {
      let q = tau * k / 24,
        h = 3.14 + 2.09 * (.5 + .5 * sin(k * 17))
      const chain = []
      for (let j = 0; j <= 18; j++) {
        let r = 5.69 + .27 * sin(j * .36 + k) - .05 * j
        chain.push([r * sin(q + .031 * j), -1.28 - h * j / 18, r * cos(q + .031 * j)])
      }
      tube(k % 3 ? accent : a, chain, k % 3 ? .058 : .139, k % 3 ? jewel : glow, 24)
      ball(b, ...chain[18], .146, glow)
      ball(a, ...chain[0], .345, glow)
    }
    animate.push(t => {
      mobile.rotation.y = .38 * sin(t * .84);
      mobile.scale.y = 1 + .082 * cos(t * 1.92)
    })
  } else {
    for (let i of [-1, 1]) {
      ring(i === 1 ? a : b, i * 4.36, 1.92, 0, 1.87, .53, clay, false, 54)
      cube(i === 1 ? b : trim, i * 4.44, -1.51, .08, 2.78, 2.78, 2.78, clay, .08).rotation.set(.04, .52, .69)
      ball(i === 1 ? trim : a, i * 5.09, -3.42, .37, .86)
    }
    animate.push(t => {
      mobile.rotation.z = .18 * sin(.81 * t);
      mobile.rotation.y = .17 * cos(t)
    })
  }
  batch(parts, mobile);
  parts.clear()
  if (style === 1) {
    const shape = new T.Shape()
    shape.absarc(0, 0, 1.91, .99, 5.29, false)
    shape.bezierCurveTo(-1.29, -1.52, -1.36, 1.64, 1.047, 1.597)
    add(new T.ExtrudeGeometry(shape, {
      depth: .22,
      bevelSize: .075,
      bevelThickness: .08,
      bevelSegments: 3,
      curveSegments: 38
    }), trim, 0, 13.51, 5.5, glow)
    satellite(trim, .9, 13.57, 5.74, .51, 1, glow)
  } else if (style === 2) {
    for (let k = 0; k < 12; k++) {
      const q = tau * (k + .5) / 12,
        x = 4.48 * sin(q),
        z = 4.48 * cos(q)
      bar(L, [x, 8.19, z], [x, 6.82, z], .029)
      ball(a, x, 6.76, z, .437, glow).scale.y = 1.44
      for (let s of [-1, 1]) bar(L, [x, 6.76 + s * .51, z], [x, 6.76 + s * .645, z], .215)
      bar(a, [x, 6.22, z], [x, 5.49, z], .062)
    }
    for (let y of [16.89, 17.27, 17.56]) ring(L, 0, y, 0, 3.66 - (y - 16.89) * 1.45, .16, iron, true, 68)
  } else if (style === 4) {
    for (let j = 0; j < 3; j++) ring(j % 2 ? accent : a, 0, 11.09 + .21 * j, 0, 5.62 + .061 * j, .14, j % 2 ?
      jewel : glow, true, 88)
  } else if (style === 5) {
    ring(trim, 0, 12.73, 4.24, 2.23, .49, clay, false, 72)
    ball(b, 0, 12.72, 4.65, 1.35);
    ball(L, .35, 12.95, 5.68, .79);
    ball('#ffffff', .69, 13.21, 6.34, .19)
  }

  bar(L, [0, 18.43, 0], [0, 18.51, 0], .4, clay, 32)
  for (let y of [5.44, 5.58]) ring(trim, 0, y, 0, .91, .046, iron, true, 64)
  for (let j = 0; j < 12; j++) {
    let u = j / 12,
      x = .87 * sin(tau * u),
      z = .87 * cos(tau * u)
    bar(dark, [x, 5.34, z], [x, 5.61, z], .04, iron)
  }
  // Rectangular wicker shell. Every rail and willow course shares the
  // same rounded corners. The warp and weft cross on alternating sides.
  const X = 1.215,
    Z = .855,
    R = .145,
    A = X - R,
    B = Z - R,
    arc = R * Math.PI / 2
  const len = 4 * (A + B + arc),
    stakes = 80,
    rows = 24
  const corner = [
    [A, B, 0, B],
    [A, -B, 1, A],
    [-A, -B, 2, B],
    [-A, B, 3, A]
  ]

  function rim(u, y, d = 0) {
    let h = (len * u + A + len) % len,
      s = .932 + .068 * Math.min(1, y)
    for (let [cx, cz, j, W] of corner) {
      let turn = (j + 1) * Math.PI / 2,
        q = Math.min(turn, j * Math.PI / 2 + h / R)
      let D = h - arc
      if (D <= 0) return [cx * s + sin(q) * (R * s + d), y, cz * s + cos(q) * (R * s + d)]
      if (D < 2 * W || j === 3) return [(cx + D * cos(q)) * s + sin(q) * (R * s + d), y, (cz - D * sin(q)) *
        s + cos(q) * (R * s + d)
      ]
      h -= arc + 2 * W
    }
  }
  const rail = (c, y, r, d = 0, m = clay) => add(surface(144, 12, (u, v) => rim(u, y + sin(tau * v) * r, d +
    r * cos(tau * v))), c, 0, 0, 0, m)
  add(surface(144, 3, (u, v) => rim(u, .035 + v * .91, -.016)), L)
  add(surface(144, 3, (u, v) => rim(1 - u, .035 + v * .91, -.05)), W)
  for (let j = 0; j < rows; j++) {
    let h = .084 + j * .036
    let color = new T.Color(W).multiplyScalar(.72 + .21 * cos(j * 7) + .25 * (j % 3))
    add(surface(stakes * 3, 5, (u, v) => {
      let phi = (v - .5) * Math.PI
      return rim(u, h + .019 * sin(phi), .018 * cos(phi) + .011 * cos(u * stakes * Math.PI + j * Math
        .PI))
    }), color)
  }
  for (let i = 0; i < stakes; i++) {
    let u = i / stakes
    add(surface(5, rows * 2, (v, t) => {
      let q = (v - .5) * Math.PI
      return rim(u + .00145 * sin(q), .084 + .036 * (rows - 1) * t, .002 + .01 * cos(q) - .011 * cos(
        Math.PI * (i + t * (rows - 1))))
    }), i % 2 ? rope : W)
  }
  cube(L, 0, -.066, 0, 2.35, .14, 1.71, clay, .066)
  for (let i = -5; i <= 5; i++) cube(W, i * .198, -.014, 0, .193, .021, 1.44, clay, .004)
  rail(L, .054, .071)
  rail(trim, .118, .012, .029, brass)
  rail(L, .968, .069)
  rail(copper, .898, .014, .013, brass)
  for (let j = 0; j < 2; j++) add(surface(1080, 6, (u, v) => {
    let ang = u * tau * 115 + j * Math.PI,
      phi = tau * v
    return rim(u, .946 + .017 * sin(ang) + .012 * sin(phi), .062 + .015 * cos(ang) + .012 * cos(phi))
  }), j ? rope : W)
  // Buckled leather straps over the corners, saddle stitching and rivets.
  function strap(x, z, front = true) {
    let f = front ? 1 : 0,
      q = 1 - f
    for (let [offset, width, c] of [
        [.041, .127, L],
        [.047, .091, style === 2 ? dark : W]
      ]) {
      let o = cube(c, x * .966 + q * Math.sign(x) * offset, .52, z * .966 + f * Math.sign(z) * offset,
        f ? width : .024, .936, f ? .024 : width, clay, .006)
      o.rotation.x = f * Math.sign(z) * .058;
      o.rotation.z = -q * Math.sign(x) * .084
    }
    for (let y of [.164, .693, .836, .98]) {
      let factor = .932 + .068 * y
      ball(trim, x * factor + q * Math.sign(x) * .065, y, z * factor + f * Math.sign(z) * .063, .027, brass)
    }
    if (front && z > 0) {
      for (let i of [-1, 1]) {
        cube(trim, x * .965 + .066 * i, .59, .907, .017, .114, .018, brass, .004)
        cube(trim, x * .965, .59 + .056 * i, .907, .14, .017, .018, brass, .004)
      }
      cube(trim, x * .965, .59, .915, .012, .105, .012, brass)
    }
  }
  for (let i of [-1, 1])
    for (let j of [-1, 1]) {
      strap(i * .62, j * Z);
      strap(i * X, j * .47, false)
    }
  // Soft ballast bags with radial pinches at the gathered neck.
  function ballast(x, z, scale) {
    const pick = (u, t) => {
      let th = u * tau,
        bulge = .062 + .139 * pow(Math.max(0, sin(t * Math.PI)), .5) * (1.31 - .68 * t)
      let r = scale * bulge * (1 + .043 * cos(th * 7 + t * 4) + t ** 4 * .18 * cos(th * 14))
      return [x + r * sin(th), .218 + .466 * t, z + .73 * r * cos(th) + .022 * sin(t * Math.PI)]
    }
    add(surface(40, 18, pick), style === 3 ? accent : a)
    let knot = V(x, .69, z)
    ball(W, x, .226, z, .072).scale.y = .26
    add(new T.CylinderGeometry(.09, .045, .10, 17), L, x, .733, z)
    for (let k = 0; k < 3; k++) ring(rope, x, .677 + .016 * k, z, .062, .012, clay, true, 16)
    let hanger = abs(x) > 1.2 ? [Math.sign(x) * 1.216, 1.02, z] : [x, .992, .86]
    tube(rope, [
      [x - .028, .71, z], hanger, [x + .03, .71, z]
    ], .015)
  }
  for (let i of [-1, 1]) {
    ballast(i * .89, .982, 1.03)
    if (style !== 3 && style !== 4) ballast(i * 1.345, .03, 1.08)
  }
  // Navigation emblem with individually bevelled compass indices.
  function badge(x, y, z, r, c) {
    bar(L, [x, y, z - .055], [x, y, z + .015], r * 1.1, clay, 50)
    bar(c, [x, y, z + .014], [x, y, z + .03], r, clay, 50)
    ring(trim, x, y, z + .041, r, .022, brass, false, 52)
    ring(trim, x, y, z + .044, r * .83, .008)
    for (let j = 0; j < 20; j++) {
      let angle = j * tau / 20
      let X = x + sin(angle) * r * .904,
        Y = y + cos(angle) * r * .904
      if (j % 5 === 0) ball(trim, X, Y, z + .055, r * .055, brass)
      else cube(trim, X, Y, z + .052, .008, .017, .012, brass).rotation.z = -angle
    }
    if (style === 3) {
      cube(b, x, y, z + .055, r * 1.34, r * .44, .026)
      cube(b, x, y, z + .056, r * .44, r * 1.34, .026)
    } else if (style === 5) {
      bar(trim, [x, y + r * .44, z + .049], [x, y - r * .58, z + .049], r * .085)
      ring(trim, x, y + r * .5, z + .052, r * .17, r * .055, clay)
      tube(trim, [
        [x - .56 * r, y - .18 * r, z + .054],
        [x, y - .59 * r, z + .054],
        [x + .56 * r, y - .18 * r, z + .054]
      ], r * .068)
      cube(trim, x, y + r * .12, z + .061, r * .68, r * .115, .016)
    } else {
      for (let j = 0; j < 8; j++) {
        let angle = j * tau / 8 + .22,
          H = (j % 2 ? .49 : .79) * r
        let k = add(new T.ConeGeometry(r * .136, H, 4), j % 2 ? copper : trim, x + sin(angle) * H * .5, y +
          cos(angle) * H * .5, z + .064, brass)
        k.rotation.z = -angle
      }
    }
    ball(trim, x, y, z + .073, .04, brass)
  }
  badge(0, .51, .926, .237, style === 1 ? accent : style === 2 ? L : style >= 4 ? b : a)
  // Four splayed stanchions leave the passenger's line of sight clear.
  for (let i of [-1, 1])
    for (let j of [-1, 1]) {
      let x = i * 1.142,
        z = j * .754
      let lo = [x, .971, z],
        hi = [i * .966, 2.715, j * .624]
      bar(L, lo, hi, .046, clay, 14)
      bar(trim, lo, [i * 1.11, 1.28, j * .73], .059, brass, 14)
      for (let u of [.02, .15, .27, .67, .87, .97]) {
        let P = V(...lo).lerp(V(...hi), u)
        ring(copper, ...P, .052, .011, brass, true, 16)
      }
      ball(copper, ...hi, .087, brass)
      ring(trim, x, 1.09, z, .111, .021)
      for (let k of [-1, 1]) {
        let ang = Math.atan2(i, j) + .39 * k
        let dest = shell((ang + tau) / tau, .137)
        let mid = V(...hi).lerp(V(...dest), .61)
        mid.x += i * .18;
        mid.z += j * .12
        tube(rope, [hi, mid.toArray(), dest], .021, clay, 10)
      }
      bar(dark, hi, [i * .678, 5.42, j * .56], .021, iron)
      if (i === 1) bar(copper, hi, [i * -.966, 2.715, j * .624], .041, iron)
      if (j === 1) bar(trim, hi, [i * .966, 2.715, -j * .624], .039, iron)
    }
  // Twin burner guards, fuel hoses, coils, nozzles and inner blue jets.
  let jets = []
  for (let i of [-1, 1]) {
    let x = .369 * i
    bar(dark, [x, 2.73, 0], [x, 2.73, .624], .037, iron)
    bar(dark, [x, 2.73, 0], [x, 2.73, -.624], .037, iron)
    tube(L, [
      [i * 1.13, 1.09, -.75],
      [i * 1.05, 2.43, -.68],
      [i * .76, 2.62, -.44],
      [x, 2.59, 0],
      [x, 2.76, 0]
    ], .028)
    bar(dark, [x, 2.63, 0], [x, 2.96, 0], .192, iron, 28)
    for (let j = 0; j < 7; j++) ring(copper, x, 2.81 + j * .059, 0, .224, .025, brass, true, 28)
    for (let j = 0; j < 6; j++) {
      let X = x + .25 * sin(j * tau / 6),
        Z = .25 * cos(j * tau / 6)
      bar(trim, [X, 2.755, Z], [X, 3.21, Z], .017, iron)
    }
    for (let y of [2.766, 3.21]) ring(trim, x, y, 0, .247, .032, brass, true, 32)
    bar('#fff5bf', [x, 2.91, 0], [x, 3.12, 0], .178, burn, 24)
    for (let j = 0; j < 3; j++) {
      let flame = surface(18, 12, (u, v) => {
        let r = (.138 - .024 * j) * pow(1 - v, .71) * (.93 + .2 * sin(Math.PI * v * 3))
        return [r * sin(u * tau) + .035 * sin(6 * v), v * (1.09 - .32 * j), r * cos(u * tau)]
      })
      let f = fixed(flame, new T.MeshBasicMaterial({
        color: ['#ff942d', '#ffdf68', '#94e8ff'][j],
        transparent: true,
        opacity: [.64, .79, .97][j],
        depthWrite: false,
        blending: T.NormalBlending
      }))
      f.position.set(x, 3.012, 0);
      f.castShadow = f.receiveShadow = false
      jets.push(f)
    }
  }

  function lantern(x, y, z, size) {
    const h = size
    bar(dark, [x, y - h * .57, z], [x, y - h * .46, z], h * .36, iron, 16)
    bar('#fff1b9', [x, y - h * .46, z], [x, y + h * .33, z], .28 * h, burn, 16)
    for (let u = 0; u < 6; u++) {
      let X = x + h * .302 * sin(tau * u / 6),
        Z = z + h * .302 * cos(tau * u / 6)
      bar(copper, [X, y - h * .49, Z], [X, y + h * .34, Z], h * .028, brass, 7)
    }
    add(new T.CylinderGeometry(h * .11, h * .389, h * .22, 16), copper, x, y + h * .434, z, brass)
    ring(trim, x, y + h * .62, z, h * .14, h * .023)
    ring(trim, x, y - h * .44, z, h * .316, h * .033, brass, true)
  }
  if (style === 1 || style === 2 || style === 4) {
    for (let i of [-1, 1]) {
      let x = i * 1.292
      bar(trim, [i * 1.12, 1.61, .711], [x, 1.61, .88], .019, brass)
      lantern(x, 1.61 - .72 * (style === 2 ? .443 : .34), .88, style === 2 ? .443 : .34)
      if (style === 2) {
        let warm = new T.PointLight('#ff9f47', .48, 1.78, 2)
        warm.position.set(x, 1.28, 1.04);
        root.add(warm)
      }
    }
  }
  for (let i of [-1, 1]) {
    const x = i * 1.26
    if (style === 1) {
      ring(trim, x, 1.48, .88, .273, .023, glow)
      for (let k = 0; k < 6; k++) satellite(trim, i * (.27 + .14 * k), .11, .946, .043, .138, glow)
    } else if (style === 2) {
      let X = i * 1.293
      ball(a, X, 1.285, .88, .228, glow).scale.y = 1.23
      for (let k = -3; k <= 3; k++) ring(L, X, 1.285 + .076 * k, .88, .229 * Math.sqrt(1 - .07 * k * k), .008,
        clay, true)
      bar(a, [X, 1.07, .88], [X, .823, .88], .029)
      for (let k = 0; k < 6; k++) bar(a, [i * (.216 + k * .169), .17, .883], [i * (.216 + k * .169), -.29 +
        .024 * k, .883
      ], .031)
    } else if (style === 3) {
      for (let k = 0; k < 5; k++) {
        let z = (k - 2) * .31
        satellite(k % 2 ? accent : b, x, .682, z, .184, .784 - .129 * abs(k - 2), jewel).rotation.z = -.29 * i
        satellite(trim, x, .10, z, .064, .26, glow)
      }
    } else if (style === 4) {
      for (let k = 0; k < 7; k++) {
        let X = i * (.22 + k * .15)
        tube(k % 2 ? accent : a, [
          [X, .24, .9],
          [X + .09, -.03, .982],
          [X - .07, -.30, .97],
          [X, -.42 + .13 * sin(k * 1.38), .96]
        ], .027, k % 2 ? jewel : glow)
        ball(trim, X, .904, .93, .055, glow)
      }
    } else {
      for (let k = 0; k < 10; k++) cube(k % 2 ? L : '#ffffff', i * (.058 + k * .116), .184, .874, .119, .149,
        .023)
      cube(i === 1 ? a : b, x, .74, .47, .48, .48, .48, clay, .022).rotation.z = .54
      ball(trim, x, .91, -.26, .27)
    }
  }
  if (style === 3) satellite(accent, 0, .51, 1.02, .129, .198, jewel)
  if (style === 2) ball(a, 0, .51, 1.05, .145, glow)
  if (style === 5) {
    ball('#fff5e7', 0, .51, 1.05, .168);
    ball(L, .04, .51, 1.186, .084)
  }

  batch(parts, root);
  parts.clear()
  // One pennant beside the pilot, plus a second one for the handmade rig.
  const flags = []

  function pennant(i) {
    let geom = surface(22, 5, (u, v) => [u, v, 0])
    let ink = paper(512, 160)
    ink.fillStyle = style === 2 ? b : a;
    ink.fillRect(0, 0, 512, 160)
    ink.strokeStyle = trim;
    ink.lineWidth = 12;
    ink.strokeRect(9, 9, 494, 142)
    ink.fillStyle = trim
    if (style === 2) {
      ink.fillStyle = a;
      ink.beginPath();
      ink.arc(112, 80, 51, 0, tau);
      ink.fill()
    } else {
      ink.beginPath()
      for (let j = 0; j < 16; j++) {
        let r = j % 2 ? 17 : j % 4 ? 42 : 62
        ink.lineTo(115 + r * sin(tau * j / 16), 80 + r * cos(tau * j / 16))
      }
      ink.fill()
    }
    for (let j = 0; j < 3; j++) {
      ink.fillStyle = j % 2 ? b : trim;
      ink.fillRect(245 + j * 69, 14, 35, 132)
    }
    let f = fixed(geom, new T.MeshStandardMaterial({
      map: texture(ink),
      side: T.DoubleSide,
      roughness: .88
    }))
    flags.push([i, f.geometry])
  }
  pennant(-1);
  if (style === 3 || style === 5) pennant(1)
  // A lightly loaded control line runs down the rear port stanchion.
  const cord = fixed(surface(6, 20, (u, v) => [-1.14 + .184 * v + .012 * sin(u * tau), 1.1 + 1.615 * v, -.75 +
      .126 * v + .012 * cos(u * tau)
    ]),
    new T.MeshStandardMaterial({
      color: rope,
      roughness: .78
    }))
  const rest = cord.geometry.attributes.position.array.slice()
  cord.frustumCulled = false

  function tick(t) {
    for (let fn of animate) fn(t)
    glow.emissiveIntensity = .71 + .25 * sin(t * 2.83)
    if (lit) skin.emissiveIntensity = .41 + .113 * sin(t * 2.24)
    const ll = cord.geometry.attributes.position
    for (let j = 0; j < ll.count; j++) {
      let v = cord.geometry.attributes.uv.getY(j),
        q = sin(Math.PI * v)
      ll.setX(j, rest[j * 3] - q * (.168 + .069 * sin(3 * t - 4 * v)))
      ll.setZ(j, rest[j * 3 + 2] + q * .077 * cos(3.6 * t - 2 * v))
    }
    ll.needsUpdate = true
    for (let j = 0; j < jets.length; j++) {
      const f = jets[j],
        p = t * 16 + .63 * j
      f.scale.y = 1 + .107 * sin(p) + .115 * cos(t * 9) + .145 * sin(t * 2.38 + j)
      f.rotation.z = .066 * sin(t * 8 + j) + .058 * cos(p)
    }
    for (let [i, geom] of flags) {
      let pos = geom.attributes.position
      for (let j = 0; j < pos.count; j++) {
        let u = geom.attributes.uv.getX(j),
          v = geom.attributes.uv.getY(j) - .5
        let h = 2.16 + .364 * v * (1 - (style === 5 ? .93 : .52) * u)
        pos.setXYZ(j, i * (1.142 - .10 * (h - .97) + u * 1.23), h + .168 * u * sin(t * 3.8 - 5 * u) - .09 * u,
          -.754 + .074 * (h - .97) + u * .19 * sin(t * 6 - u * 10 + v * .6))
      }
      pos.needsUpdate = true;
      geom.computeVertexNormals()
    }
  }
  tick(0)
  return tick
}
