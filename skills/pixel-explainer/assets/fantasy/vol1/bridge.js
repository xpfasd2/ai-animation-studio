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
    ['#ffbb51', '#28164c', '#fff292', '#9858ff', '#ffc24a'],
    ['#240f14', '#14101b', '#ff3616', '#ffefc7', '#b9160b'],
    ['#dffaff', '#225286', '#93fff5', '#f5a3ff', '#52bdfc'],
    ['#74f0fd', '#280753', '#ff59bd', '#3af2ff', '#7640dc'],
    ['#fee53b', '#14101b', '#ff2f33', '#0062fa', '#ffca0b']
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
    // A stave of music ripples beneath the train. Pairs of beamed quavers
    // lift off the staff in its wake, accompanied by crescent moons.
    const wave = x => -1.04 + .39 * sin(x * .74)
    for (let k = 0; k < 5; k++) path(k % 2 ? beam : light, x => wave(x) - .187 * k, 1.23, .025, k % 2 ?
      metal : lit)
    const crescent = new T.Shape()
    crescent.absarc(0, 0, .86, 1.08, 5.2, false)
    crescent.bezierCurveTo(-.49, -.59, -.50, .63, .409, .758)
    let moon = new T.ExtrudeGeometry(crescent, {
      depth: .118,
      bevelSize: .022,
      bevelThickness: .026,
      bevelSegments: 1,
      curveSegments: 20
    })
    for (let j = -22; j < 23; j++) {
      let x = j * 4.8,
        y = wave(x) - 1.01
      for (let k of [0, 1]) {
        let X = x + .852 * k,
          Y = y + .216 * k
        add(ball, lit, light, X, Y, 1.43, .26, .168, .088, .39, 2, x)
        rod(beam, X + .21, Y, X + .21, Y + .97, 1.43, .047, lit, 2, x)
      }
      rod(beam, x + .21, y + .97, x + 1.062, y + 1.186, 1.43, .117, lit, 2, x)
      if (j % 2 === 0) add(moon, lit, beam, x + 2.74, -2.17, 1.49, 1.08, 1.08, 1.08, .47, 2)
      for (let k = 0; k < 5; k++) {
        let X = x + .94 * k,
          Y = -2.78 + .59 * cos(X * 1.31)
        add(gem, lit, k % 2 ? edge : light, X, Y, 1.04, .111, .37, .115, 0, 2)
        add(gem, lit, light, X, Y, 1.04, .28, .069, .076, 0, 2)
      }
    }
  } else if (S === 2) {
    // Ink strokes are ridged ribbons, not flat cards.
    for (let j = 0; j < 5; j++) {
      path(j === 3 ? '#573943' : ground, x => -.63 - .093 * j + .24 * sin(.91 * x + .46 * j) + .039 * sin(x *
        6 + j), .87 + j * .09, j < 3 ? .20 : .051, solid)
    }
    for (let sign of [-1, 1]) {
      let z = 1.31 * sign
      for (let y of [-.11, -.48]) add(cube, solid, beam, 0, y, z, 216, .083, .101)
      for (let j = -75; j <= 75; j++) {
        let x = j * 1.4
        add(cube, solid, beam, x, -.39, z, .092, .72, .1)
        add(ball, metal, '#eeb151', x, -.022, z, .088)
        if (j % 3 !== 0) continue
        let Y = -1.81 + .26 * sin(j)
        rod(ground, x, -.42, x, Y, z, .029, solid)
        add(ball, lit, light, x, Y, z, .388, .54, .389, 3)
        for (let i of [-1, 1]) {
          add(tube, solid, ground, x, Y + i * .46, z, .259, .10, .26, 0, 3)
          add(tube, metal, '#eca546', x, Y + i * .40, z, .289, .031, .29, 0, 3)
        }
        add(tube, solid, beam, x, Y - .79, z, .052, .66, .05, 0, 3)
        add(ball, lit, edge, x - .06, Y + .03, z + .36, .054, .217, .03, 0, 3)
      }
    }
    for (let k = -350; k < 350; k++) {
      let x = k * .30,
        y = -1.37 - .42 * sin(x * 4.61) - .38 * cos(x * 27)
      add(droplet, solid, ground, x, y, 1.16, .096, .053 + .037 * sin(x * 5), .05, .44, 2)
    }
  } else if (S === 3) {
    for (let k = -157; k <= 157; k++) {
      let x = k * .68,
        h = .51 + 1.72 * (.5 + .5 * sin(x * 1.22)) + .48 * cos(k * 6.8)
      for (let i of [-1, 1]) {
        let c = (k % 3 === 0) ? edge : k % 2 ? beam : light
        add(gem, solid, c, x, -.65 - h * .41, .84 * i, .62, h * .59, .712, .177 * cos(x), 4)
        add(gem, lit, k % 2 ? edge : light, x, -.83 - h, 1.05 * i, .088, .34, .09, 0, 4)
      }
      add(gem, lit, light, x, -.52, 1.32, .48, .243, .196, 0, 1)
    }
    for (let z of [-1, 1]) path(edge, x => -1.06 + .37 * sin(x * 2), z * 1.36, .036)
  } else if (S === 4) {
    for (let j = 0; j < 5; j++) path(j % 2 ? light : edge, x => -1.16 + .46 * sin(x * 1.45 + j * .83), 1.14 -
      .28 * j, .049 + j * .014)
    for (let j = -40; j < 41; j++) {
      const x = j * 2.6
      for (let k = -3; k <= 3; k++) {
        let angle = .295 * k
        add(ball, solid, k % 2 ? light : beam, x + .55 * sin(angle), -2.3 + .47 * cos(angle), 1.15, .157,
          .614, .198, -angle, 2, x)
      }
      add(ball, lit, '#ffedcf', x, -2.21, 1.34, .194, .19, .18, 0, 2)
      for (let k = 0; k < 5; k++) add(ring, lit, k % 2 ? light : edge, x + .41 * k, -2.5 - .87 * sin(k * 26 +
        x), 1.15, .11 + .056 * cos(k), .12 + .056 * cos(k), .1, 0, 5)
    }
  } else {
    for (let j = -108; j < 108; j++) {
      let x = j + .5
      for (let k = 0; k < 2; k++) add(cube, solid, (k + j) % 2 ? ground : '#fff8db', x, -.602 - .64 * k, 0,
        .979, .63, 2.93, 0, 4)
      if (j % 3 === 0) add(cube, solid, j % 2 ? edge : light, x, -2.21, .31, 1.16, 1.16, 1.16, .69, 6)
      else if (j % 3 === 1) add(ring, solid, beam, x, -2.47, .93, .71, .71, 1.5, 0, 6)
      else add(ball, solid, j % 2 ? beam : edge, x, -2.28, .44, .43, .43, .43, 0, 6)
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
  return (t, x) => {
    for (let [mesh, moving] of jobs) {
      for (let [k, o] of moving) write(mesh, k, o, t, x)
      mesh.instanceMatrix.needsUpdate = mesh.instanceColor.needsUpdate = true
    }
  }
}
