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
  ['#147b61', '#fff0b4', '#ffd465', '#321a19', '#924729', '#59ffcf'],
  ['#073cbc', '#fffdf4', '#ffcf61', '#112153', '#4986be', '#ff81bf'],
  ['#33206c', '#ff27b7', '#1ffaf5', '#130d32', '#245483', '#ff1b81'],
  ['#d77b18', '#0b3e89', '#ffd45b', '#161939', '#9e5426', '#13eee7'],
  ['#e22715', '#fff6dc', '#ffbd33', '#601a14', '#bc743b', '#fff0cf'],
  ['#f66102', '#7336bf', '#ffd95e', '#200d27', '#8b2628', '#ff9834'],
  ['#ef9302', '#fff3d3', '#ffcd37', '#3e1914', '#b46626', '#ffe652'],
  ['#187357', '#fff6e3', '#f9b94d', '#081821', '#499653', '#ff4026'],
  ['#455779', '#bdd1e9', '#f1f9ff', '#101729', '#37547c', '#54e8ff'],
  ['#0b886f', '#dd1769', '#ffd65a', '#13213b', '#14607a', '#4de8f3']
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
  const copper = style === 7 || style === 8 ? '#96aeba' : style === 4 ? '#616066' : trim,
    dark = '#262327',
    rope = style === 4 ? '#aba7a3' : '#d4aa71'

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
  const shell = (u, v) => [(1 + 4 * v) * sin(u * tau), 5.45 + 14 * v, (1 + 2 * v) * cos(u * tau)]
  const animate = [],
    white = '#fffbe8',
    black = '#160f20',
    E = accent
  const glow = mat(.07, .26, {
      emissive: E,
      emissiveIntensity: .81
    }),
    enamel = mat(.13, .23),
    bright = mat(.2, .25, {
      emissive: trim,
      emissiveIntensity: .47
    })
  const flush = () => {
    batch(parts, root);
    parts.clear()
  }

  function move(x, y, z, f) {
    let part = new T.Group();
    part.position.set(x, y, z);
    root.add(part);
    batch(parts, part);
    parts.clear()
    animate.push(t => f(part, t))
  }

  function oval(c, x, y, z, w, h = w, d = w, m = enamel) {
    let o = add(new T.SphereGeometry(1, w > 2 ? 46 : 16, w > 2 ? 30 : 10), c, x, y, z, m)
    o.scale.set(w, h, d);
    return o
  }

  function gem(c, x, y, z, w, h, d, m = brass, ang = 0) {
    let o = add(new T.OctahedronGeometry(1), c, x, y, z, m)
    o.scale.set(w, h, d);
    o.rotation.z = ang;
    return o
  }

  function plaque(c, points, z, d = .12, m = clay) {
    let p = new T.Shape(points.map(q => new T.Vector2(...q)))
    p.closePath()
    return add(new T.ExtrudeGeometry(p, {
      depth: d,
      bevelEnabled: false
    }), c, 0, 0, z, m)
  }

  function eye(x, y, z, r) {
    oval(black, x, y, z, r, r * 1.29, r * .65)
    ball(white, x - .22 * r, y + .48 * r, z + r * .58, r * .29)
  }

  function strip(c, P, r, m = brass) {
    for (let j = 1; j < P.length; j++) bar(c, P[j - 1], P[j], r, m)
  }

  function daisy(x, y, z, r) {
    for (let j = 0; j < 8; j++) {
      let q = tau * j / 8
      oval(b, x + .66 * r * sin(q), y + .66 * r * cos(q), z, r * .206, r * .426, r * .14, clay).rotation.z = -
        q
    }
    oval(trim, x, y, z + r * .07, r * .4, r * .4, r * .16)
  }

  function handLamp(x, y, z, r) {
    oval(E, x, y, z, r, r * 1.28, r, glow)
    for (let q of [-1, 1]) bar(trim, [x, y + q * r * 1.11, z], [x, y + q * r * 1.33, z], .61 * r, brass)
    for (let j = -3; j <= 3; j++) ring(L, x, y + j * r * .31, z, r * Math.sqrt(1 - .059 * j * j), r * .03,
      clay, true)
    bar(a, [x, y - r * 1.32, z], [x, y - r * 2.54, z], r * .093)
  }
  if (style === 1) {
    for (let i of [-1, 1]) {
      for (let k = 0; k < 6; k++) {
        const y = 1.7 - k * .55,
          h = 2.53 - .12 * k
        oval(k % 2 ? b : white, i * 1.11, y, 0, .421, h, .19, clay).rotation.z = i * (-.69 - .073 * k)
        oval(trim, i * 1.18, y, .213, .048, h * .91, .036, brass).rotation.z = i * (-.69 - .073 * k)
      }
      move(3.96 * i, 13.16, -.66, (o, t) => o.rotation.z = .25 * i * sin(t * 3.8))
    }
    for (let side of [-1, 1]) {
      const f = (v) => [side * (.072 + 4.39 * v), 1.15 * sin(Math.PI * v * .84), .13 + v * .87 + .299 * sin(
        v * Math.PI)]
      for (let n = 0; n < 9; n++) {
        let path = Array.from({
          length: 25
        }, (_, k) => {
          let u = k / 24,
            [x, y, z] = f(u)
          return [x, 11.88 + y - .071 * n * u, z - n * .114]
        })
        for (let j = 0; j < 24; j++) {
          let [x, y, z] = path[j], [X, Y, Z] = path[j + 1]
          let o = cube(n === 8 ? a : n % 2 ? '#d7a357' : b, (x + X) / 2, (y + Y) / 2, (z + Z) / 2, .237, n ===
            8 ? 8.17 : 7.68, .156, n === 8 ? enamel : clay)
          o.rotation.y = -Math.atan((Z - z) / (X - x))
        }
      }
      for (let k = 0; k < 12; k++) {
        let [x, y, z] = f(.5), p = Array.from({
          length: 13
        }, (_, j) => {
          let [X, Y, Z] = f(.12 + j * (k % 4 === 3 ? .046 : .063))
          return [X, 14.56 + Y - k * .494, Z + .125]
        })
        tube(k === 0 ? W : side === 1 ? L : a, p, k === 0 ? .13 : .036, clay)
      } {
        let [x, y, z] = f(.91)
        bar(trim, [x, 11.8 + y - 3.43, z + .132], [x, 11.8 + y + 3.43, z + .132], .041, brass)
      }
      let x = side * 2.43
      plaque(side === 1 ? '#a72718' : a, [
        [x - .31, 9.49],
        [x - .31, 6.45],
        [x, 6.92],
        [x + .31, 6.45],
        [x + .31, 9.49]
      ], .22)
      for (let j = 0; j < 2; j++) {
        let X = side * (.81 + 1.63 * j),
          h = 16.21 + .84 * j
        bar(b, [X, h - .7, .15], [X, h + .46, .15], .164)
        oval('#ffd966', X, h + .77, .15, .17, .362, .17, burn)
      }
    }
    bar(a, [0, 7.67, 0], [0, 15.78, 0], .214)
    ring(trim, 0, 12.65, 1.14, 1.21, .118, brass)
    gem(E, 0, 12.65, 1.25, .59, 1.113, .37, glow)
  } else if (style === 2) {
    const ctx = paper(2048, 1024)
    ctx.fillStyle = b;
    ctx.fillRect(0, 0, 2048, 1024)
    const stroke = (c, w, pts) => {
      ctx.strokeStyle = c;
      ctx.lineWidth = w;
      ctx.beginPath();
      for (let p of pts) ctx.lineTo(...p);
      ctx.stroke()
    }
    const spot = (x, y, r, c) => {
      ctx.fillStyle = c;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, tau);
      ctx.fill()
    }
    ctx.lineJoin = ctx.lineCap = 'round'
    for (let y of [48, 286, 859, 969]) {
      for (let j = 0; j < 32; j++) {
        let x = j * 64
        stroke(a, 5, [
          [x, y + 12],
          [x, y - 10],
          [x + 46, y - 10],
          [x + 46, y + 10],
          [x + 22, y + 10],
          [x + 22, y + 1]
        ])
      }
      for (let k of [-20, 20]) stroke(a, 7, [
        [0, y + k],
        [2048, y + k]
      ])
    }
    for (let j = 0; j < 8; j++) {
      let x = 128 + j * 256
      for (let k = 0; k < 8; k++) spot(x + 47 * sin(k * tau / 8), 169 + 47 * cos(k * tau / 8), 28, a)
      spot(x, 169, 27, b)
    }
    for (let k = 0; k < 118; k++) {
      let t = k / 118,
        q = 2.65 * tau * t,
        x = 73 + 1255 * t,
        y = 594 + 113 * sin(q)
      spot(x, y, 16 + 50 * t, a);
      spot(x - 6, y - 3, 10 + 27 * t, W)
      if (k % 4 === 1) spot(x, y, 8, b)
    } {
      stroke(a, 24, [
        [1262, 519],
        [1213, 395],
        [1087, 347]
      ])
      stroke(a, 17, [
        [1284, 540],
        [1424, 408],
        [1541, 397]
      ])
      stroke(a, 28, [
        [1178, 546],
        [1289, 485],
        [1421, 483],
        [1461, 541],
        [1605, 556],
        [1601, 598],
        [1459, 643],
        [1331, 618],
        [1182, 650]
      ])
      stroke(a, 9, [
        [1260, 535],
        [1122, 444],
        [1032, 450]
      ])
      stroke(a, 11, [
        [1581, 575],
        [1705, 493],
        [1782, 518],
        [1741, 557]
      ])
      spot(1343, 549, 87, a);
      spot(1384, 526, 34, b);
      spot(1394, 529, 17, L)
      spot(1837, 600, 69, a);
      spot(1837, 600, 53, b);
      spot(1837, 600, 39, W)
      stroke(a, 17, [
        [814, 637],
        [925, 760],
        [1035, 782],
        [1111, 752]
      ])
      stroke(a, 15, [
        [1010, 777],
        [1051, 811]
      ])
    }
    let profile = new T.CatmullRomCurve3([
      [1.3, 5.62],
      [3.4, 6.6],
      [4.83, 9.42],
      [4, 11.74],
      [2.14, 13.32],
      [3.09, 15.14],
      [2.44, 16.67],
      [.92, 17.88],
      [1.13, 18.45]
    ].map(x => V(...x, 0)))
    const map = texture(ctx);
    map.repeat.x = 3;
    map.offset.x = .537
    const porcelain = surface(148, 112, (u, v) => {
      let p = profile.getPoint(v);
      return [p.x * sin(tau * u), p.y, p.x * cos(tau * u)]
    })
    let tex = porcelain.attributes.uv
    for (let k = 0; k < tex.count; k++) {
      let v = tex.getY(k)
      tex.setY(k, v < .5 ? v * 1.36 : .68 + (v - .5) * .64)
    }
    fixed(porcelain, new T.MeshStandardMaterial({
      map,
      roughness: .19,
      metalness: .073,
      side: T.DoubleSide
    }))
    for (let [h, r] of [
        [5.65, 1.26],
        [13.27, 2.27],
        [18.4, 1.12]
      ]) ring(trim, 0, h, 0, r, .143, brass, true, 74)
    for (let k = 0; k < 15; k++) {
      let q = k * tau / 15
      let petal = oval(k % 2 ? E : '#fbd9dd', 3.9 * sin(q), 7.05, 3.9 * cos(q), .84, 1.73, .38)
      petal.rotation.order = 'YXZ';
      petal.rotation.y = q;
      petal.rotation.x = .86
    }
    move(0, 0, 0, (o, t) => o.rotation.y = .19 * t)
  } else if (style === 3) {
    for (let i of [-1, 1]) {
      const Q = (x, y, z) => [x * i, y, z]
      plaque(L, [
        [i * 1.24, 15.16],
        [i * 4.38, 18.73],
        [i * 4.95, 14.05]
      ], -.91, 2.34)
      strip(E, [Q(1.51, 15.37, 1.53), Q(4.21, 18.45, 1.53), Q(4.64, 14.93, 1.53)], .109, glow)
      plaque(E, [
        [i * 2.5, 15.5],
        [i * 4, 17.5],
        [i * 4.18, 15.05]
      ], 1.51, .093, glow)
      for (let j = 0; j < 4; j++) {
        let X = i * (1.49 + .222 * j)
        cube(trim, X, 12.04, 3.69, .121, 1.035 - .12 * j, .092, bright, .04)
      }
      for (let j = 0; j < 3; j++) {
        let y = 11.08 - .221 * j
        bar(E, Q(2.76, y, 3.71), Q(3.36, y + .21, 3.71), .041, glow)
      }
      cube(b, i * 5.13, 12, .13, 1.02, 3.83, 2.87, enamel, .492)
      ring(trim, i * 5.65, 12, .13, 1.027, .12, bright).rotation.y = Math.PI / 2
      tube(trim, [Q(1.26, 11.09, 3.72), Q(.64, 10.64, 3.72), Q(0, 11.07, 3.72)], .078, bright)
      for (let j = 0; j < 4; j++) {
        let y = 9.07 - j * .36
        strip(j % 2 ? trim : E, [Q(.38, y, 3.18), Q(2.13, y, 3.18), Q(2.67, y + .47, 3.18), Q(3.81, y + .47,
          3.18)], .053, j % 2 ? bright : glow)
      }
    }
    cube(a, 0, 11.84, 0, 10.06, 8.86, 6.06, enamel, 2.17)
    cube(L, 0, 11.95, 3.06, 8.52, 4.93, 1.141, enamel, .548)
    for (let j = 0; j < 4; j++) ring(j % 2 ? trim : E, 0, 7.58 - j * .38, 0, 2.6 - .31 * j, .107, j % 2 ?
      bright : glow, true, 42)
    flush()
    cube(trim, 0, 0, 0, 7.07, .043, .044, bright)
    move(0, 13, 3.68, (o, t) => o.position.y = 11.92 + 1.85 * sin(4 * t))
  } else if (style === 4) {
    for (let i of [-1, 1]) {
      for (let k = 0; k < 10; k++) {
        let h = 5.4 - .36 * k
        const x = i * (1.34 + h * .48),
          y = 2.91 - .511 * k
        plaque(k % 2 ? b : E, [
          [i * 1.09, y - .78],
          [i * 1.23, y + .11],
          [i * h, y + 1.07],
          [i * (h - .41), y + .11]
        ], -.47, .399, k % 2 ? enamel : brass)
        bar(trim, [i * 1.14, y + .1, -.043], [i * h, y + 1.05, -.043], .079, brass)
      }
      move(i * .89, 11.95, 0, (o, t) => o.rotation.z = i * .101 * sin(t * 3.84))
    }
    bar(a, [0, 14.47, -1.82], [0, 14.47, -.85], 4.01, brass, 64)
    ring(trim, 0, 14.47, -.8, 4.01, .123, bright, false, 72)
    for (let j = 0; j < 25; j++) {
      let q = tau * j / 25
      bar(trim, [1.81 * sin(q), 14.47 + 1.81 * cos(q), -.79], [3.96 * sin(q), 14.47 + 3.96 * cos(q), -.79],
        .057, brass)
    }
    oval(b, 0, 11.16, .51, 2.53, 4.05, 1.99)
    for (let i of [-1, 1]) {
      oval(E, i * 1.04, 10.83, 1.52, 1.26, 2.98, .96, brass).rotation.z = -i * .13
      tube(trim, [
        [i * .91, 14.13, .19],
        [i * 2.59, 15.16, .19],
        [i * 1.21, 16.78, .16]
      ], .15)
      oval(trim, i * .66, 13.68, 2.09, .36, .145, .157, bright).rotation.z = i * .43
    }
    bar(trim, [0, 8.08, 2.42], [0, 13.73, 2.42], .108, brass)
    gem(trim, 0, 11.06, 2.63, .53, 1.14, .283, bright)
    ball(trim, 0, 16.64, .29, 1.17, bright)
  } else if (style === 5) {
    for (let i of [-1, 1]) {
      plaque(b, [
        [0, 0],
        [i * 5.79, 5.42],
        [i * 3.91, .57],
        [i * 1.41, -1.67]
      ], -.4, .24)
      plaque(a, [
        [i * 5.79, 5.42],
        [i * 3.91, .57],
        [i * 1.41, -1.67]
      ], -.12, .057)
      bar(trim, [0, 0, -.05], [i * 5.79, 5.42, -.05], .067)
      move(i * .92, 12.4, .03, (o, t) => o.rotation.z = .255 * i * sin(3.11 * t))
    }
    gem(b, 0, 11.07, .28, 4.38, 3.37, 2.62, clay)
    plaque(a, [
      [-3.81, 11.06],
      [.34, 8.29],
      [3.99, 11.06],
      [0, 10.32]
    ], 2.16)
    plaque(b, [
      [-1.79, 10.89],
      [1.84, 15.91],
      [3.54, 16.71],
      [3.09, 14.76],
      [1.79, 9.72]
    ], 2.24, .69)
    plaque(a, [
      [3.26, 15.97],
      [3.54, 16.71],
      [4.91, 14.09],
      [3.09, 14.76]
    ], 2.39, .67)
    plaque('#d8a788', [
      [.92, 10.81],
      [3.09, 14.76],
      [1.79, 9.72]
    ], 2.96, .03)
    ball(L, 2.84, 15.59, 3.1, .146)
    for (let q = 0; q < 12; q++) {
      let x = 4.31 * sin(tau * q / 12),
        z = 2.11 * cos(tau * q / 12)
      bar(trim, [x, 10.93, z], [x, 7.4, z], .029)
      gem(q % 2 ? a : trim, x, 7.14, z, .182, .38, .211)
    }
  } else if (style === 6) {
    for (let i of [-1, 1]) {
      oval(white, 0, .23, 0, .837, 1.17, .77)
      for (let j of [-1, 1]) {
        eye(.33 * j, .33, .689, .124)
        oval(white, j * .74, .12, 0, .36, .19, .19).rotation.z = j * .53
        oval('#ff9373', j * .51, .04, .56, .124, .078, .075)
      }
      oval(L, 0, .075, .77, .085, .128, .07)
      for (let k = -1; k <= 1; k++) oval(white, .461 * k, -.51 - .12 * cos(k * 5), 0, .368, .399, .47)
      move(i * 5, 9, 1.06, (o, t) => {
        o.position.set(i * (4.91 + .38 * cos(t * 3 + i)), 9 + .83 * sin(2.62 * t + i), 2 + cos(t))
        o.rotation.z = .21 * sin(t * 3 + i)
      })
    }
    for (let k = -3; k <= 3; k++) {
      let q = .458 * k
      oval(k % 2 ? '#ec4104' : a, 3.456 * sin(q), 11.19, .897 * cos(q), 1.722, 3.84 - .11 * k * k, 3.145)
    }
    for (let i of [-1, 1]) {
      const Q = p => p.map(([x, y]) => [i * x, y])
      plaque(L, Q([
        [.52, 11.31],
        [2.57, 11.58],
        [1.57, 13.33]
      ]), 3.718, .5)
      plaque(trim, Q([
        [.88, 11.62],
        [2.31, 11.78],
        [1.56, 12.91]
      ]), 4.23, .06, burn)
      plaque(L, Q([
        [0, 10.19],
        [.77, 10.31],
        [.77, 9.88],
        [1.36, 10.02],
        [1.36, 10.43],
        [2.98, 10.96],
        [2.21, 9.51],
        [1.09, 9.08],
        [0, 9.05]
      ]), 3.899, .14)
      for (let k = 0; k < 4; k++) oval(k % 2 ? b : '#572078', i * (2.51 + .413 * k), 14.13, .75, 1.27, .687,
        2.412).rotation.z = i * .45
    }
    oval(L, 0, 14.74, 0, 5.31, .392, 4.34)
    add(new T.CylinderGeometry(1.81, 3.14, 2.42, 24), b, .23, 15.97, 0, enamel).rotation.z = -.223
    add(new T.ConeGeometry(1.83, 2.84, 24), L, 1.25, 17.7, 0).rotation.z = -.733
    bar(a, [0, 15.22, 0], [.121, 15.78, 0], 2.965, clay, 36)
    cube(trim, 0, 15.55, 3.03, 1.19, .91, .22, brass, .1);
    cube(L, 0, 15.55, 3.16, .831, .558, .154)
    gem(trim, 2.56, 18.62, 0, .273, .531, .321, burn)
  } else if (style === 7) {
    for (let i of [-1, 1]) {
      for (let j = 0; j < 2; j++) {
        let o = oval(j ? '#f3ffff' : b, i * 1.59, 1.96 - j * 2.2, 0, 1.26, 3.64 - j * .72, .46)
        o.rotation.z = -i * (.736 + j * .76)
        let q = ring(trim, i * 1.59, 1.96 - j * 2.2, .3, 1.03, .039, brass)
        q.rotation.z = o.rotation.z;
        q.scale.y = 2.91 - j * .67
      }
      move(i * 2.22, 12.81, -1.37, (o, t) => {
        o.rotation.y = i * (.22 + .33 * sin(t * 18));
        o.rotation.z = .138 * i * cos(t * 18)
      })
    }
    oval('#ffc120', 0, 11.16, 0, 3.962, 4.51, 3.46)
    for (let [y, r, h] of [
        [8.35, 3.48, 1.15],
        [10.46, 4, 1.28]
      ]) {
      add(new T.CylinderGeometry(r + .07, r - (y < 9 ? .85 : .117), h, 48), L, 0, y, 0, enamel).scale.z = .882
    }
    oval('#ffba13', 0, 13.53, .83, 4.05, 3.34, 3.43)
    for (let i of [-1, 1]) {
      eye(i * 1.66, 13.74, 3.92, .418)
      oval('#ff693a', i * 2.34, 12.955, 3.536, .591, .349, .163)
      tube(L, [
        [i * 1.21, 16.09, .63],
        [i * 1.85, 17.48, .63],
        [i * 2.83, 17.822, .63]
      ], .123)
      ball(L, i * 2.91, 17.822, .63, .426)
      daisy(i * 3.49, 10.25, 2.537, .953)
      for (let j = 0; j < 3; j++) {
        let x = i * (1.32 + j * .68),
          y = 8.25 - .65 * (j % 2)
        ring(a, x, y, 2.814, .697, .12, brass, false, 6)
        if (j % 2) oval(E, x, y - .62, 2.75, .161, .38, .154, glow)
      }
    }
    tube(L, [
      [-.511, 13.1, 4.27],
      [0, 12.86, 4.27],
      [.511, 13.1, 4.27]
    ], .081)
    daisy(2.64, 15.74, 2.749, .87)
  } else if (style === 8) {
    for (let i of [-1, 1]) {
      bar(trim, [0, 1.294, 0], [0, 0, 0], .027)
      handLamp(0, 0, 0, .609)
      move(i * 4.74, 9.4, 1.09, (o, t) => o.rotation.z = .171 * sin(4 * t + i))
    }
    bar('#ffe8aa', [0, 13.13, -2.42], [0, 13.13, -1.81], 5.24, bright, 72)
    ring(trim, 0, 13.13, -1.799, 5.227, .15, brass, false, 72)
    oval(white, 0, 10.06, 0, 3.24, 3.534, 2.55)
    oval(b, 0, 13.03, .95, 4.235, 3.34, 3.27)
    for (let i of [-1, 1]) {
      oval(L, i * 3.09, 15.32, .51, 1.26, 1.27, .9)
      oval(L, i * 1.771, 13.06, 3.863, .821, 1.107, .28).rotation.z = i * .504
      eye(i * 1.673, 13.06, 4.11, .31)
      oval('#ff948b', i * 2.684, 12.05, 3.352, .515, .219, .142)
      oval(L, i * 1.86, 8.128, 1.848, 1.341, 1.463, .83)
      oval(L, i * 2.258, 9.786, 2.259, 1.517, .857, .816).rotation.z = -.32 * i
      let P = (u, y) => [i * (3.871 + u * .36), y + u * 1.286, 0]
      for (let k = 0; k < 6; k++) {
        bar(a, P(k, 8), P(k + 1, 8), .203)
        bar(W, P(k, 8), P(k, 8.189), .254)
        for (let n of [-1, 1]) oval(n > 0 ? a : W, i * (3.871 + k * .36 + n * .6), 8.52 + k * 1.286, 0, .224,
          1.164, .16).rotation.z = -n * i * .97
      }
    }
    oval(L, 0, 12.176, 4.18, .444, .286, .156)
    tube(a, [
      [-2.456, 9.201, 3.029],
      [0, 10.067, 3.136],
      [2.582, 11.01, 3.111]
    ], .174)
    for (let n of [-1, 1]) oval(W, 2.722, 11.09 + n * .34, 3.069, .183, .83, .11).rotation.z = -1.27 + .66 * n
  } else if (style === 9) {
    for (let i of [-1, 1]) {
      for (let k = 0; k < 7; k++) {
        let X = i * (4.68 - k * .28),
          Y = 5.336 - k * .792
        const Q = p => p.map(([x, y]) => [i * x, y])
        plaque(k % 2 ? b : trim, Q([
          [0, .39 - k * .366],
          [Math.abs(X) * .81, Y - 1.083],
          [Math.abs(X), Y],
          [Math.abs(X) * .89, Y - 1.93],
          [0, -.85 - k * .331]
        ]), 0, .348, brass)
        bar(a, [0, .23 - k * .383, .445], [X * .909, Y - .94, .445], .094, brass)
      }
      move(i * 2.18, 12.56, -.43, (o, t) => o.rotation.z = .168 * i * sin(t * 3.653))
    }
    oval(a, 0, 12.14, 0, 3.46, 4.46, 2.732, iron)
    for (let i of [-1, 1]) {
      const Q = p => p.map(([x, y]) => [i * x, y])
      plaque(L, Q([
        [.14, 11.97],
        [3.29, 12.91],
        [2.643, 10.59],
        [.21, 10.83]
      ]), 2.11, .71)
      plaque(E, Q([
        [.36, 11.469],
        [2.861, 12.394],
        [2.519, 11.56],
        [.911, 11.13]
      ]), 2.866, .081, glow)
      plaque(b, Q([
        [.33, 10.94],
        [2.91, 11.05],
        [2.856, 8.89],
        [1.08, 7.456],
        [1.37, 9.764]
      ]), 1.94, .95, brass)
      bar(trim, [0, 11.87, 2.982], [3.29 * i, 12.969, 2.593], .164, brass)
      ring(b, i * 3.019, 12.32, 1.74, .819, .166)
      gem(E, i * 3.019, 12.32, 1.74, .39, .77, .453, glow)
      strip(trim, [
        [i * 1.279, 14.69, 2.55],
        [i * 1.279, 12.944, 2.55],
        [i * 2.128, 14.106, 2.55],
        [i * 1.279, 14.69, 2.55]
      ], .074, bright)
    }
    gem(trim, 0, 12.71, 2.89, .671, 4.52, .369, brass)
    plaque(E, [
      [.934, 17.79],
      [-1.06, 13.645],
      [.07, 13.645],
      [-.68, 11.74],
      [1.224, 14.317],
      [.37, 14.317]
    ], 3.34, .12, glow)
  } else {
    for (let k = -6; k <= 6; k++) {
      let q = .2619 * k,
        s = sin(q),
        c = cos(q),
        h = 6.461 - .094 * abs(k)

      function blade(col, z, dist, w, r, m = brass) {
        return oval(col, h * s * dist, 11.122 + h * c * dist, z, w, r, .318, m).rotation.z = -q
      }
      blade(k % 2 ? a : W, -1, .56, .982, h * .62, enamel)
      blade(trim, -.731, .4, .077, h * .486)
      blade(trim, -.488, .927, .728, 1.411)
      blade(E, -.317, .941, .61, 1.171)
      blade(W, -.139, .963, .507, .864)
      blade(L, .035, .99, .376, .523)
      blade(b, .216, 1.013, .213, .232)
    }
    move(0, 0, 0, (o, t) => o.rotation.y = .176 * sin(t * 2.57))
    for (let k = 0; k < 13; k++) {
      let q = tau * k / 13
      oval(b, 2.77 * sin(q), 10.711 + 2.77 * cos(q), .53, .753, 1.781, .638).rotation.z = -q
      gem(trim, 2.661 * sin(q), 10.711 + 2.661 * cos(q), 1.14, .237, 1.089, .129, brass, -q)
    }
    oval(a, 0, 10.33, 1.309, 2.021, 2.842, 1.772)
    oval(W, 0, 12.193, 1.881, 1.205, 2.612, 1.091)
    oval(a, 0, 14.14, 2.395, 1.793, 1.539, 1.491)
    for (let i of [-1, 1]) {
      oval(white, i * .831, 14.295, 3.702, .484, .41, .123)
      eye(i * .793, 14.295, 3.836, .196)
      oval(E, i * 1.553, 10.89, 2.646, .522, 1.56, .318).rotation.z = .451 * i
    }
    gem(trim, 0, 13.622, 3.915, .598, .436, .939)
    for (let k = -1; k <= 1; k++) {
      bar(trim, [0, 15.22, 2.301], [k * .929, 16.8, 2.301], .087)
      gem(b, k * .929, 16.8, 2.301, .247, .502, .272, brass, -.501 * k)
    }
    ring(trim, 0, 10.957, 3.143, .634, .122)
    gem(E, 0, 10.957, 3.143, .421, .59, .397, glow)
  }

  for (let k = 0; k < 12; k++) {
    let q = k * tau / 12;
    bar(trim, [sin(q) * .9, 5.45, .9 * cos(q)], [1.55 * sin(q), 8.8, cos(q) * .76], .028)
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
    add(surface(40, 18, pick), style === 3 ? b : style === 4 ? '#e0deda' : style === 7 ? L : style === 10 ?
      W : '#c39159')
    let knot = V(x, .69, z)
    ball(W, x, .226, z, .072).scale.y = .26
    add(new T.CylinderGeometry(.09, .045, .10, 17), style === 3 ? L : W, x, .733, z)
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
    } {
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
  badge(0, .51, .926, .237, style === 1 ? accent : style === 3 ? a : style === 7 ? b : L)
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
  if ([2, 4, 7, 9, 10].includes(style)) {
    for (let i of [-1, 1]) {
      let x = i * 1.292
      bar(trim, [i * 1.12, 1.61, .711], [x, 1.61, .88], .019, brass)
      lantern(x, 1.61 - .72 * (style === 7 ? .443 : .34), .88, style === 7 ? .443 : .34)
      if (style === 7) {
        let warm = new T.PointLight('#ff9f47', .48, 1.78, 2)
        warm.position.set(x, 1.28, 1.04);
        root.add(warm)
      }
    }
  }

  for (let i of [-1, 1]) {
    if (style === 8 || style === 6) handLamp(i * 1.21, 1.29, .87, .18)
    if (style === 10 || style === 7 || style === 2) daisy(i * .59, .86, 1, .19)
    for (let j = 0; j < 4; j++) {
      let x = i * (.29 + j * .23)
      gem(j % 2 ? trim : E, x, .15, .94, .072, .146, .073, j % 2 ? bright : glow)
    }
  }

  batch(parts, root);
  parts.clear()
  // Pennants fixed to rear stanchions, clear of the touring passenger.
  const flags = []

  function pennant(i) {
    let geom = surface(22, 5, (u, v) => [u, v, 0])
    let ink = paper(512, 160)
    ink.fillStyle = style === 2 ? b : a;
    ink.fillRect(0, 0, 512, 160)
    ink.strokeStyle = trim;
    ink.lineWidth = 12;
    ink.strokeRect(9, 9, 494, 142)
    ink.fillStyle = style === 3 ? b : style === 4 ? L : trim;
    {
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
    glow.emissiveIntensity = .63 + .27 * sin(3.5 * t)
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
