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
  ['#dba042', '#184046', '#ffdf79', '#371b20', '#a86425', '#70f9df', 16],
  ['#f03519', '#ffeaaf', '#fcf993', '#25442c', '#677336', '#c3ff5d', 14],
  ['#88dffc', '#ffadde', '#fff7ea', '#7e48ac', '#f387bf', '#53dcf2', 12],
  ['#ed3c07', '#19121c', '#ffd038', '#230c1c', '#5d2020', '#ff6f26', 16],
  ['#db0a45', '#0f45cc', '#f6cb68', '#1c1634', '#372573', '#38edf1', 12]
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
  const animate = []
  const glow = mat(.15, .31, {
    emissive: [0xffad13, 0xe6ff18, 0xff94c4, 0xff4500, 0xffbf25][style - 1],
    emissiveIntensity: 1
  })
  const jewel = mat(.22, .23, {
    emissive: [0xfa9f0c, 0xf95109, 0x2894db, 0xff1805, 0x113cff][style - 1],
    emissiveIntensity: .21
  })

  function orb(c, x, y, z, w, h = w, d = w, m = clay) {
    let o = add(new T.SphereGeometry(1, w > 2 ? 56 : 18, w > 2 ? 32 : 11), c, x, y, z, m)
    o.scale.set(w, h, d);
    return o
  }

  function moving(x, y, z, fn) {
    let layer = new T.Group();
    root.add(layer);
    layer.position.set(x, y, z)
    batch(parts, layer);
    parts.clear()
    animate.push(t => fn(layer, t))
  }

  function gear(x, y, z, r, speed) {
    ring(trim, 0, 0, 0, r, .126 * r, brass)
    ring(W, 0, 0, 0, r * .29, .092 * r, iron)
    for (let j = 0; j < 18; j++) {
      let q = j * tau / 18
      cube(j % 2 ? trim : a, sin(q) * r * 1.138, cos(q) * r * 1.138, 0, r * .158, r * .255, r * .19, brass)
        .rotation.z = -q
      if (j % 3 === 0) bar(trim, [r * .27 * sin(q), r * .27 * cos(q), 0], [r * .94 * sin(q), r * .94 * cos(q),
        0
      ], r * .043, brass)
    }
    moving(x, y, z, (o, t) => o.rotation.z = speed * t)
  }

  function plate(x, y, z, r) {
    let c = paper(1024, 1024)
    c.translate(512, 512)
    const disc = (r, color, s = 0) => {
      c.beginPath();
      c.arc(0, 0, r, 0, tau);
      c.fillStyle = c.strokeStyle = color;
      c.lineWidth = s
      if (s) c.stroke();
      else c.fill()
    }
    disc(512, L);
    disc(499, trim);
    disc(490, style === 1 ? b : '#10102e')
    if (style === 1) {
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.font = "bold 78px Georgia,serif"
      for (let j = 0; j < 60; j++) {
        c.fillStyle = trim;
        c.fillRect(-3, -475, j % 5 ? 4 : 10, j % 5 ? 13 : 29)
        if (j % 5 === 0) c.fillText(['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
          [j / 5], 0, -396)
        c.rotate(tau / 60)
      }
      for (let d of [332, 321, 149]) disc(d, trim, 4)
      for (let j = 0; j < 24; j++) {
        c.fillStyle = j % 2 ? '#226264' : '#214f52';
        c.beginPath();
        c.moveTo(0, 0);
        c.lineTo(-17, -302);
        c.lineTo(22, -302);
        c.fill()
        c.rotate(tau / 24)
      }
    } else {
      const jewelColors = ['#ff3e42', '#1c69ff', '#ffbe26', '#03dbf7', '#9d37eb']
      for (let i = 0; i < 24; i++) {
        c.save()
        c.beginPath();
        c.moveTo(0, -157);
        c.bezierCurveTo(-52, -273, -70, -410, 0, -476)
        c.bezierCurveTo(70, -412, 52, -270, 0, -157);
        c.fillStyle = jewelColors[i % 4];
        c.fill()
        c.strokeStyle = '#ffd686';
        c.lineWidth = 4;
        c.stroke()
        c.translate(0, -396);
        disc(25, '#fff1b8');
        disc(14, jewelColors[(i + 1) % 4])
        c.restore();
        c.rotate(tau / 24)
      }
      disc(311, L);
      disc(306, trim, 6)
      for (let i = 0; i < 12; i++) {
        c.save();
        c.translate(0, -183);
        c.scale(.45, 1)
        disc(119, trim);
        disc(111, jewelColors[(i + 2) % 4]);
        disc(71, L, 9);
        disc(54, jewelColors[i % 4])
        disc(31, '#fff0ad');
        c.restore();
        c.rotate(tau / 12)
      }
      disc(90, trim);
      disc(79, a);
      disc(53, accent);
      disc(34, '#fff6cd')
    }
    let map = texture(c)
    let face = fixed(new T.CircleGeometry(r, 108), new T.MeshStandardMaterial({
      map,
      emissiveMap: map,
      emissive: 0xffffff,
      emissiveIntensity: style === 1 ? .22 : .65
    }))
    face.position.set(x, y, z)
  }

  function mushroom(x, y, z, r) {
    orb(b, x, y, z, .24 * r, .73 * r, .23 * r)
    orb(a, x, y + .48 * r, z, r, .65 * r, r, jewel)
    for (let i = 0; i < 8; i++) {
      let q = i * tau / 8
      orb('#fffada', x + .82 * r * sin(q), y + .77 * r, z + .82 * r * cos(q), .139 * r).scale.y = .13 * r
    }
  }

  function leaf(x, y, z, r, k) {
    orb(k % 2 ? '#40892b' : '#94ba1e', x, y, z, r * .53, r, r * .29).rotation.z = .9 * (k % 2 ? 1 : -1)
  }
  const shell = (u, v) => [sin(tau * u) * (1 + v * 4), 5.45 + v * 14, cos(tau * u) * (1 + v * 4)]
  if (style === 1) {
    for (let i of [-1, 1]) gear(i * 4.7, 10.62, .26, 1.74, i * .45)
    gear(0, 8.49, 1.99, 1.04, .78)
    gear(-1.75, 9.7, 1.99, .73, -1.06)
    for (let i = 0; i < 2; i++) {
      let h = i === 0 ? 3.84 : 2.61
      bar(i === 0 ? trim : a, [0, -.72, 0], [0, h, 0], i ? .16 : .084, brass)
      add(new T.OctahedronGeometry(.32), trim, 0, h, 0, glow).scale.y = 2.2
      moving(0, 12.03, 2.14 + i * .24, (o, t) => o.rotation.z = (i ? -1.12 : .23) - (i ? .25 : 1.92) * t)
    }
    orb(W, 0, 12, 0, 5.49, 5.49, 1.81, brass)
    ring(trim, 0, 12, 1.46, 5.01, .305, brass, false, 104)
    ring(a, 0, 12, 1.72, 4.84, .167, glow, false, 104)
    plate(0, 12, 1.847, 4.93)
    ball(trim, 0, 12, 2.53, .32, brass)
    ring(trim, 0, 6.38, 0, 1.52, .121, brass, true)
    ring(a, 0, 17.92, 0, .999, .19, brass)
    bar(W, [0, 17.17, 0], [0, 17.78, 0], .56, iron, 25)
    for (let i = 0; i < 64; i++) {
      let q = i * tau / 64;
      cube(trim, 5.29 * sin(q), 12 + 5.29 * cos(q), .69, .119, .39, .479, iron).rotation.z = -q
    }
  } else if (style === 2) {
    for (let i of [-1, 1])
      for (let j = 0; j < 3; j++) {
        let path = []
        for (let k = 0; k < 22; k++) {
          let x = i * (3.1 + j * .8 + .55 * sin(k * .33 + j)),
            y = 13 - k * (.31 + j * .049),
            z = 1 + j * .43 + .43 * cos(k * .32)
          path.push([x, y, z]);
          if (k % 2 === 0) leaf(x, y, z, .34 + sin(k * 32) * .134, k / 2)
        }
        tube('#488629', path, .073)
      }
    moving(0, 0, 0, (o, t) => {
      o.rotation.y = .17 * sin(t * 1.8)
    })
    orb('#f5e2af', 0, 9.14, 0, 2.07, 4.12, 1.92)
    orb(W, 0, 6.82, 0, 2.48, .86, 2.13)
    for (let j = 0; j < 28; j++) {
      let q = tau * j / 28
      orb('#f5cb7d', 3.78 * sin(q), 11.73, 3.78 * cos(q), .26, .38, 2.54).rotation.y = q
      leaf(2.19 * sin(q), 7.26 + .16 * sin(q * 9), 2.06 * cos(q), .52, j)
    }
    add(new T.SphereGeometry(1, 78, 36, 0, tau, 0, Math.PI * .54), a, 0, 12.51, 0, jewel).scale.set(6.27,
      5.72, 6.27)
    for (let [count, q] of [
        [14, 1.315],
        [12, 1.038],
        [9, .683],
        [6, .296]
      ]) {
      for (let j = 0; j < count; j++) {
        let d = j * tau / count + q * 1.92,
          r = .31 + .31 * (.5 + .5 * cos(j * 17 + q * 5))
        let n = V(sin(d) * sin(q), cos(q), cos(d) * sin(q))
        let o = orb('#fff7cc', 6.23 * n.x, 12.51 + 5.7 * n.y, 6.23 * n.z, r, .145, r)
        o.quaternion.setFromUnitVectors(V(0, 1, 0), n)
      }
    }
    mushroom(-2.75, 7.78, 1.26, 1.29);
    mushroom(2.45, 8.15, .18, 1.74)
  } else if (style === 3) {
    for (let i of [-1, 1]) {
      orb(a, i * 1.27, -.54, 0, 1.96, .75, .74, jewel).rotation.z = -.52 * i
      moving(i * 4.51, 11.61, 1.23, (o, t) => o.rotation.z = i * .28 * sin(t * 3))
    }
    orb(a, -.24, 0, 0, 1.66, .79, .68, jewel).rotation.z = -.55
    orb(a, 1.28, .12, 0, 1.34, .63, .52, jewel).rotation.z = .71
    moving(-6.1, 16.24, -.38, (o, t) => o.rotation.z = .35 * sin(t * 2.62))
    tube(a, [
      [-2.16, 12.66, -.94],
      [-4.97, 13, -.74],
      [-6.12, 14.5, -.6],
      [-6.08, 16.21, -.44]
    ], .765, jewel)
    orb(a, 0, 12.51, 0, 5.43, 4.89, 4.38, jewel)
    for (let j = 0; j < 5; j++) {
      const x = .6 * j - 1.2
      orb(trim, x, 13.85 + .14 * sin(j), 4.16 - .11 * abs(x), .095 + .056 * cos(j), .134, .114)
    }
    orb('#fffcf2', 0, 10.27, .57, 4.83, 2.93, 3.92)
    for (let i of [-1, 1]) {
      orb(L, 1.96 * i, 12.56, 4.079, .51, .683, .24)
      orb('#ffffff', 1.96 * i - .123, 12.79, 4.313, .157)
      orb(b, 2.84 * i, 11.73, 3.664, .69, .34, .235).rotation.y = i * .6
      tube(a, [
        [0, 16.75, 0],
        [i * .71, 18.21, 0],
        [i * 1.61, 18.04, 0]
      ], .145)
      orb(b, i * 1.77, 17.9, 0, .392)
    }
    tube(L, [
      [-.91, 12.03, 4.39],
      [0, 11.51, 4.43],
      [.91, 12.03, 4.39]
    ], .078)
    for (let i = 0; i < 16; i++) {
      let q = i * tau / 16
      orb(i % 2 ? '#fff4f5' : b, 2.29 * sin(q), 7.69 + .13 * sin(5 * q), 2.09 * cos(q), .866)
    }
  } else if (style === 4) {
    for (let i of [-1, 1]) {
      for (let j = 0; j < 10; j++) {
        let angle = i * (-.8 + .14 * j),
          h = 4.95 - j * .18
        let o = add(new T.OctahedronGeometry(1), [a, trim, '#fc7621', W][j % 4], i * (2.21 + j * .172), 3.81 -
          .519 * j, -j * .105, j % 3 ? jewel : glow)
        o.scale.set(.79, h, .54);
        o.rotation.z = angle
      }
      moving(i * 1.84, 12, 0, (o, t) => o.rotation.z = i * .278 * sin(3.41 * t))
    }
    for (let j = 0; j < 7; j++) {
      let o = add(new T.OctahedronGeometry(1), j % 2 ? a : b, 1.06 * (j - 3), 8.37 + .12 * abs(j - 3), -1.3,
        j % 2 ? glow : iron)
      o.scale.set(.75, 3.45, .33);
      o.rotation.z = .27 * (j - 3)
    }
    orb(b, 0, 11.65, 0, 3.2, 5.4, 2.7, iron)
    for (let i of [-1, 1])
      for (let j = 0; j < 4; j++) {
        let o = add(new T.OctahedronGeometry(1), j % 2 ? a : trim, i * 1.37, 9.53 + j, 2.54, j % 2 ? jewel :
          glow)
        o.scale.set(.256, 1.95, .22);
        o.rotation.z = -i * .93
      }
    orb(a, 0, 15.05, 1.14, 2.17, 2.08, 1.98, jewel)
    for (let i of [-1, 1]) {
      orb(b, i * .88, 15.31, 2.92, .7, .32, .22).rotation.z = i * .44
      orb(trim, i * .84, 15.24, 3.12, .176, .19, .096, glow)
      const tuft = add(new T.OctahedronGeometry(1), trim, i * .68, 17.31, .67, glow)
      tuft.scale.set(.5, 1.39, .26);
      tuft.rotation.z = -i * .51
    }
    add(new T.ConeGeometry(.91, 2.1, 4), trim, 0, 14.16, 3.36, brass).rotation.x = 2.2
    ring(trim, 0, 14.29, -2.12, 4.42, .128, glow, false, 92)
  } else {
    plate(0, 12, .86, 5.16)
    orb(L, 0, 12, -.69, 5.33, 5.38, 1.47, iron)
    for (let r of [5.12, 5.39]) ring(trim, 0, 12, .86, r, .105, brass, false, 96)
    for (let j = 0; j < 16; j++) {
      let q = j * tau / 16
      ring(trim, 5.34 * sin(q), 12 + 5.34 * cos(q), .64, .71, .061, brass)
      orb(j % 2 ? a : b, 5.69 * sin(q), 12 + 5.69 * cos(q), .64, .43, .43, .22, jewel)
    }
    batch(parts, root);
    parts.clear()
    for (let s of [-1, 1]) {
      for (let j = 0; j < 4; j++)
        for (let k of [-1, 1]) {
          let x = 5.12 + j * .54,
            y = 9.36 + j * 1.92
          orb(j % 2 ? a : b, k * .42, 0, 0, .49, .81, .12, jewel).rotation.z = -.48 * k
          orb(j % 2 ? b : a, k * .37, -.72, 0, .34, .51, .11, jewel).rotation.z = .53 * k
          moving(s * x, y, 1.71, (o, t) => {
            o.position.y = y + .52 * sin(t * 2.4 + j);
            o.rotation.y = k * .98 * sin(t * 8 + j);
            o.rotation.z = .46 * cos(j + t)
          })
        }
    }
  }
  for (let k = 0; k < 8; k++) {
    let q = tau * k / 8
    bar(trim, [1.4 * sin(q), 6.4, .88 * cos(q)], [1.76 * sin(q), style === 3 ? 8.12 : 7.92, .61 * cos(q)],
      .035, brass)
  }
  for (let i = 0; i < 12; i++) {
    let u = i / 12
    bar(rope, [.86 * sin(u * tau), 5.41, .86 * cos(u * tau)], shell(u, .137), .027)
  }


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
    const x = i * 1.27
    if (style === 1) {
      ring(trim, x, .73, .718, .214, .032, brass)
      for (let k = 0; k < 7; k++) ring(trim, i * (.15 + .11 * k), .59 - .23 * sin(Math.PI * k / 6), 1.028,
        .059, .011, brass)
    } else if (style === 2) {
      mushroom(x, .91, .22, .245);
      mushroom(x, .77, .56, .184)
      for (let j = 0; j < 7; j++) leaf(i * (.27 + .14 * j), .856 + .042 * sin(j), .947, .142, j)
    } else if (style === 3) {
      for (let j = 0; j < 6; j++) orb(j % 2 ? b : trim, i * (.26 + j * .17), .17, .928, .139)
      bar(b, [x, .44, .65], [x, 1.21, .65], .033)
      ball(trim, x, 1.21, .65, .189)
    } else if (style === 4) {
      for (let j = 0; j < 6; j++) {
        let f = add(new T.OctahedronGeometry(1), j % 2 ? a : trim, i * (.25 + j * .16), .54, .947, j % 2 ?
          glow : jewel)
        f.rotation.z = -i * .47;
        f.scale.set(.08, .28, .044)
      }
    } else {
      for (let k = 0; k < 5; k++) {
        let X = i * (.31 + k * .186)
        cube(k % 2 ? a : b, X, .548, .932, .16, .525, .06, jewel)
        ring(trim, X, .797, .93, .084, .016)
      }
    }
  }
  if (style === 1) plate(0, .51, 1.081, .222)
  if (style === 5) plate(0, .51, 1.081, .222)
  if (style === 2) mushroom(0, .49, 1.12, .158)
  const sparks = new T.InstancedMesh(new T.OctahedronGeometry(.096), new T.MeshBasicMaterial({
    color: style === 2 ? 0xebff66 : trim
  }), 143)
  root.add(sparks);
  sparks.frustumCulled = false
  const mote = new T.Object3D()
  animate.push(t => {
    for (let j = 0; j < sparks.count; j++) {
      let r = 2.62 + 2.95 * cos(j * 61.91) ** 2,
        u = j * 8.174 + .21 * t,
        v = (j * .618 + t * .25) % 1
      mote.position.set(r * sin(u), style === 1 ? 10 - v * 8.2 : 3 + v * 10, r * cos(u))
      mote.scale.setScalar(.72 * (.55 + .45 * cos(j + t * 7)) * sin(Math.PI * v));
      mote.scale.y *= style === 1 ? 2.65 : 1
      mote.updateMatrix();
      sparks.setMatrixAt(j, mote.matrix)
    }
    sparks.instanceMatrix.needsUpdate = true
  })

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
