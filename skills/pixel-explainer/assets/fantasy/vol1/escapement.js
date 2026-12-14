import * as T from 'three'
import { ball, box, cyl, group, hoop, mesh, pi, s } from '../model.js'

// The shutter is bolted to the boiler. Keys are 40–59 in exhibition order.
// Ground enamel, facing, gear alloy, leaves, blade silhouette, cameo radius.
const dies = [
  ['#170c49', '#6823a9', '#ffc34a', 8, 'arc', .346],
  ['#100e17', '#f3e9da', '#c20a0b', 5, 'bud', .355],
  ['#132a7c', '#16b4d1', '#b3ffff', 6, 'cut', .368],
  ['#10255a', '#852271', '#53fff2', 9, 'bud', .387],
  ['#112458', '#fb2618', '#ffe044', 4, 'cut', .347],
  ['#103029', '#783309', '#ffb827', 12, 'step', .381],
  ['#00332c', '#53980a', '#e3ff66', 7, 'bud', .349],
  ['#791553', '#fc6fa2', '#fff5bc', 8, 'arc', .346],
  ['#220d22', '#bb1603', '#ff7506', 7, 'cut', .344],
  ['#0c1244', '#ab1644', '#fdbe47', 8, 'cut', .353],
  ['#073329', '#913319', '#ffc765', 6, 'step', .338],
  ['#052486', '#e1ffff', '#81c3f7', 6, 'bud', .382],
  ['#111351', '#ee0085', '#17faff', 8, 'step', .369],
  ['#062c4d', '#00867c', '#ffbf3d', 12, 'cut', .369],
  ['#660e16', '#fff0ba', '#fe8631', 6, 'cut', .328],
  ['#391451', '#a03345', '#ffa647', 5, 'arc', .368],
  ['#642009', '#ffa21d', '#fff2a5', 6, 'step', .344],
  ['#063426', '#4f9923', '#fed664', 8, 'cut', .342],
  ['#081c5e', '#095cdd', '#8cfeff', 4, 'step', .348],
  ['#191469', '#009388', '#ffba3b', 10, 'bud', .349],
]

const tau = 2 * pi
const { cos, sin } = Math

function disc(parent, metal, z, r, depth) {
  const m = cyl(parent, metal, 0, 0, z, r, depth, r, 48)
  m.rotation.x = pi / 2
  return m
}

// Both gears share a tooth pitch and the same plane. The small wheel has
// one third the pitch radius and runs three times faster, in reverse.
function gear(parent, alloy, teeth, radius, x) {
  const wheel = group(parent, x, 0, .129)
  const teethMesh = new T.InstancedMesh(new T.BoxGeometry(.077, .055, .068), alloy, teeth)
  const m = new T.Matrix4()
  for (let i = 0; i < teeth; ++i) {
    const a = tau * i / teeth
    teethMesh.setMatrixAt(i, m.makeRotationZ(a).setPosition(radius * cos(a), radius * sin(a), 0))
  }
  wheel.add(teethMesh)
  hoop(wheel, alloy, 0, 0, 0, radius - .045, .044)
  return wheel
}

// Each leaf pivots at its broad end. A raised spine and a beveled cut edge
// carry the glint around the aperture, even in the two-tone ink world.
function shutter(count, profile) {
  const lip = Math.min(.32, .51 * Math.tan(pi / count))
  const p = new T.Shape()
  p.moveTo(-lip, 0)
  if (profile === 'bud') {
    p.bezierCurveTo(-lip * .96, -.28, -lip * .35, -.469, 0, -.54)
    p.bezierCurveTo(lip * .83, -.397, lip * 1.12, -.244, lip, 0)
  } else if (profile === 'arc') {
    p.quadraticCurveTo(-lip * .68, -.39, 0, -.54)
    p.quadraticCurveTo(lip * 1.39, -.391, lip, 0)
  } else {
    if (profile === 'step') {
      p.lineTo(-lip * .83, -.173)
      p.lineTo(-lip * .39, -.204)
      p.lineTo(-lip * .39, -.319)
    }
    p.lineTo(0, -.535)
    p.lineTo(lip * .88, -.201)
    p.lineTo(lip, 0)
  }
  p.quadraticCurveTo(0, .087, -lip, 0)
  return new T.ExtrudeGeometry(p, {
    depth: .014, bevelSize: .008, bevelThickness: .006, bevelSegments: 2, curveSegments: 8
  })
}

// The crosshead and the visible valve indicator move on the same axis.
// Match the crank radius and connecting rod used in each loco.js.
function valve(parent, brass, casework, panel, lamp) {
  const body = group(parent, -.064, .875 - 2.334, .252)
  box(body, brass, 0, 0, 0, 1.269, .457, .113, .055)
  box(body, casework, 0, 0, .073, 1.14, .36, .058, .028)
  for (const side of [-1, 1]) {
    ball(body, panel, .584 * side, 0, .074, .043, .043, .031, 12)
    box(body, brass, 0, .141 * side, .125, 1.093, .029, .075)
    for (let i = 0; i < 4; i++)
      box(body, lamp, (.462 - .12 * i) * side, 0, .116, .055, .127, .031, 0)
  }
  const shuttle = group(body)
  box(shuttle, panel, 0, 0, .183, .30, .32, .091, .038)
  hoop(shuttle, brass, 0, 0, .23, .109, .021)
  ball(shuttle, lamp, 0, 0, .232, .078, .078, .035)
  box(shuttle, brass, -.534, 0, .165, .86, .086, .051)
  const clevis = group(shuttle, -5.9 + 2.86 + 1.984, 0, .169)
  disc(clevis, casework, -.153, .079, .301)
  disc(clevis, brass, 0, .116, .09)
  disc(clevis, panel, .06, .078, .057)
  box(clevis, brass, 0, 0, .091, .094, .021, .012, 0)
  return angle => {
    const dy = .317 * sin(angle)
    shuttle.position.x = .317 * cos(angle) + Math.sqrt(2.86 ** 2 - dy * dy) - 2.86
    clevis.rotation.z = angle
  }
}

export function escapement(train, id, miniature, glow) {
  const [base, color, metal, count, profile, size] = dies[id - 40]
  const lacquer = (color, metalness, roughness) => new T.MeshStandardMaterial({
    color, metalness, roughness, emissive: color, emissiveIntensity: .062
  })
  const brass = lacquer(metal, .67, .242)
  const panel = lacquer(color, .31, .265)
  const casework = lacquer(base, .49, .342)
  const lamp = new T.MeshStandardMaterial({ color: metal, emissive: glow, roughness: .28 })
  const root = group(train, -1.92, 2.334, 1.024)
  const stroke = valve(root, brass, casework, panel, lamp)
  disc(root, casework, -.045, .696, .374)
  disc(root, brass, .073, .723, .086)
  disc(root, casework, .148, .653, .056)
  hoop(root, panel, 0, 0, .197, .573, .063)
  hoop(root, brass, 0, 0, .217, .646, .017)
  hoop(root, lamp, 0, 0, .21, .428, .018)
  const large = gear(root, brass, 36, .75, 0)
  const pinion = gear(root, brass, 12, .25, -1)
  const hub = group(root, -1, 0, 0)
  disc(hub, casework, -.014, .216, .29)
  disc(hub, brass, .167, .084, .115)
  ball(hub, panel, 0, 0, .222, .062, .062, .03, 12)
  for (let j = 0; j < 3; ++j)
    box(pinion, brass, 0, 0, .035, .047, .351, .054).rotation.z = j * pi / 3
  const leaf = shutter(count, profile)
  const petals = []
  const winding = group(root)
  for (let j = 0; j < count; ++j) {
    const mount = group(winding)
    mount.rotation.z = tau * j / count
    const pivot = group(mount, 0, .533, .241)
    const face = group(pivot)
    face.rotation.y = .094
    mesh(face, leaf, j % 2 ? panel : casework)
    const rib = mesh(face, new T.OctahedronGeometry(1), brass, 0, -.226, .024)
    rib.scale.set(.026, .198, .019)
    ball(face, lamp, 0, -.353, .044, .026, .055, .021, 10)
    ball(mount, brass, 0, .533, .289, .05, .05, .032, 14)
    ball(mount, panel, 0, .533, .311, .027, .027, .019, 10)
    petals.push(pivot)
  }
  const display = group(root)
  const cameo = miniature(display, id)
  // Keep the bas-relief inside the drum while the vanes are shut.
  cameo.root.scale.set(size, size, size * .42)
  root.traverse(o => { o.castShadow = false })
  return (t, shot) => {
    root.visible = shot === 0
    if (!root.visible) return
    const open = s((t - .17) / .676)
    const lift = s((t - .485) / .52)
    const crank = -train.position.x / .875
    stroke(crank)
    const angle = crank / 6
    large.rotation.z = angle
    pinion.rotation.z = -3 * angle + pi / 12
    winding.rotation.z = .26 * angle - .33 * open
    for (const leaf of petals) leaf.rotation.z = .058 + 1.174 * open
    display.visible = open > .02
    display.position.z = .184 + .192 * lift
    display.scale.setScalar(s((open - .02) / .90))
    display.rotation.y = .157 * lift
    display.rotation.z = -.735 * (1 - lift)
    lamp.emissiveIntensity = .107 + .91 * sin(pi * open) + .48 * lift
    cameo.tick(t)
    cameo.root.rotation.y *= lift
  }
}
