import * as T from 'three'
import {
  RoundedBoxGeometry
} from 'three/addons/geometries/RoundedBoxGeometry.js'
const PI = Math.PI,
  TAU = PI * 2,
  {
    sin,
    cos
  } = Math,
  V = (...p) => new T.Vector3(...p)
const rnd = k => .5 + .5 * sin(351.791 * k + sin(145.01 * k) * 219.33)

function group(p, x = 0, y = 0, z = 0) {
  const q = new T.Group();
  p.add(q);
  q.position.set(x, y, z);
  return q
}
// Build indexed colour batches in local space. Only moving assemblies have separate pivots.
export function locomotive(g, style = 1) {
  const noir = style === 5,
    ice = style === 3,
    brassAge = style === 1,
    toy = style === 2
  const pick = (...a) => a[style - 1]
  const body = pick('#005761', '#327624', '#ef668b', '#310f22', '#1d31af')
  const line = pick('#ffce6a', '#e7ff62', '#f8fffc', '#ff5014', '#ffd464')
  const red = pick('#9d4414', '#c11107', '#4edcca', '#f22305', '#ca1327')
  const paint = pick('#042d36', '#122d25', '#934aaa', '#130b19', '#141439')
  const metal = pick('#ae5c2e', '#723522', '#b79bd6', '#651624', '#181642'),
    black = pick('#251815', '#1f1c13', '#6b2477', '#140b14', '#121425')
  const gold = pick('#fcaa37', '#ffb625', '#fffedf', '#ff8201', '#ffa920'),
    copper = pick('#c36d32', '#b73d0e', '#ff84a2', '#f32509', '#c81515'),
    steel = line
  const snow = '#fff7fc',
    cream = line,
    window = pick('#ffd767', '#ffda31', '#77fdfd', '#ff7606', '#6bf2ff')
  const wheelPaint = style === 3 ? red : body
  const shell = group(g),
    batches = [],
    moving = [],
    geoCache = new Map()
  // The board grain and hammer marks are synthesized in object space, so they
  // travel with the vehicles and stay fixed on the rotating wheels.
  function surface(wood) {
    const n = 256,
      data = new Uint8Array(n * n * 4)
    let seed = 1479
    for (let i = 0; i < n * n; i++) {
      const x = TAU * (i % n) / n,
        y = TAU * Math.floor(i / n) / n
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0
      const grain = (seed / 4294967296 - .5)
      const band = y * 19 + 1.9 * sin(x + 2 * sin(y)) + .9 * cos(3 * x + y)
      const value = wood ? 223 + 10 * sin(band) + 9 * sin(3 * band) + 7 * cos(6 * y + sin(x)) + grain * 13 :
        241 + 4 * sin(9 * y + cos(6 * x)) + 4 * sin(23 * y + sin(x * 7)) + grain * 12
      data[4 * i] = data[4 * i + 1] = data[4 * i + 2] = value;
      data[4 * i + 3] = 255
    }
    const tex = new T.DataTexture(data, n, n)
    tex.wrapS = tex.wrapT = T.RepeatWrapping
    tex.magFilter = T.LinearFilter;
    tex.generateMipmaps = true;
    tex.minFilter = T.LinearMipmapLinearFilter
    tex.needsUpdate = true;
    return tex
  }
  const patina = surface(toy)
  const materials = [
    [toy ? .61 : .32, toy ? .04 : .42],
    [toy ? .57 : .33, toy ? .08 : .77],
    [toy ? .51 : .24, toy ? .12 : .83],
    [.77, .02],
    [.32, .01],
    [.21, .04]
  ].map(([roughness, metalness], i) => {
    const m = new T.MeshStandardMaterial({
      vertexColors: true,
      roughness,
      metalness
    })
    if (i < 4) {
      m.map = patina;
      m.bumpMap = patina
      m.bumpScale = toy ? .012 : noir ? .005 : .0024
    }
    if (i === 2 && style !== 2 && style !== 3) {
      m.emissive.set(line);
      m.emissiveIntensity = style === 4 ? .813 : .178
    }
    if (i === 4) {
      m.emissive.set(window);
      m.emissiveIntensity = noir ? 1.45 : ice ? .96 : .36
    }
    if (i === 5) {
      m.emissive.set(window);
      m.emissiveIntensity = noir ? 5.2 : ice ? 3 : brassAge ? 2.3 : .77
    }
    return m
  })

  function assembly(p, x = 0, y = 0, z = 0) {
    const root = group(p, x, y, z);
    batches.push(root);
    return root
  }
  const enamel = assembly(shell)

  function part(p, geometry, color, x, y, z, k = 0) {
    const m = group(p, x, y, z)
    m.userData = {
      geometry,
      color: new T.Color(color),
      k
    };
    return m
  }

  function cache(key, fn) {
    if (!geoCache.has(key)) geoCache.set(key, fn())
    return geoCache.get(key)
  }

  function box(p, c, x, y, z, a, b, d, k = 0, r = 0) {
    const o = part(p, r ? new RoundedBoxGeometry(a, b, d, 1, r) : cache('b', () => new T.BoxGeometry()), c, x,
      y, z, k)
    if (!r) o.scale.set(a, b, d)
    return o
  }

  function ball(p, c, x, y, z, r, h = r, d = r, k = 0, n = 12) {
    const m = part(p, cache('s' + n, () => new T.SphereGeometry(1, n, Math.max(4, n >> 1))), c, x, y, z, k)
    m.scale.set(r, h, d);
    return m
  }

  function cylinder(p, c, x, y, z, r, h, axis = 'y', k = 1, n = 28, top = r) {
    const geo = cache('c' + n + ':' + top / r, () => new T.CylinderGeometry(top / r, 1, 1, n))
    const o = part(p, geo, c, x, y, z, k);
    o.scale.set(r, h, r)
    if (axis === 'x') o.rotation.z = -PI / 2
    if (axis === 'z') o.rotation.x = PI / 2
    return o
  }

  function ring(p, c, x, y, z, r, t, axis = 'z', k = 2, n = 40) {
    const m = part(p, cache([r, t, n].join('/'), () => new T.TorusGeometry(r, t, 7, n)), c, x, y, z, k)
    if (axis === 'x') m.rotation.y = PI / 2
    if (axis === 'y') m.rotation.x = PI / 2
    return m
  }

  function beam(p, c, a, b, r, k = 1, n = 10) {
    const u = V(...a),
      v = V(...b),
      d = v.clone().sub(u)
    const m = cylinder(p, c, ...u.add(v).multiplyScalar(.5).toArray(), r, d.length(), 'y', k, n)
    m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize())
    return m
  }

  function pipe(p, c, pts, r, k = 2) {
    return part(p, new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(q => V(...q))), 18, r, 8, false), c, 0,
      0, 0, k)
  }

  function merge(root) {
    root.updateMatrixWorld(true)
    const inv = root.matrixWorld.clone().invert(),
      v = V(),
      sets = new Map()
    root.traverse(o => {
      const {
        geometry: geo,
        color: c,
        k
      } = o.userData
      if (!geo) return
      if (!sets.has(k)) sets.set(k, [
        [],
        [],
        [],
        []
      ])
      const [P, N, C, I] = sets.get(k), offset = P.length / 3
      const m = inv.clone().multiply(o.matrixWorld),
        n = new T.Matrix3().getNormalMatrix(m)
      const a = geo.attributes
      for (let j = 0; j < a.position.count; j++) {
        v.fromBufferAttribute(a.position, j).applyMatrix4(m);
        P.push(v.x, v.y, v.z)
        v.fromBufferAttribute(a.normal, j).applyMatrix3(n).normalize();
        N.push(v.x, v.y, v.z)
        C.push(c.r, c.g, c.b)
      }
      for (let i = 0; i < (geo.index?.count ?? a.position.count); i++) I.push(offset + (geo.index ? geo
        .index.getX(i) : i))
    })
    root.clear()
    for (const [k, [P, N, C, I]] of sets) {
      const geo = new T.BufferGeometry()
      for (const [name, b] of [
          ['position', P],
          ['normal', N],
          ['color', C]
        ]) geo.setAttribute(name, new T.Float32BufferAttribute(b, 3))
      if (k < 4) {
        const uv = new Float32Array(2 * P.length / 3)
        for (let i = 0, j = 0; i < P.length; i += 3) {
          uv[j++] = (P[i] + P[i + 2] * .37) * (toy ? .48 : .71)
          uv[j++] = (P[i + 1] - .66 * P[i + 2]) * (toy ? 1.38 : .79)
        }
        geo.setAttribute('uv', new T.BufferAttribute(uv, 2))
      }
      geo.setIndex(I)
      const m = new T.Mesh(geo, materials[k]);
      root.add(m)
      m.castShadow = k < 4;
      m.receiveShadow = true
    }
  }
  const sides = [-1, 1],
    axles = [-4, -5.9, -7.8],
    cy = 2.39
  const A = enamel

  function label(txt, x, y, z, w, h, angle = 0, base = black, colour = line) {
    const el = document.createElement('canvas');
    el.width = 768;
    el.height = 192
    const q = el.getContext('2d')
    q.fillStyle = base;
    q.fillRect(0, 0, 768, 192)
    q.strokeStyle = colour;
    q.lineWidth = 6;
    q.strokeRect(9, 9, 750, 174)
    q.fillStyle = colour;
    q.font = 'bold 125px Georgia,serif';
    q.textAlign = 'center';
    q.textBaseline = 'middle';
    q.fillText(txt, 384, 104, 695)
    const map = new T.CanvasTexture(el);
    map.colorSpace = T.SRGBColorSpace;
    map.anisotropy = 4
    const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshStandardMaterial({
      map,
      roughness: .39,
      metalness: .29
    }))
    shell.add(m);
    m.position.set(x, y, z);
    m.rotation.y = angle
  }
  // Bar frames, walking board and lined lagging.
  box(A, black, -5.11, 1.199, 0, 9.233, .418, 1.274, 1)
  box(A, paint, -5.09, 1.414, 0, 9.174, .112, 2.58, 0, .027)
  box(A, line, -5.09, 1.396, 0, 9.18, .024, 2.592, 2)
  cylinder(A, body, -5.348, cy, 0, .887, 5.38, 'x', 0, 56)
  cylinder(A, paint, -1.861, cy, 0, .908, 1.792, 'x', 1, 56)
  box(A, paint, -1.855, 1.671, 0, 1.739, .438, 1.42, 1, .061)
  cylinder(A, body, -7.417, cy, 0, .977, .949, 'x', 0, 48)
  for (let j = 0; j < 7; j++) {
    const x = -2.85 - .808 * j,
      r = j === 6 ? .997 : .911
    cylinder(A, brassAge ? gold : paint, x, cy, 0, r, brassAge ? .135 : .068, 'x', brassAge ? 2 : 0, 52)
    for (const s of sides) cylinder(A, line, x + s * (brassAge ? .067 : .034), cy, 0, r + .003, .012, 'x', 2,
      52)
  }
  for (const s of sides) {
    if (!toy) {
      for (let j = 0; j < 11; j++) {
        const a = -.911 + j * .183
        for (const x of [-1.174, -2.592])
          ball(A, metal, x, cy + .909 * sin(a), s * .909 * cos(a), .031, .031, .031, 1, 8)
      }
      // Driver's privilege badge. Eight polished rays on vitreous enamel.
      const x = -1.894,
        y = 2.283
      cylinder(A, gold, x, y, s * .914, .276, .058, 'z', 2)
      cylinder(A, body, x, y, s * .948, .248, .034, 'z')
      ring(A, line, x, y, s * .973, .216, .012, 'z', 2, 22)
      for (let j = 0; j < 4; j++) box(A, line, x, y, s * .982, .026, .384, .018, 2).rotation.z = j * PI / 4
      cylinder(A, gold, x, y, s * 1.001, .082, .043, 'z', 2, 10)
      for (let j = 0; j < 3; j++)
        for (const wing of sides)
          box(A, gold, x + .308 * wing, y + .089 - .056 * j, s * .922, .341 - .079 * j, .023, .027, 2)
    }
    box(A, metal, -5.041, .933, .558 * s, 9.09, .289, .109, 1)
    for (let j = 0; j < 23; j++) cylinder(A, steel, -.861 - .386 * j, 1.432, s * 1.297, .022, .017, 'z', 1, 7)
    for (let i = 0; i < 6; i++) {
      const x = -1.22 - i * 1.17
      beam(A, metal, [x, 2.712, .756 * s], [x, 2.712, .982 * s], .034)
      ball(A, gold, x, 2.712, .981 * s, .047, .047, .047, 2, 8)
    }
    pipe(A, brassAge ? gold : steel, [
      [-7.87, 2.712, .98 * s],
      [-4.5, 2.712, .98 * s],
      [-1.486, 2.712, .98 * s],
      [-1.176, 2.687, .948 * s],
      [-1.09, 2.577, .794 * s]
    ], .023)
    for (let j = 0; j < (brassAge ? 4 : 2); j++) {
      const h = 1.72 + .115 * j,
        z = s * (.954 + .058 * j)
      pipe(A, j % 2 ? gold : copper, [
        [-7.87, h + .41, z],
        [-7.138, h, z],
        [-3.65, h, z],
        [-3.116, h - .042, z],
        [-2.356, h - .412, z]
      ], brassAge ? .046 : .029)
      for (const x of [-7.01, -5.76, -4.58, -3.66]) cylinder(A, line, x, h, z, .057, .071, 'x', 2, 12)
    }
    for (const x of axles) {
      const arc = part(A, new T.TorusGeometry(.909, .066, 8, 28, 2.03), body, x, .875, 1.023 * s)
      arc.rotation.z = .555
      part(A, new T.TorusGeometry(.927, .021, 6, 28, 2.03), line, x, .875, 1.082 * s, 2).rotation.z = .555
    }
    box(A, body, -1.984, .865, 1.029 * s, 1.277, .645, .421, 0, .125)
    for (const x of [-1.339, -2.597]) cylinder(A, metal, x, .867, s * 1.037, .279, .12, 'x', 1, 24)
    for (let j = 0; j < 4; j++) box(A, metal, -2.374 + .26 * j, .877, 1.247 * s, .031, .494, .021, 1)
  }
  // Smokebox, lock, hinged ring, lamp housings.
  for (const [x, r, c, k] of [
      [-.988, .934, metal, 1],
      [-.926, .875, brassAge ? gold : steel, 2],
      [-.872, .813, black, 1]
    ])
    cylinder(A, c, x, cy, 0, r, .079, 'x', k, 64)
  ball(A, paint, -.853, cy, 0, .153, .773, .773, 1, 48)
  ring(A, gold, -.77, cy, 0, .659, .022, 'x')
  for (let i = 0; i < 26; i++) {
    let a = i * TAU / 26
    cylinder(A, i % 2 ? steel : gold, -.839, cy + .82 * cos(a), .82 * sin(a), .029, .068, 'x', 2, 7)
  }
  for (const s of sides) {
    box(A, metal, -.666, cy + s * .29, .427, .079, .078, .603, 1, .028)
    cylinder(A, gold, -.655, cy + s * .29, .702, .067, .217, 'y', 2, 12)
  }
  ring(A, gold, -.571, cy, 0, .194, .027, 'x')
  cylinder(A, gold, -.638, cy, 0, .084, .29, 'x', 2, 12)
  for (let j = 0; j < 3; j++) box(A, steel, -.565, cy, 0, .032, .042, .38, 1).rotation.x = j * PI / 3
  const number = toy ? 'Nº 05' : ice ? '2 1 7' : brassAge ? 'Nº 47' : noir ? '0 9 3' : '1 8 7 2'
  label(number, -.673, 2.824, 0, .618, .162, PI / 2)

  function lamp(x, y, z, r) {
    cylinder(A, black, x, y, z, r * 1.138, .26, 'x')
    cylinder(A, gold, x + .126, y, z, r * 1.11, .112, 'x', 2, 30)
    ball(A, window, x + .181, y, z, .071, r * .908, r * .908, 5, 22)
    ring(A, gold, x + .185, y, z, r, .022, 'x', 2, 28)
    box(A, black, x, y - r - .058, z, .16, .173, .091)
    cylinder(A, paint, x, y + r + .058, z, r * .49, .125, 'y', 1, 10)
  }
  for (const s of sides) lamp(-.552, 1.694, s * .925, .137)
  if (noir || ice || brassAge) lamp(-.862, 3.531, 0, brassAge ? .303 : .206)
  box(A, red, -.489, 1.194, 0, .213, .432, 2.696, 0, .039)
  for (const s of sides) {
    for (const z of [.16, .49, 1.142, 1.24])
      for (const y of [1.068, 1.321]) cylinder(A, metal, -.365, y, z * s, .029, .062, 'x', 1, 7)
    cylinder(A, black, -.259, 1.173, .865 * s, .113, .348, 'x')
    cylinder(A, metal, -.084, 1.173, .865 * s, .223, .126, 'x')
    ball(A, paint, -.029, 1.173, .865 * s, .026, .206, .206, 1, 20)
  }
  for (let j = 0; j < 3; j++) ring(A, steel, -.265, .948 - .126 * j, 0, .102, .033, j % 2 ? 'x' : 'z', 1, 16)
  if (ice) {
    for (const s of sides) {
      const plow = group(A, -.319, .553, s * .641);
      plow.rotation.y = -s * .491
      box(plow, red, 0, 0, 0, .155, .848, 1.521, 0, .036).rotation.z = .254
      for (let j = -2; j < 3; j++) box(plow, line, .084, 0, j * .258, .025, .77, .046, 2).rotation.z = .254
      box(plow, steel, .13, -.381, 0, .146, .125, 1.55, 1)
      box(plow, snow, -.087, .421, 0, .168, .087, 1.51, 3, .032)
    }
  }
  // Turned stack, steam dome, safety valves, whistle.
  const sx = -1.852,
    top = toy ? 4.184 : brassAge ? 4.21 : 4.126
  cylinder(A, paint, sx, 3.267, 0, .426, .242, 'y', 1, 38, .275)
  cylinder(A, paint, sx, 3.621, 0, .264, .726, 'y', 1, 40, toy ? .451 : .292)
  cylinder(A, brassAge ? copper : gold, sx, 3.919, 0, toy ? .428 : .29, .196, 'y', 2, 40, toy ? .496 : .372)
  cylinder(A, paint, sx, 4.036, 0, toy ? .483 : .361, .172, 'y', 1, 40)
  ring(A, gold, sx, top - .039, 0, toy ? .477 : .362, .044, 'y')
  cylinder(A, black, sx, 4.129, 0, toy ? .474 : .335, .025, 'y', 3, 36)
  for (const x of [-4.546, -6.617]) {
    const r = x < -5 ? .27 : .402,
      c = x < -5 || brassAge ? gold : body
    cylinder(A, c, x, 3.426, 0, r, .434, 'y', 0, 32)
    ball(A, c, x, 3.638, 0, r, .253, r, 0, 28)
    cylinder(A, gold, x, 3.302, 0, r + .043, .097, 'y', 2)
    if (x < -5)
      for (const s of sides) cylinder(A, gold, x, 3.891, .119 * s, .081, .267, 'y', 2)
  }
  for (let i = 0; i < 3; i++) cylinder(A, gold, -7.252 + .168 * i, 3.692, 0, .055, .621 - i * .117, 'y', 2,
    14)
  // Arched coach roofs, overlapping cover strips and projecting eaves.
  function roof(p, x, y, length, w, c) {
    const a = group(p, x, y, 0)
    for (let j = -5; j <= 5; j++) {
      const z = j * w / 11,
        h = -.226 * (2 * z / w) ** 2
      box(a, c, 0, h, z, length, .119, w / 10.38, 1).rotation.x = 1.808 * z / (w * w)
      if (ice) box(a, snow, 0, h + .099, z, length + .016, .148, w / 9.9, 3, .036).rotation.x = 1.808 * z / (
        w * w)
    }
    for (const s of sides) box(a, line, 0, -.212, s * w * .498, length, .06, .042, 2)
  }
  box(A, body, -8.818, 1.978, 0, 2.147, 1.204, 2.504, 0, .039)
  box(A, paint, -8.822, 2.382, 0, 2.138, .101, 2.53)
  box(A, body, -7.879, 3.113, 0, .176, 1.549, 2.488)
  box(A, black, -9.614, 2.874, 0, .138, 1.263, 2.161)
  for (const s of sides) {
    const z = 1.236 * s
    for (const x of [-7.956, -8.644, -9.54]) box(A, body, x, 3.09, z, .117, 1.606, .122)
    for (const y of [2.537, 3.679]) box(A, body, -8.806, y, z, 2.166, .186, .116)
    for (const x of [-8.312, -9.066]) {
      box(A, gold, x, 3.106, z, .633, 1.029, .121, 2, .083)
      box(A, noir || ice ? window : '#354a4d', x, 3.106, z, .546, .952, .148, noir || ice ? 4 : 1, .072)
      box(A, body, x, 3.261, z * 1.067, .567, .041, .047)
    }
    for (const y of [1.771, 2.298, 3.719]) box(A, line, -8.809, y, s * 1.307, 2.072, .031, .03, 2)
    for (const x of [-8.003, -9.523]) box(A, line, x, 2.034, s * 1.267, .021, .536, .031, 2)
    for (const x of [-9.787, -9.392]) beam(A, gold, [x, 1.391, 1.318 * s], [x, 2.677, 1.318 * s], .023, 2)
    for (const x of [-9.753, -9.263]) beam(A, metal, [x, .423, 1.182 * s], [x, 1.391, 1.182 * s], .034, 1)
    for (let j = 0; j < 3; j++) box(A, metal, -9.504, .464 + j * .344, s * 1.14, .63, .068, .342, 1)
    ring(A, gold, -7.75, 3.365, .749 * s, .299, .034, 'x')
    cylinder(A, window, -7.769, 3.365, .749 * s, .298, .042, 'x', 4, 28)
    label(number, -8.774, 2.027, s * 1.317, .922, .263, s > 0 ? 0 : PI)
  }
  roof(A, -8.862, 4.011, 2.509, 2.793, paint)
  // One axle assembly rendered by a shared prototype for each rim diameter.
  function wheels(xs, r, drive = false) {
    const wheel = group(shell)
    cylinder(wheel, black, 0, 0, 0, r * .119, 1.906, 'z', 1, 14)
    for (const s of sides) {
      const z = .755 * s
      const rim = new T.Shape();
      rim.absarc(0, 0, r, 0, TAU, false)
      const hole = new T.Path();
      hole.absarc(0, 0, r * .828, 0, TAU, true);
      rim.holes.push(hole)
      part(wheel, new T.ExtrudeGeometry(rim, {
        depth: .147,
        bevelEnabled: false,
        curveSegments: drive ? 22 : 12
      }), steel, 0, 0, z - .0735, 1)
      ring(wheel, black, 0, 0, s * .686, r - .002, .029, 'z', 1, drive ? 44 : 22)
      ring(wheel, wheelPaint, 0, 0, s * .837, r * .858, .034, 'z', 0, drive ? 44 : 22)
      for (let j = 0; j < (drive ? 9 : 5); j++) box(wheel, wheelPaint, 0, 0, z, r * .088, r * 1.717, .103)
        .rotation.z = j * PI / (drive ? 9 : 5)
      cylinder(wheel, wheelPaint, 0, 0, z, .201, .268, 'z', 0, 18)
      cylinder(wheel, metal, 0, 0, .911 * s, .133, .079, 'z', 1, 14)
      cylinder(wheel, gold, 0, 0, .961 * s, .073, .052, 'z', 2, 8)
      if (drive) {
        const cp = group(wheel);
        cp.rotation.z = s === 1 ? 0 : PI / 2
        cylinder(cp, steel, .317, 0, s * .952, .113, .303, 'z', 1, 22)
        box(cp, wheelPaint, .185, 0, .869 * s, .397, .211, .115, 0, .028)
        part(cp, new T.TorusGeometry(.592, .104, 6, 14, 1.365), metal, 0, 0, z, 1).rotation.z = PI - .681
      }
    }
    merge(wheel)
    for (const [i, x] of xs.entries()) {
      const w = i ? wheel.clone() : wheel;
      shell.add(w);
      w.position.set(x, r, 0)
      moving.push(d => {
        w.rotation.z = -d / r
      })
    }
  }
  wheels(axles, .875, true)
  wheels([-1.275, -2.595], .522)
  for (const s of sides) {
    const bar = assembly(shell, 0, 0, s * 1.065),
      shaft = assembly(shell, 0, 0, s * 1.152),
      piston = assembly(shell, 0, .875, s * 1.151)
    box(bar, steel, -5.9, 0, 0, 3.81, .12, .079, 1, .02)
    box(bar, red, -5.9, 0, .041 * s, 3.81, .031, .01)
    for (const x of axles) {
      cylinder(bar, metal, x, 0, 0, .127, .118, 'z', 1, 20)
      cylinder(bar, gold, x, 0, s * .066, .084, .041, 'z', 2, 8)
    }
    const len = 2.86
    box(shaft, steel, len / 2, 0, 0, len, .117, .075, 1, .023)
    box(shaft, metal, len / 2, 0, .041 * s, len - .414, .036, .019, 1)
    for (const x of [0, len]) {
      cylinder(shaft, metal, x, 0, 0, .124, .103, 'z', 1, 16)
      cylinder(shaft, line, x, 0, .068 * s, .079, .065, 'z', 2, 8)
    }
    cylinder(piston, steel, .61, 0, 0, .058, 1.22, 'x', 1, 13)
    box(piston, metal, 0, 0, 0, .248, .189, .14, 1, .028)
    moving.push(d => {
      const a = -d / .875 + (s === 1 ? 0 : PI / 2),
        x = .317 * cos(a),
        y = .317 * sin(a)
      bar.position.set(x, .875 + y, s * 1.065)
      shaft.position.set(-5.9 + x, .875 + y, s * 1.152)
      shaft.rotation.z = -Math.asin(y / len)
      piston.position.x = shaft.position.x + Math.sqrt(len * len - y * y)
    })
  }
  // Coal bunker with a lined inset and a raised relief insignia.
  const tender = assembly(shell)
  box(tender, metal, -13.01, 1.028, 0, 5.427, .32, 2.198, 1)
  box(tender, body, -13.01, 1.985, 0, 5.396, 1.697, 2.452, 0, .089)
  box(tender, paint, -13.01, 2.891, 0, 5.444, .186, 2.561, 0, .026)
  box(tender, black, -13.01, 2.966, 0, 4.977, .209, 2.214, 3)
  const coal = new T.IcosahedronGeometry(.217, 0)
  for (let i = 0; i < 119; i++) {
    const x = 4.8 * (rnd(i) - .5),
      z = 1.871 * (rnd(i + 753) - .5)
    const c = part(tender, coal, i % 3 ? black : metal, -13.01 + x, 3.18 - .169 * z * z + .124 * rnd(i + 5),
      z, 3)
    c.rotation.set(i, 4 * i, 2 * i)
  }
  wheels([-10.898, -13, -15.12], .56)
  for (const s of sides) {
    for (const y of [1.352, 2.622]) box(tender, line, -13.01, y, 1.238 * s, 4.98, .03, .027, 2)
    for (const x of [-10.531, -15.489]) box(tender, line, x, 1.987, 1.237 * s, .028, 1.272, .028, 2)
    for (let j = 0; j < 14; j++) cylinder(tender, steel, -10.503 - .381 * j, 1.233, 1.246 * s, .031, .044,
      'z', 1, 7)
    for (const x of [-10.898, -13, -15.12]) {
      box(tender, paint, x, .869, 1.044 * s, 1.247, .105, .139, 1)
      box(tender, metal, x, .583, 1.046 * s, .253, .428, .129, 1)
    }
    for (let j = 0; j < 3; j++) box(tender, gold, -13.01, 1.854 + j * .122, s * 1.264, 1.643 + j * .339, .053,
      .032, 2)
    cylinder(tender, gold, -13.01, 1.97, s * 1.308, .494, .076, 'z', 2)
    cylinder(tender, body, -13.01, 1.97, s * 1.353, .423, .052, 'z', 0)
    for (let j = 0; j < 4; j++) box(tender, line, -13.01, 1.97, 1.382 * s, .045, .736, .033, 2).rotation.z =
      j * PI / 4
    cylinder(tender, gold, -13.01, 1.97, 1.417 * s, .175, .054, 'z', 2)
  }
  for (const x of [-10.068, -16.021, -28.384]) box(A, black, x, 1.082, 0, 1.466, .156, .66, 1)
  const carriage = group(shell),
    wood = body
  box(carriage, black, 0, 1.028, 0, 11.922, .293, 2.354, 1)
  box(carriage, wood, 0, 2.376, 0, 11.903, 2.392, 2.594, 0, .082)
  box(carriage, cream, 0, 2.818, 0, 11.84, 1.316, 2.604)
  for (const s of sides) {
    for (let i = 0; i < 11; i++) {
      const x = -5.312 + i * 1.058
      box(carriage, wood, x, 2.799, 1.316 * s, .934, 1.194, .074, 0, .077)
      box(carriage, noir || ice ? window : toy ? '#482424' : '#29404b', x, 2.8, 1.341 * s, .797, 1.017, .067,
        noir || ice ? 4 : 1, .054)
      box(carriage, wood, x, 3.113, 1.381 * s, .812, .051, .032)
      box(carriage, wood, x, 2.8, 1.381 * s, .048, 1.015, .032)
      box(carriage, paint, x, 1.715, 1.301 * s, .926, .559, .031)
      box(carriage, wood, x, 1.715, 1.326 * s, .864, .489, .036)
    }
    for (const y of [1.315, 2.115, 3.466]) box(carriage, gold, 0, y, 1.325 * s, 11.844, .054, .059, 2)
    for (const x of [-4.28, 4.28]) box(carriage, metal, x, .686, 1.011 * s, 2.756, .206, .194, 1)
  }
  roof(carriage, 3e-5, 3.808, 12.004, 2.748, metal)
  for (let j = -3; j <= 3; j++) cylinder(carriage, metal, j * 1.404, 3.93, 0, .146, .191, 'y', 1, 12)
  merge(carriage)
  for (const [j, x] of [-22.22, -34.556].entries()) {
    const car = j ? carriage.clone() : carriage;
    shell.add(car);
    car.position.x = x
    wheels([-5.143, -3.327, 3.327, 5.143].map(q => x + q), .506)
  }

  if (brassAge) {
    for (const s of sides) {
      const vents = assembly(shell, -4.673, 2.718, 1.061 * s)
      cylinder(A, metal, -4.673, 2.718, .947 * s, .781, .259, 'z', 1, 46)
      ring(A, gold, -4.673, 2.718, 1.145 * s, .736, .081)
      for (let i = 0; i < 17; i++) {
        const a = TAU * i / 17
        box(vents, copper, .412 * cos(a), .412 * sin(a), .045 * s, .493, .117, .117, 2, .021).rotation.z = a +
          .427
        cylinder(A, line, -4.673 + .74 * cos(a), 2.718 + .74 * sin(a), 1.231 * s, .033, .046, 'z', 2, 7)
      }
      cylinder(vents, gold, 0, 0, .076 * s, .239, .243, 'z', 2)
      cylinder(vents, window, 0, 0, .207 * s, .109, .076, 'z', 5)
      moving.push(d => vents.rotation.z = -2.7 * d)
      for (const [j, x] of [-6.011, -6.823].entries()) {
        const gear = assembly(shell, x, 2.653, 1.118 * s)
        ring(gear, gold, 0, 0, 0, .344, .052)
        cylinder(gear, metal, 0, 0, 0, .266, .065, 'z', 1)
        cylinder(gear, copper, 0, 0, 0, .138, .167, 'z', 2)
        for (let i = 0; i < 18; i++) {
          const a = TAU * i / 18
          box(gear, gold, .384 * cos(a), .384 * sin(a), 0, .093, .071, .118, 2).rotation.z = a
          if (i % 3 === 0) box(gear, gold, .219 * cos(a), .219 * sin(a), s * .051, .251, .053, .061, 2)
            .rotation.z = a
        }
        moving.push(d => gear.rotation.z = (j ? 1 : -1) * d * 2.91 + j * .172)
      }
      pipe(A, copper, [
        [-7.7, 3.22, .816 * s],
        [-6.613, 3.472, .865 * s],
        [-5.531, 3.51, .828 * s],
        [-4.91, 3.383, .823 * s]
      ], .083)
    }
  }
  if (ice) {
    for (let j = 0; j < 9; j++) ball(A, snow, -2.86 - .51 * j, 3.258, 0, .609, .131, .457, 3)
    for (const s of sides)
      for (let j = 0; j < 17; j++) ball(A, snow, -.88 - .49 * j, 1.492, 1.147 * s, .372, .081, .159, 3, 8)
    box(tender, snow, -13.13, 3.129, 0, 5.37, .232, 2.5, 3, .095)
  }
  if (toy) {
    for (let j = 0; j < 6; j++) {
      const x = -3.22 - .803 * j
      for (const s of sides) {
        for (let k = 0; k < 3; k++) box(A, k === 1 ? line : red, x, 2.334 + .154 * k, .883 * s, .44 - .076 *
          k, .078, .052, 3, .022)
        cylinder(A, cream, x, 2.312, .938 * s, .077, .046, 'z', 3, 10)
      }
    }
    for (const s of sides) {
      for (let i = 0; i < 4; i++) {
        const x = -.95 - i * .419
        cylinder(A, red, x, 2.25, .931 * s, .131, .075, 'z', 3, 15)
        cylinder(A, line, x, 2.25, .984 * s, .077, .065, 'z', 3, 12)
      }
    }
  }
  // The boiler and the leading crest both follow the striking motif of the world.
  if (style === 1) {
    let face = assembly(shell, -.461, 2.39, 0)
    cylinder(A, gold, -.539, 2.39, 0, .77, .097, 'x', 2, 52)
    cylinder(A, paint, -.481, 2.39, 0, .718, .034, 'x', 0, 52)
    for (let i = 0; i < 12; i++) box(A, line, -.444, 2.39 + .615 * cos(i * PI / 6), .615 * sin(i * PI / 6),
      .031, .142, .051, 2).rotation.x = i * PI / 6
    box(face, line, .044, .26, 0, .028, .632, .045, 2)
    box(face, gold, .046, -.034, .155, .045, .089, .451, 2)
    cylinder(face, gold, .071, 0, 0, .089, .09, 'x', 2, 16)
    moving.push(d => face.rotation.x = -1.365 * d)
  }
  if (style === 2) {
    for (let i = 0; i < 3; i++) {
      let X = [-1.85, -4.56, -6.62][i],
        y = [4.03, 3.7, 3.91][i],
        r = [.73, .659, .56][i]
      let p = group(A, X, y, 0)
      ball(p, cream, 0, 0, 0, r, r * .218, r, 3, 24)
      ball(p, red, 0, r * .208, 0, r * .995, r * .48, r * .98, 0, 22)
      for (let n = 0; n < 13; n++) {
        let u = n * .473,
          rho = .86 + .037 * cos(3 * u)
        ball(p, cream, r * rho * cos(u), r * .451, r * rho * sin(u), .109, .073, .107, 3)
      }
    }
  }
  for (const a of sides) {
    if (style === 3) {
      for (let i = 0; i < 7; i++) {
        let x = -2.891 - i * .805
        for (let j = 0; j < 7; j++) {
          let y = 1.57 + .219 * j,
            z = Math.sqrt(Math.max(.01, .889 ** 2 - (y - 2.39) ** 2))
          ball(A, (j + i) % 2 ? red : line, x, y, z * a, .099, .131, .106, 3, 14)
        }
      }
    }
    if (style === 4 || style === 5) {
      for (let i = 0; i < 9; i++) {
        let x = -3.03 - i * .452,
          y = 2.59 + .131 * i,
          z = a * (1.015 + .066 * sin(i))
        let wing = group(A, x, y, z);
        wing.rotation.z = -.506 - i * .053
        let w = .712 + i * .136
        ball(wing, style === 4 ? gold : line, -.401 * w, .168, 0, w * .61, .21, .061, 2, 18)
        ball(wing, style === 4 ? (i % 2 ? red : paint) : [red, window, body][i % 3], -.401 * w, .166, .053 *
          a, w * .59, .167, .041, style === 4 ? 0 : 3, 14)
      }
    }
  }
  for (const b of batches) merge(b)
  const tick = (t, d) => {
    for (const update of moving) update(d)
  }
  tick(0, 0)
  return {
    tick,
    chimney: [sx, top, 0]
  }
}
