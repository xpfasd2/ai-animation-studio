import * as T from 'three'
const tau = Math.PI * 2,
  {
    sin,
    cos,
    exp,
    abs
  } = Math
// Rails are laid on the X axis. All decorations move under the running plane.
export function viaduct(bridge, S, train) {
  const [beam, rail, light, ground, walnut, edge] = [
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
  ][S - 1]
  const bins = new Map(),
    jobs = [],
    obj = new T.Object3D(),
    V = (...a) => new T.Vector3(...a)
  const solid = new T.MeshStandardMaterial({
    roughness: .42,
    metalness: .21
  })
  const metal = new T.MeshStandardMaterial({
    roughness: .29,
    metalness: .63
  })
  const lit = new T.MeshBasicMaterial({
    toneMapped: false
  })
  const cube = new T.BoxGeometry(1, 1, 1),
    ball = new T.SphereGeometry(1, 9, 6)
  const tube = new T.CylinderGeometry(1, 1, 1, 8),
    gem = new T.OctahedronGeometry(1)
  const droplet = new T.IcosahedronGeometry(1, 0),
    paint = new T.Color();
  const ring = new T.TorusGeometry(1, .17, 6, 20)

  function add(geo, m, c, x, y, z, w, h = w, d = w, angle = 0, motion = 0, pivot = x) {
    const key = geo.id + '-' + m.id
    if (!bins.has(key)) bins.set(key, {
      geo,
      m,
      items: []
    })
    const q = {
      x,
      y,
      z,
      w,
      h,
      d,
      angle,
      c: new T.Color(c),
      motion,
      pivot
    }
    bins.get(key).items.push(q);
    return q
  }

  function rod(c, x1, y1, x2, y2, z, r, m = solid, mode = 0, pivot = x1) {
    return add(tube, m, c, (x1 + x2) / 2, (y1 + y2) / 2, z, r, Math.hypot(x2 - x1, y2 - y1), r, -Math.atan2(
      x2 - x1, y2 - y1), mode, pivot)
  }

  function path(color, fn, z, r, m = lit) {
    let points = []
    for (let k = 0; k <= 1080; k++) {
      const x = k * .2 - 108
      points.push(V(x, fn(x), z))
    }
    const g = new T.TubeGeometry(new T.CatmullRomCurve3(points), 1080, r, 6)
    add(g, m, color, 0, 0, 0, 1)
  }
  for (let sign of [-1, 1]) {
    const z = .7175 * sign
    add(cube, metal, rail, 0, -.045, z, 216, .09, .122)
    add(cube, solid, ground, 0, -.117, z, 216, .08, .082)
    add(cube, lit, light, 0, -.104, z + sign * .053, 216, .025, .024)
  }
  for (let j = -135; j < 135; j++) {
    let x = j * .8 + .4
    add(cube, solid, ground, x, -.242, 0, .52, .171, 2.57)
    for (let k of [-1, 1]) {
      add(cube, lit, j % 3 ? beam : light, x, -.233, k * 1.304, .34, .075, .054, 0, 1)
      add(cube, metal, rail, x, -.157, k * .94, .09, .07, .117)
    }
  }

  const hex = new T.TorusGeometry(1, .134, 5, 6)
  const P = new T.ConeGeometry(1, 1, 4)
  const ink = '#180e22',
    cream = '#fff6ce'
  for (let i of [-1, 1]) path(beam, x => -.45 + .048 * sin(x * 2.34), 1.09 * i, .111, solid)
  if (S === 2 || S === 3 || S === 10)
    for (let j = 0; j < 3; j++) {
      path([rail, light, edge][j], x => -1.28 + .46 * sin(x * 1.67 + j * 1.42), 1.43 - j * .16, .119, j % 2 ?
        lit : solid)
    }
  for (let j = -33; j <= 33; j++) {
    let x = 3.2 * j
    for (let k = 0; k < 4; k++) add(gem, lit, k % 2 ? light : edge, x + .77 * k, -3.05 + .81 * sin(x + k *
      3.33), .8, .047, .138, .056, 0, 5)
    if (S === 1) {
      for (let n of [-1, 1]) {
        for (let k = 0; k < 5; k++) add(cube, k === 4 ? metal : solid, !k || k === 4 ? beam : k % 2 ? rail :
          light, x + n * .746, -.698 - .111 * k, 0, 1.55, .119, 2.73, .259 * n, 2, x)
        for (let k = 0; k < 3; k++) add(droplet, solid, cream, x + n * (.529 + k * .29), -1.971 + .189 * k,
          1.01, .201, .775, .133, .53 * n, 2, x)
      }
      add(cube, solid, '#b72112', x, -1.916, 1.11, .192, 1.61, .087, -.083, 2, x)
      add(gem, lit, light, x, -1.29, 1.423, .179, .33, .146, 0, 2, x)
    } else if (S === 2) {
      add(ball, solid, rail, x, -1.53, .27, 1.24, .86, 1.37)
      add(ring, solid, beam, x, -1.53, 1.54, .494, .494, .56)
      for (let k = -3; k <= 3; k++) {
        let q = k * .49
        add(ball, solid, k % 2 ? edge : '#ffe0eb', x + .716 * sin(q), -2.9 + .66 * cos(q), 1.71, .238, .745,
          .121, -q, 2, x)
      }
      add(ball, lit, light, x, -2.56, 1.89, .371, .154, .135, 0, 2, x)
    } else if (S === 3) {
      for (let k = 0; k < 12; k++) {
        let X = x + k * .262,
          h = .542 + 1.96 * (.5 + .5 * sin(X * 1.96))
        add(cube, solid, beam, X, -.62 - h * .5, .04, .247, h, 2.112, 0, 4)
        add(cube, lit, k % 3 ? rail : light, X, -.62 - h, 1.116, .158, .391, .131, 0, 4)
      }
      add(hex, lit, light, x, -1.17, 1.756, .654, .654, .657, 0, 6)
      add(gem, lit, edge, x, -1.17, 1.757, .264, .485, .264, 0, 1)
    } else if (S === 4) {
      add(P, metal, beam, x, -1.741, 0, 1.783, 2.59, 1.79, Math.PI)
      for (let k = 0; k < 4; k++) add(cube, metal, k % 2 ? rail : light, x, -.687 - k * .35, .12, 3.02 - .48 *
        k, .111, 2.871 - k * .46)
      add(ring, metal, light, x, -1.041, 1.582, .58, .58, .674)
      add(ball, lit, edge, x, -1.04, 1.59, .461, .461, .121, 0, 1)
      for (let k of [-1, 1])
        for (let n = 0; n < 4; n++) {
          add(gem, metal, n % 2 ? light : rail, x + k * (.61 + n * .201), -1.795 + .2 * n, 1.492, .218, .624,
            .21, -k * .726, 2, x)
        }
    } else if (S === 5) {
      for (let i of [-1, 1]) {
        add(gem, solid, rail, x + .871 * i, -1.11, .49, .42, 1.022, .87, -1.031 * i, 2, x)
        add(gem, solid, beam, x + .621 * i, -1.47, 1.198, .287, .776, .24, -1.013 * i, 2, x)
      }
      add(gem, solid, rail, x, -1.632, .78, .763, .728, .992, 0, 2, x)
      rod(light, x, -1.66, x, -3.16, 1.18, .038, metal)
      add(gem, metal, light, x, -3.22, 1.18, .167, .385, .17, 0, 3)
    } else if (S === 6) {
      for (let k = -2; k <= 2; k++) add(ball, solid, k % 2 ? beam : '#ff6514', x + .288 * k, -1.358, .369,
        .476, .978 - .066 * k * k, 1.031, 0, 2, x)
      add(tube, solid, ground, x, -.47, .31, .162, .368, .158, -.342)
      for (let i of [-1, 1]) {
        add(P, lit, light, x + .379 * i, -1.318, 1.43, .24, .417, .091, -.274 * i, 2, x)
        add(ball, solid, ink, x + .359 * i, -1.73, 1.43, .278, .058, .069, .332 * i, 2, x)
      }
      let X = x + 1.581
      add(ball, solid, cream, X, -1.94, 1.31, .519, .69, .591, 0, 5, X)
      for (let k = -1; k <= 1; k++) {
        add(ball, solid, cream, X + .297 * k, -2.3, 1.31, .202, .317, .347, 0, 5, X)
        if (k) add(ball, solid, ink, X + .209 * k, -1.896, 1.846, .069, .098, .06, 0, 5, X)
      }
    } else if (S === 7) {
      for (let i = -1; i <= 1; i++) {
        let X = x + 1.064 * i,
          Y = i ? -.91 : -1.556
        add(hex, metal, light, X, Y, .87, .676, .676, 1.184, 0, 1)
        add(ball, solid, beam, X, Y, .31, .621, .596, .731, 0, 1)
        add(ball, lit, edge, X, Y - .886, .91, .124, .352, .112, 0, 3)
        if (!i) {
          for (let k = 0; k < 8; k++) {
            let q = k * tau / 8
            add(ball, solid, rail, X + .384 * sin(q), -.892 + .384 * cos(q), 1.33, .129, .29, .091, -q, 2, x)
          }
          add(ball, lit, light, X, -.892, 1.478, .264, .264, .174, 0, 2, x)
        }
      }
    } else if (S === 8) {
      for (let k = -1; k <= 1; k++) {
        add(tube, solid, beam, x, -.736, k * .762, .292, 3.191, .292, Math.PI / 2)
        for (let r of [-1, 1]) add(tube, solid, walnut, x + r * .751, -.736, k * .762, .341, .116, .341, Math
          .PI / 2)
      }
      rod(light, x, -.76, x, -1.472, 1.02, .046, metal)
      add(ball, lit, edge, x, -1.894, 1.036, .499, .669, .499, 0, 1)
      for (let n of [-1, 1]) {
        add(tube, metal, light, x, -1.894 + .57 * n, 1.039, .338, .159, .338)
        for (let k = 0; k < 3; k++) add(droplet, solid, k % 2 ? beam : walnut, x + n * (.527 + .29 * k), -
          1.511 + .11 * k, 1.26, .164, .547, .114, n * (.56 + .27 * k), 2, x)
      }
      add(tube, solid, edge, x, -2.827, 1.036, .069, .656, .077, 0, 3)
    } else if (S === 9) {
      add(gem, metal, beam, x, -1.828, 0, 1.826, 1.721, 1.916, 0, 4)
      for (let n of [-1, 1]) {
        for (let k = 0; k < 4; k++) add(gem, metal, k % 2 ? rail : light, x + n * (.53 + .228 * k), -2.434 +
          .494 * k, 1.23, .269, .891, .13, -n * 1.134, 2, x)
      }
      for (let [p, q, u, v] of [
          [.42, -.665, -.352, -1.816],
          [-.352, -1.816, .359, -1.816],
          [.359, -1.816, -.531, -3.09]
        ]) rod(edge, x + p, q, x + u, v, 1.919, .096, lit, 1, x)
    } else {
      for (let n = -2; n <= 2; n++) {
        let q = .615 * n,
          X = x + 1.225 * sin(q),
          Y = -1.096 - 1.226 * cos(q)
        add(ball, solid, n % 2 ? beam : walnut, X, Y, .717, .422, 1.19, .58, q, 2, x)
        for (let k = 0; k < 3; k++) {
          let r = .395 - k * .107
          add(ball, k === 1 ? lit : solid, [light, edge, rail][k], X + .37 * sin(q), Y - .37 * cos(q), 1.246 +
            .073 * k, r, r * 1.64, .107, q, 2, x)
        }
      }
      add(gem, metal, light, x, -1.214, 1.516, .422, .791, .28, 0, 2, x)
    }
  }

  function write(mesh, k, o, t, x) {
    let v = o.pivot,
      d = v - x + 3.5,
      q = exp(-d * d / 32),
      phase = t * 3.42 + v * .9
    const m = o.motion
    const dy = m === 2 ? .092 * sin(phase) + .24 * q : m === 3 ? .038 * sin(phase) : m === 4 ? -.119 * q :
      m === 5 ? .53 * sin(phase) + .49 * q : m === 6 ? .157 * sin(phase) - .32 * q : 0
    const dx = m === 3 ? .064 * sin(phase) + .15 * q : m === 5 ? .12 * cos(phase) : 0
    obj.position.set(o.x + dx, o.y + dy, o.z)
    obj.rotation.z = o.angle + (m === 6 ? t * .57 + q * .61 : 0)
    obj.scale.set(o.w, o.h, o.d);
    obj.updateMatrix()
    mesh.setMatrixAt(k, obj.matrix)
    mesh.setColorAt(k, paint.copy(o.c).multiplyScalar(m ? (.78 + .92 * q + .154 * sin(phase)) : 1))
  }
  for (let {
      geo,
      m,
      items
    }
    of bins.values()) {
    let mesh = new T.InstancedMesh(geo, m, items.length)
    mesh.castShadow = mesh.receiveShadow = m !== lit
    let moving = []
    items.forEach((o, k) => {
      write(mesh, k, o, 0, -34);
      if (o.motion) moving.push([k, o])
    })
    if (moving.length) jobs.push([mesh, moving])
    bridge.add(mesh)
  }
  return (t, x = 0) => {
    for (let [mesh, moving] of jobs) {
      for (let [k, o] of moving) write(mesh, k, o, t, x)
      mesh.instanceMatrix.needsUpdate = mesh.instanceColor.needsUpdate = true
    }
  }
}
