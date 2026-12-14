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
  const [rail, ground, light, edge, beam] = [
    ['#f9c56e', '#46352c', '#fff783', '#e9a739', '#ab6622'],
    ['#634731', '#1f4927', '#e8ff69', '#ff3e18', '#72ab28'],
    ['#ffd2db', '#9762cf', '#fff8fa', '#ed5398', '#5dd4f4'],
    ['#fe7520', '#1c101b', '#ffcc36', '#ff3910', '#90201a'],
    ['#ffd967', '#241924', '#ffc743', '#ec1256', '#1857ed']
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

  if (S === 1) {
    // Alternating bronze cogs and swinging pendulums
    for (let i = -37; i <= 37; i++) {
      let x = i * 2.91,
        r = i % 2 ? 1.06 : 1.37,
        y = -1.91
      add(ring, metal, edge, x, y, 1, r, r, .75)
      add(ring, lit, light, x, y, 1.15, .284, .284, .34)
      for (let k = 0; k < 18; k++) {
        let q = k * tau / 18
        add(cube, metal, rail, x + r * 1.17 * sin(q), y + r * 1.17 * cos(q), 1, .20, .29, .18, -q, 7, x)
        if (k % 3 === 0) add(cube, metal, rail, x + r * .58 * sin(q), y + r * .58 * cos(q), 1, .12, r * .81,
          .11, -q, 7, x)
      }
      if (i % 2 === 0) {
        add(cube, metal, edge, x, -3.46, .75, .083, 3.26, .081, 0, 8, x)
        add(ball, metal, rail, x, -5, .75, .41, .41, .19, 0, 8, x)
        add(gem, lit, light, x, -5, .984, .16, .26, .054, 0, 8, x)
      }
      for (let k = 0; k < 4; k++) add(gem, lit, light, x + k * .38, -3.4 - k * .25, 1.33, .052, .16, .06, 0,
        5)
    }
  } else if (S === 2) {
    for (let j = 0; j < 3; j++) path(j % 2 ? beam : ground, x => -.88 + .37 * sin(x * 1.4 + j * 1.8), 1.22 -
      .27 * j, .123, solid)
    const cap = new T.SphereGeometry(1, 16, 8, 0, tau, 0, 1.69)
    for (let i = -83; i <= 83; i++) {
      let x = i * 1.28,
        h = .36 + .23 * (.5 + .5 * cos(x * 5)),
        y = -1.49 + .28 * cos(x)
      add(tube, solid, '#fbdeaa', x, y - .22, 1.51, .11, .64, .11, 0, 2, x)
      add(cap, solid, edge, x, y, 1.52, h, h * .87, h, 0, 2, x)
      for (let j = 0; j < 6; j++) {
        let q = j * tau / 6
        add(droplet, lit, '#fff6cc', x + h * .79 * sin(q), y + h * .48, 1.52 + h * .79 * cos(q), h * .162, h *
          .14, h * .161, 0, 2, x)
      }
      for (let j = 0; j < 4; j++) {
        add(droplet, solid, j % 2 ? ground : beam, x + .24 * sin(j * 3.21), y - .49 - j * .28, 1.16, .13, .31,
          .095, j % 2 ? .71 : -.71, 3, x)
        add(droplet, lit, light, x + j * .41, -2.63 + .6 * sin(j + x), 1.92, .052, .052, .052, 0, 5)
      }
    }
  } else if (S === 3) {
    // Puffy confection clouds, floating jelly beans and spiral candies
    for (let i = -100; i <= 100; i++) {
      let x = i * 1.08
      for (let j = 0; j < 3; j++) add(ball, solid, ['#fff3f8', '#ffbede', '#baeaff'][j], x + .31 * j,
        -1.04 - .62 * j + .29 * cos(x + j * 3), .18 + j * .25, .829, .623, 1.285, 0, 4)
      if (i % 3 === 0) {
        rod(light, x, -.84, x, -2.11, 2.01, .067, solid)
        add(ball, solid, edge, x, -1.38, 2.024, .513, .513, .119, 0, 1)
        for (let k = 0; k < 5; k++) {
          let q = tau * k / 5
          add(ball, lit, light, x + .22 * cos(q), -1.38 + .22 * sin(q), 2.127, .25, .114, .043, q + .52, 9, x)
        }
      }
      add(ball, solid, i % 2 ? edge : beam, x, -3.17 + .21 * sin(i), 1.3, .207, .357, .207, i, 6)
    }
  } else if (S === 4) {
    for (let j = 0; j < 3; j++) path(j === 0 ? light : edge, x => -.61 - j * .27 + .12 * sin(x * 3 + j), 1.52,
      .045 + .013 * j)
    for (let i = -198; i <= 198; i++) {
      let x = i * .54,
        h = .51 + .72 * (.5 + .5 * sin(x * 1.56))
      add(gem, metal, ground, x, -1.61, .34, .824, h + .21, 1.414, -.22, 4)
      add(gem, lit, i % 3 ? edge : light, x, -1.42, 1.02, .172, h * .91, .279, -.47, 4)
      for (let j = 0; j < 3; j++) add(droplet, lit, j % 2 ? edge : light, x + .11 * j, -2.48 - .86 * cos(i *
        9 + j * 7), 1.55, .043, .164, .047, -.24, 5)
      if (i % 5 === 0)
        for (let j = 0; j < 5; j++) {
          add(gem, metal, j % 2 ? edge : rail, x + .36 * j, -3.77 + .255 * j, 1.27, .21, 1.182, .136, -.86, 2,
            x)
        }
    }
  } else {
    for (let j = -40; j <= 40; j++) {
      let x = j * 2.65
      add(ring, metal, rail, x, -1.62, .66, 1.23, 1.23, .44)
      add(ball, solid, ground, x, -1.62, .63, 1.22, 1.22, .21)
      for (let k = 0; k < 12; k++) {
        let q = tau * k / 12
        add(ball, k % 3 ? solid : lit, [beam, edge, light, '#11ceed'][k % 4], x + .61 * sin(q), -1.62 + .61 *
          cos(q), 1, .145, .48, .111, -q, 10, x)
      }
      add(ball, lit, light, x, -1.62, 1.12, .229, .229, .084, 0, 1)
      for (let i of [-1, 1]) {
        let u = x + i * .73
        rod(rail, u, -2.54, u, -3.22, .79, .027, metal)
        add(gem, lit, i === 1 ? beam : edge, u, -3.34, .79, .113, .317, .134, 0, 3)
      }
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
    if (m >= 7) {
      const turn = m === 7 ? (Math.round(v / 2.91) % 2 ? 1 : -1) * (.44 * t + .35 * q) :
        m === 8 ? .36 * sin(3.14 * t + v * .6) + .19 * q : m === 9 ? t * 1.72 + q : Math.sin(t + v) * .21 +
        q * .48
      const y0 = m === 9 ? -1.38 : m === 10 ? -1.62 : -1.91
      obj.position.x = v + (o.x - v) * cos(turn) - (o.y - y0) * sin(turn)
      obj.position.y = y0 + (o.y - y0) * cos(turn) + (o.x - v) * sin(turn)
      obj.rotation.z = o.angle + turn
    }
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
  return (t, x) => {
    for (let [mesh, moving] of jobs) {
      for (let [k, o] of moving) write(mesh, k, o, t, x)
      mesh.instanceMatrix.needsUpdate = mesh.instanceColor.needsUpdate = true
    }
  }
}
