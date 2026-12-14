import * as T from 'three'
import { crosswind, messenger } from './crosswind.js'
import { escapement } from './escapement.js'
import { airsails } from './airsails.js'
import { locket } from './locket.js'
import {
  group,
  ball,
  box,
  mesh,
  hoop,
  line,
  V,
  pi,
  s
} from '../model.js'

// Each vignette carries its own miniature from the headlight to the gondola.
// Reflectance, luminous edge, banking angle and lift are in scene units.
const cues = [
  ['#9553ff', '#ffcb50', .105, 1.25], // orbit
  ['#bf1107', '#ff4020', -.047, .63], // vermilion
  ['#bf52ff', '#74fffc', -.107, 1.44],
  ['#ff509f', '#5df8ef', .117, .87],
  ['#ef1531', '#ffe64a', .067, 1.33],
  ['#0e6770', '#ffbe42', -.078, .88],
  ['#297652', '#d8ff43', .086, 1.09],
  ['#ff529b', '#fff1a0', -.087, 1.34],
  ['#d81307', '#ff9b19', .125, 1.61],
  ['#139edd', '#ffc444', -.058, .89],
  ['#702521', '#ffbc5c', .067, .76],
  ['#0843a3', '#c3f6ff', -.057, .88],
  ['#fe1291', '#15fffc', .123, 1.48],
  ['#048578', '#ffc248', -.106, 1.21],
  ['#b91b17', '#ffdf86', .041, 1.16],
  ['#9370ff', '#ff9962', -.112, 1.51],
  ['#6e2909', '#ffb512', .092, 1.12],
  ['#39a24c', '#c1ff85', -.062, .79],
  ['#225bda', '#6ee9ff', .136, 1.73],
  ['#085b9b', '#fbc83a', -.097, 1.24],
]
const {
  sin,
  cos
} = Math

function miniature(parent, id) {
  const [hue, edge] = cues[id - 40]
  const root = group(parent)
  const enamel = (color, metalness = .18) => new T.MeshStandardMaterial({
    color,
    roughness: .31,
    metalness,
    emissive: color,
    emissiveIntensity: .12,
    side: T.DoubleSide
  })
  const ink = enamel(hue),
    trim = enamel(edge, .49),
    ivory = enamel('#fffaeb')
  const core = new T.MeshBasicMaterial({
    color: new T.Color(edge).multiplyScalar(2.28)
  })
  const gem = (p, c, x, y, z, w, h, d) => {
    const m = mesh(p, new T.OctahedronGeometry(1), c, x, y, z)
    m.scale.set(w, h, d)
    return m
  }
  const wings = []

  function radial(n, cb) {
    for (let i = 0; i < n; ++i) {
      const lobe = group(root)
      lobe.rotation.z = 2 * pi * i / n
      cb(lobe, i)
    }
  }
  switch (id) {
    case 40:
      ball(root, ink, 0, 0, 0, .62, .59, .62, 32)
      for (const r of [.88, 1.13]) {
        const orbit = hoop(root, r < 1 ? core : trim, 0, 0, 0, r, .048)
        orbit.rotation.set(1.24, -.37, 0, 'YXZ')
      }
      ball(root, core, .76, -.29, .53, .12)
      break
    case 41:
      // Five split petals folded around the stamens.
      radial(5, (p, i) => {
        for (const j of [-1, 1]) ball(p, ink, j * .136, .535, .05 * i, .244, .465, .108).rotation.z = -.16 * j
        ball(p, ivory, 0, .379, .314, .071)
        ball(p, ivory, 0, .74, .28, .039, .109, .027)
      })
      ball(root, ivory, 0, 0, .251, .193)
      break
    case 42:
      radial(6, p => {
        gem(p, core, 0, .553, 0, .074, .527, .074)
        for (const j of [-1, 1]) gem(p, ivory, .171 * j, .716, 0, .059, .286, .055).rotation.z = -.71 * j
      })
      gem(root, ink, 0, 0, .03, .421, .51, .39)
      break
    case 43:
      // A spherical pearl with curved, nested reflections.
      ball(root, new T.MeshStandardMaterial({
        color: hue,
        transparent: true,
        opacity: .34,
        metalness: .45,
        roughness: .09,
        depthWrite: false
      }), 0, 0, 0, .94, .94, .94, 42)
      hoop(root, core, 0, 0, 0, .934, .023)
      ball(root, ivory, -.41, .507, .687, .24, .086, .118).rotation.z = .639
      ball(root, core, -.62, .231, .684, .07)
      ball(root, ink, .27, -.36, .827, .29, .059, .078).rotation.z = .542
      break
    case 44:
      box(root, ink, 0, 0, 0, 1.32, 1.32, 1.32, .145).rotation.y = .53
      for (let j = 0; j < 6; ++j) {
        const axis = group(root)
        axis.rotation.set(j > 3 ? (j - 4.5) * pi : 0, .53 + (j < 4 ? j * pi / 2 : 0), 0, 'YXZ')
        ball(axis, j % 2 ? core : ivory, 0, 0, .669, .285, .285, .042)
      }
      break
    case 45:
      hoop(root, trim, 0, 0, 0, .696, .132)
      radial(12, (p, i) => {
        box(p, trim, 0, .861, 0, .228, .292, .187, .036)
        if (i % 3 === 0) box(p, ink, 0, .36, 0, .134, .595, .096)
      })
      ball(root, core, 0, 0, 0, .204)
      break
    case 46:
    case 56:
      ball(root, id === 46 ? core : trim, 0, -.227, 0, .405, .568, .401)
      if (id === 56)
        for (const y of [-.443, -.131]) hoop(root, ink, 0, y, 0, .386, .066, true)
      ball(root, ink, 0, .331, 0, .338)
      for (const j of [-1, 1]) {
        const hinge = group(root, j * .21, .211, 0)
        wings.push([hinge, j])
        ball(hinge, ivory, j * .371, .141, 0, .243, .524, .091).rotation.z = -j * 1.154
        ball(root, ivory, j * .145, .354, .304, .056)
      }
      break
    case 47:
      ball(root, ink, 0, 0, 0, .675, .67, .551)
      for (const j of [-1, 1]) {
        const wrap = mesh(root, new T.ConeGeometry(.419, .614, 7), trim, j * .832, 0, 0)
        wrap.rotation.z = j * pi / 2
        hoop(root, ivory, j * .25, 0, 0, .601, .062).rotation.y = pi / 2
      }
      break
    case 48:
    case 57:
    case 59:
      line(root, trim, [
        [0, -1.14, 0],
        [.03, 0, 0],
        [0, .998, 0]
      ], .055)
      for (const j of [-1, 1]) {
        if (id === 57) {
          gem(root, ink, .183 * j, 0, 0, .186, .968, .167).rotation.z = -.13 * j
          continue
        }
        for (let i = 0; i < 7; ++i)
          ball(root, i % 3 ? ink : trim, j * .21, -.56 + .19 * i, 0, .115, .432 - .024 * i, .084).rotation.z = -.65 * j
      }
      if (id === 59) {
        ball(root, enamel('#08ad85'), 0, .39, 0, .609, .696, .228)
        ball(root, trim, 0, .39, .111, .464, .482, .205)
        ball(root, ink, 0, .39, .231, .311, .32, .173)
      }
      break
    case 49:
      radial(8, (p, i) => {
        gem(p, i % 2 ? ink : enamel('#ef2950'), 0, .599, 0, .226, .501, .179)
      })
      hoop(root, trim, 0, 0, 0, .772, .041)
      ball(root, core, 0, 0, .15, .266)
      break
    case 50:
      for (const j of [-1, 1]) {
        const cover = group(root)
        wings.push([cover, j])
        box(cover, ink, j * .505, 0, 0, 1.037, 1.371, .157, .054)
        box(cover, ivory, j * .482, 0, .121, .93, 1.25, .182, .053)
        for (let k = 0; k < 4; ++k) box(cover, trim, j * .491, .36 - .226 * k, .218, .616, .046, .026)
      }
      break
    case 51:
      radial(6, p => {
        ball(p, ivory, 0, .536, 0, .274, .499, .178)
        ball(p, ink, 0, .51, .117, .168, .293, .113)
      })
      ball(root, ink, 0, 0, .181, .242)
      ball(root, ivory, 0, 0, .319, .134)
      break
    case 52:
      box(root, ink, 0, 0, 0, 1.28, 1.28, .33, .096)
      box(root, core, 0, 0, .18, .746, .746, .102, .018)
      radial(4, p => {
        for (let i = -1; i <= 1; ++i) box(p, core, .346 * i, .776, 0, .106, .299, .125)
      })
      break
    case 53:
      ball(root, ink, 0, -.1, 0, .48, .648, .413)
      ball(root, trim, 0, .518, 0, .301)
      for (const j of [-1, 1]) {
        const hinge = group(root, j * .29, .081, 0)
        wings.push([hinge, j])
        for (let i = 0; i < 4; ++i) gem(hinge, i % 2 ? ink : trim, j * (.41 - .033 * i), .424 - .209 * i, 0, .142, .671 -
          .054 * i, .101).rotation.z = -j * .932
      }
      break
    case 54:
      for (const j of [-1, 1]) {
        const wing = group(root)
        wings.push([wing, j])
        const g = new T.BufferGeometry()
        g.setAttribute('position', new T.Float32BufferAttribute([0, -.407, 0, 1.186 * j, .77, -.022, .777 * j, -.36, .319],
          3))
        g.computeVertexNormals()
        mesh(wing, g, ivory)
        gem(wing, ink, .314 * j, -.228, .116, .257, .385, .141).rotation.z = -.543 * j
      }
      gem(root, ivory, .016, .131, 0, .183, .826, .17)
      gem(root, ink, .156, .811, 0, .31, .104, .101)
      break
    case 55:
      ball(root, ivory, 0, .06, 0, .724, .833, .675)
      for (let i = -1; i <= 1; ++i) ball(root, ivory, i * .435, -.523, 0, .273, .358, .448)
      for (const j of [-1, 1]) ball(root, ink, .281 * j, .122, .641, .092, .211, .076)
      break
    case 58: {
      const shape = new T.Shape()
      shape.moveTo(.104, 1.086)
      for (const p of [
          [-.748, -.08],
          [-.105, -.08],
          [-.474, -1.13],
          [.772, .153],
          [.163, .153],
          [.616, 1.086]
        ]) shape.lineTo(...p)
      mesh(root, new T.ExtrudeGeometry(shape, {
        depth: .168,
        bevelSize: .032,
        bevelThickness: .04,
        bevelSegments: 2
      }), core)
      break
    }
  }
  root.traverse(o => {
    o.castShadow = false
  })
  return {
    root,
    tick(t) {
      const spin = [42, 44, 45, 49, 51, 52].includes(id)
      root.rotation.set(.23 * sin(4.28 * t), .366 * cos(3.92 * t), spin ? 1.61 * t : .34 * sin(t * 3.85))
      for (const [g, j] of wings) g.rotation.y = j * (.18 + .62 * sin(t * ([46, 56].includes(id) ? 25 : 8)))
    }
  }
}

// Two low lamps project forward in the train's own coordinates. Vanishing
// opacity at the cone's open end avoids a disk floating ahead of the train.
function headlights(train, tint, power) {
  const geometry = new T.CylinderGeometry(.099, .876, 5.44, 36, 1, true)
  const glass = new T.ShaderMaterial({
    uniforms: {
      tint: {
        value: new T.Color(tint).multiplyScalar(power)
      }
    },
    vertexShader: `
      varying float fall;
      void main() {
        fall=uv.y;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader: `
      varying float fall;
      uniform vec3 tint;
      void main() {
        gl_FragColor=vec4(tint,.142*fall*fall*fall);
      }`,
    blending: T.AdditiveBlending,
    transparent: true,
    depthWrite: false,
  })
  for (const j of [-1, 1]) {
    const shaft = mesh(train, geometry, glass, 2.386, 1.36, j * .925)
    shaft.rotation.z = pi / 2 - .124
    shaft.castShadow = shaft.receiveShadow = false
  }
}

export function dispatch(id, scene, train, air, rim, fill, soft) {
  const [, edge, bank, lift] = cues[id - 40]
  const bright = [41, 44, 47, 51, 54, 56].includes(id)
  const power = bright ? .46 : 1
  headlights(train, edge, power)
  const bounce = new T.PointLight(edge, 0, 4.3, 2)
  scene.add(bounce)
  const visitor = miniature(scene, id)
  const wind = crosswind(scene, train, id)
  const rimBase = rim.intensity,
    fillBase = fill.intensity
  // The return of the motif in the wide shot is deliberately off axis.
  // One near pass and two farther companions give the pullback parallax.
  const flight = [miniature(air, id), miniature(air, id), miniature(air, id)]
  const iris = escapement(train, id, miniature, edge)
  const sails = airsails(air, id)

  function light(t, shot, u) {
    sails(t, shot)
    iris(t, shot)
    wind(t, shot)
    const flare = s((t - .71) / .58)
    const reply = s((t - 2.1) / .57) - s((t - 2.96) / .35)
    const gain = shot === 0 ? flare : shot === 1 ? reply : sin(pi * u)
    rim.position.set(-.72 + .45 * gain, .58 + .24 * gain, -.99)
    rim.intensity = rimBase * (.933 + .241 * gain)
    if (id === 58) rim.intensity += 2.2 * (.5 + .5 * cos(t * 4.83)) ** 8
    fill.intensity = fillBase * (.883 + .134 * cos(2.55 * t + bank * 12))
    soft.intensity *= 1.12 - .26 * reply
    visitor.root.visible = shot !== 2
    for (const item of flight) item.root.visible = shot === 2
    visitor.tick(t)
    if (shot === 0) {
      // A low glint detaches from the near headlight and catches the updraft.
      const a = s((t - .725) / 1.087)
      const p = visitor.root.position
      p.set(train.position.x - .302 + .81 * sin(a * pi), 1.694 + .186 * sin(a * pi) + 4.87 * a * a, .925 + .869 * a)
      visitor.root.rotation.y += .72 * (1 - a)
      visitor.root.scale.setScalar(.001 + .411 * s(a * 4.32))
      bounce.position.copy(p)
      bounce.position.x += .285
      bounce.intensity = (2.45 + 2.57 * sin(a * pi)) * power
      bounce.distance = 4.35
    } else if (shot === 1) {
      // Trace the outer cheek, clearing the eye silhouette and the scope.
      const a = s((t - 1.906) / .693)
      const b = s((t - 2.621) / .678)
      const p = visitor.root.position
      const broad = [40, 42, 49, 54, 59].includes(id)
      p.set(.759 - .457 * a + (.066 + (broad ? .044 : 0)) * b + .011 * cos(11 * t),
        1.178 + .28 * a + (broad ? .343 : .438) * b + .027 * sin(10 * t), .704 + .071 * sin(t * 5))
      p.applyEuler(air.rotation).add(air.position)
      visitor.root.scale.setScalar(.051 + .011 * lift + .006 * sin(7 * t))
      bounce.position.copy(p)
      bounce.intensity = (.031 + .063 * gain) * power
      bounce.distance = .754
    } else {
      bounce.position.copy(train.position).add(V(.4, 1, .55))
      bounce.distance = 6
      bounce.intensity = 3.9 * power
      flight.forEach(({
        root,
        tick
      }, i) => {
        const a = u + i * .17
        tick(t + i * .72)
        root.position.set([7.4, -8.4, 11.36][i] + 1.47 * cos(3 * a + i), [4.41, 8.13, 11.68][i] + (1.99 + 2.14 * lift) *
          a + .746 * sin(6 * a),
          [8.62, -2.3, 1.67][i] - 2.3 * u)
        root.scale.setScalar([.71, .42, .55][i])
      })
    }
  }

  function motion(t, shot, u, k) {
    air.position.y += lift * s((t - 3.164) / 1.98)
    air.rotation.z += bank * .61 * sin((t - 3.14) * 2.84) * s((t - 3.14) / .73)
    air.rotation.y = bank * 1.19 * sin(2.32 * (t - 3.2)) * s((t - 3.14) / .74)
    const arc = sin(pi * u)
    if (shot === 0) return [.24 - .48 * k, .485 * s((u - .52) / .48), .072 * arc, 1.03 - .08 * arc, bank * .41 * arc]
    if (shot === 1) return [-.03 + .074 * k, -.033 + .051 * k, bank * .417 * arc, 1.037 + .035 * k, .009 * arc]
    return [-.617 + 1.246 * k, .57 * lift * k, bank * 1.13 * arc, .933 + .046 * k, bank * .28 * arc]
  }
  return {
    motion,
    light
  }
}

// Register the gloved palm on the basket rim in gondola coordinates.
export function performance(id, body, g, scope, glass, gold, blink) {
  const [, edge, bank, lift] = cues[id - 40]
  const lens = glass.clone()
  lens.roughness = .102
  lens.emissive.set(edge)
  ball(scope, lens, 0, 0, .542, .044, .044, .009, 36)
  hoop(scope, gold, 0, 0, .539, .044, .00195)
  for (let i = 0; i < 18; ++i) {
    const a = i * pi / 9
    box(scope, gold, .048 * cos(a), .048 * sin(a), .496, .0033, .0034, .035, .001).rotation.z = a
  }
  const eyes = blink.filter(o => o.isObject3D).map(o => [o, o.position.clone()])
  const deliver = messenger(g, scope, id, gold)
  const clasp = locket(body, id, miniature)
  const image = miniature(scope, id)
  image.root.position.z = .56
  return t => {
    const grip = V(-.174, 1.078, .858)
    const {bow, flex, send, open} = deliver(t, grip)
    clasp(t)
    image.root.visible = open > .001
    if (image.root.visible) {
      image.tick(t)
      image.root.scale.set(.035 * open, .035 * open, .005 * open)
    }
    const lead = s((t - 2.145) / .333)
    const follow = s((t - 2.414) / .483)
    const liftHead = s((t - 2.672) / .437)
    const lean = sin(pi * follow)
    for (const [o, p] of eyes) {
      o.position.copy(p)
      o.position.x += .0037 * lead
      o.position.y += .0029 * liftHead - .0022 * lean
    }
    lens.emissiveIntensity = .043 + .304 * Math.exp(-(((t - 2.418) / .196) ** 2)) + .75 * open
    body.rotation.z = bank * .18 * lean - .027 * follow
    body.rotation.y = .063 * follow
    return {
      pitch: .061 * lean - .138 * liftHead + .062 * flex - .048 * send + .087 * bow,
      sweep: .112 * open,
      yaw: .308 * follow - .164 * bow,
      tilt: bank * .81 * follow + .059 * lean,
      settle: .014 * lift * sin(pi * s((t - 2.501) / .412)) - .029 * open,
      hand: () => body.worldToLocal(g.localToWorld(grip.clone())),
    }
  }
}
