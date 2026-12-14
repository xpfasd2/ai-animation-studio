import * as T from 'three'
import { ball, group, hoop, mesh, pi, s } from '../model.js'

const { sin, cos, atan2, hypot, pow } = Math

// Enamel, inlay, leading edge, wing profile, fan count, sweep, tail length,
// beats per second. The two passes use the same model and clock.
const plumage = [
  ['#301685', '#bd46ff', '#ffde62', 'comet', 5, .91, 1.62, 1.68],
  ['#14131a', '#fff4cf', '#e31b14', 'quill', 6, .62, 1.47, 1.55],
  ['#13399e', '#cc66fc', '#62fbff', 'shard', 5, .39, 1.26, 1.91],
  ['#232078', '#ff499b', '#5efffd', 'fin', 4, .44, 1.96, 1.01],
  ['#0647db', '#ff2031', '#ffe338', 'tile', 4, .31, 1.01, 2.12],
  ['#0e4542', '#d55d05', '#ffdb73', 'tile', 7, .62, 1.17, 1.82],
  ['#0f593d', '#f7350a', '#eeff73', 'fin', 4, .72, 1.11, 2.41],
  ['#7136ba', '#f9598f', '#ffef90', 'fin', 5, .41, 1.36, 1.71],
  ['#a20712', '#ff5900', '#ffde46', 'comet', 7, .76, 2.25, 1.43],
  ['#102976', '#f20b55', '#ffd971', 'shard', 6, .62, 1.31, 1.76],
  ['#0b6642', '#ad1c17', '#ffdf83', 'quill', 5, .89, 1.67, 1.54],
  ['#073fab', '#e8faff', '#fbb252', 'quill', 6, .71, 1.83, 1.32],
  ['#1c0962', '#ff068a', '#19fff9', 'tile', 5, .93, 1.18, 2.16],
  ['#062d73', '#0ca088', '#ffcc49', 'shard', 6, .41, 1.41, 1.28],
  ['#bf1108', '#fff1cf', '#ffac22', 'shard', 3, .92, 1.74, 1.46],
  ['#492688', '#fc4f02', '#ffe372', 'comet', 4, .68, 1.62, 2.17],
  ['#411708', '#ff9601', '#fff3b1', 'fin', 3, .37, 1.08, 2.75],
  ['#004737', '#72ae1c', '#ffb22a', 'quill', 5, .82, 1.72, 1.57],
  ['#081e55', '#265bc1', '#6ffbff', 'shard', 4, .88, 1.43, 1.72],
  ['#083f84', '#00ba88', '#ffba42', 'fin', 7, .77, 2.04, 1.45]
]

// A beveled feather with a raised center vein. Local +Z runs from barb to tip.
function vane(profile, base, band, edge) {
  const shapes = {
    comet: [[0, .07], [.37, .58], [.57, .97], [.72, .72], [.85, .3], [1, .03]],
    quill: [[0, .08], [.21, .79], [.52, 1], [.75, .85], [.91, .42], [1, .02]],
    shard: [[0, .04], [.3, .52], [.61, 1], [.72, .71], [.86, .35], [1, .01]],
    tile: [[0, .43], [.35, .78], [.68, 1], [.81, .97], [.94, .91], [1, .71]],
    fin: [[0, .11], [.4, .84], [.63, 1], [.81, .9], [.93, .59], [1, .08]]
  }
  const surface = new T.BufferGeometry()
  const points = [], faces = [], colors = []
  const rows = shapes[profile]
  const lacquer = [base, base, band, band, base, edge]
  rows.forEach(([z, width], i) => {
    const arch = .064 * sin(z * pi)
    const sweep = profile === 'comet' || profile === 'quill' ? .21 * z * z : 0
    for (let j = 0; j < 4; j++) {
      const a = j * pi / 2
      points.push(cos(a) * width - sweep, sin(a) * width * .039 + arch, z)
      const tint = new T.Color(j === 0 && i > 1 ? edge : lacquer[i])
      colors.push(...tint.multiplyScalar(j < 2 ? 1 : .77).toArray())
      if (i > 0) {
        const l = i * 4 + j
        const r = i * 4 + ((j + 1) % 4)
        faces.push(l - 4, r - 4, r, l - 4, r, l)
      }
    }
  })
  faces.push(0, 2, 1, 2, 0, 3, 20, 21, 22, 22, 23, 20)
  surface.setAttribute('position', new T.Float32BufferAttribute(points, 3))
  surface.setAttribute('color', new T.Float32BufferAttribute(colors, 3))
  surface.setIndex(faces)
  surface.computeVertexNormals()
  return surface
}

function glider(parent, id) {
  const [body, accent, gold, profile, count, rake, length, rate] = plumage[id - 40]
  const bird = group(parent)
  const shell = color => new T.MeshStandardMaterial({
    color, roughness: .27, metalness: .41, emissive: color, emissiveIntensity: .13
  })
  const enamel = shell(body)
  const inlay = shell(accent)
  const metal = shell(gold)
  const lamp = new T.MeshBasicMaterial({color: new T.Color(gold).multiplyScalar(2.1)})
  const foil = new T.MeshStandardMaterial({
    vertexColors: true, roughness: .29, metalness: .35, flatShading: profile !== 'fin'
  })
  const plume = vane(profile, body, accent, gold)
  const outer = vane(profile, accent, gold, body)
  const birdTail = vane('quill', body, accent, gold)

  ball(bird, enamel, 0, .02, 0, .506, .167, .152)
  ball(bird, inlay, -.065, .129, 0, .34, .071, .112)
  ball(bird, enamel, .416, .125, 0, .203, .196, .177)
  ball(bird, metal, .354, .279, 0, .139, .049, .092).rotation.z = -.37
  hoop(bird, metal, .296, .083, 0, .165, .037).rotation.y = pi / 2
  hoop(bird, metal, -.31, .018, 0, .124, .024).rotation.y = pi / 2
  const bill = mesh(bird, new T.ConeGeometry(.084, .303, 6), metal, .695, .088, 0)
  bill.rotation.z = -pi / 2 - .13

  const wings = []
  for (const sign of [-1, 1]) {
    ball(bird, metal, .477, .155, .151 * sign, .074, .069, .037)
    ball(bird, '#131122', .488, .156, .172 * sign, .052, .052, .03)
    ball(bird, lamp, .5, .179, .197 * sign, .018)
    const wing = group(bird, .094, .048, .098 * sign)
    // Mirror the assembly about the fuselage, keeping both hinges in local space.
    wing.scale.z = sign
    const elbow = group(wing, .047, 0, .395)
    ball(wing, enamel, -.062, 0, .191, .27, .099, .332)
    ball(wing, metal, .142, .013, .215, .068, .064, .307)
    ball(elbow, inlay, -.061, .006, .19, .25, .092, .313)
    const pin = mesh(elbow, outer, foil, .118, .022, 0)
    pin.scale.set(.108, 1, 1.278)
    pin.rotation.y = -.24 * rake
    ball(pin, lamp, .19, .047, .83, .37, .034, .128, 12)
    const tips = []
    for (let k = 0; k < count; k++) {
      const u = k / (count - 1)
      const feather = mesh(elbow, k === count - 1 ? outer : plume, foil,
        .052 - .32 * u, .007 - .024 * k, .024 - .137 * u)
      const angle = -(.145 + rake * .27 + (.608 + .29 * rake) * u)
      feather.scale.set(.109 + .271 / count, 1, 1.14 - .65 * u * u)
      feather.rotation.y = angle
      tips.push([feather, angle])
    }
    const train = mesh(bird, birdTail, foil, -.306, .042, .039 * sign)
    train.scale.set(.106, 1, length)
    const streamer = mesh(bird, outer, foil, -.306, .014, .091 * sign)
    streamer.scale.set(.093, 1, length * .612)
    wings.push({wing, elbow, tips, train, streamer, sign})
  }

  // Absolute-time poses are required by the dual-camera dissolve and seeking.
  return (t, shot) => {
    bird.visible = shot !== 1
    if (!bird.visible) return
    const opening = shot === 0
    const a = t - 3.2
    const glide = opening ? s((t - .79) / .38) : s((a - .54) / .51)
    const beat = (opening ? t : a) * pi * 2 * rate + id * .48
    const stroke = q => (.54 - .37 * glide) * sin(beat - q)
    let dx, dy, dz, bank
    if (opening) {
      const arc = 2.55 * (t - .023)
      bird.position.set(-26.66 - 1.16 * t, 7.55 - 1.98 * sin(arc), .225 + 2.04 * t)
      dx = -1.16
      dy = -5.049 * cos(arc)
      dz = 2.04
      bank = -.66 + .22 * sin(3.24 * t)
      bird.scale.setScalar(.751)
    } else {
      // The return is a descending arc followed by a coordinated bank into the wind.
      bird.position.set(13.31 - 16.48 * a + 9.71 * a * a,
        12.06 - 8.38 * a + 6.07 * a * a, -2.1 + 7.73 * a + .77 * a * a)
      dx = -16.48 + 19.42 * a
      dy = -8.38 + 12.14 * a
      dz = 7.73 + 1.54 * a
      bank = .21 + .43 * Math.exp(-(((a - .86) / .49) ** 2))
      bird.scale.setScalar(2.24)
    }
    bird.position.y -= bird.scale.y * .08 * stroke(.41)
    // Raise the breast during the pullout, with the tail settling behind it.
    const pull = opening ? 0 : Math.exp(-(((a - 1.08) / .35) ** 2))
    bird.rotation.set(bank, -atan2(dz, dx), atan2(dy, hypot(dx, dz)) + .34 * pull, 'YZX')
    for (const {wing, elbow, tips, train, streamer, sign} of wings) {
      wing.rotation.x = -sign * (.24 + .24 * pull + stroke(0) - sign * .086 * bank)
      elbow.rotation.x = .116 - .59 * stroke(.69)
      elbow.rotation.y = -.17 * (.54 - stroke(1.03))
      tips.forEach(([tip, angle], i) => {
        tip.rotation.y = angle - .086 * stroke(i * .16)
        tip.rotation.x = .11 * cos(beat - i * .19) + .17 * stroke(1.05 + .096 * i)
      })
      train.rotation.set(0, -pi / 2 + sign * (.176 + .12 * glide), -.09 + .127 * stroke(.94) - .12 * pull, 'ZXY')
      streamer.rotation.set(0, -pi / 2 + sign * (.41 + .17 * glide), .044 + .13 * stroke(1.34), 'ZXY')
    }
  }
}

// Two banks of contact sparks. A particle leaves the wheel at the rail,
// retaining a fraction of the engine's velocity as gravity pulls it down.
function sparks(train, id) {
  const [, accent, gold] = plumage[id - 40]
  const flecks = new T.InstancedMesh(new T.OctahedronGeometry(1),
    new T.MeshBasicMaterial(), 68)
  train.add(flecks)
  flecks.frustumCulled = false
  const mark = new T.Object3D()
  const color = new T.Color()
  const cool = new T.Color(accent), hot = new T.Color(gold)
  const grain = i => (sin(i * 379.77 + id * 170.21) * 3276.7) % 1
  return (t, shot) => {
    flecks.visible = shot !== 1
    if (!flecks.visible) return
    for (let i = 0; i < flecks.count; ++i) {
      const origin = i % 2 ? -1.275 : -4
      const clock = 2.32 * t + i * .618
      const sequence = Math.floor(clock)
      const p = clock - sequence
      const age = p / 2.32
      const h = grain(i * 97 + sequence)
      const speed = 6.83 + 1.91 * h
      const lift = 2.16 + 2.09 * grain(i * 13 - sequence)
      const pulse = .63 + .37 * pow(cos((t - age) * 11 + origin), 4)
      const strength = (1 - p * p) * pulse
      mark.position.set(origin - speed * age, .023 + age * (lift - 7.42 * age), .818 + age * (2.04 + .72 * h))
      mark.rotation.set(0, .29, -atan2(lift - 14.84 * age, speed), 'YXZ')
      mark.scale.set((.17 + .066 * h) * strength, .032 * strength, .032 * strength)
      mark.updateMatrix()
      flecks.setMatrixAt(i, mark.matrix)
      color.copy(hot).lerp(cool, p * .88).multiplyScalar((3.9 - 2.2 * p) * pulse)
      flecks.setColorAt(i, color)
    }
    flecks.instanceMatrix.needsUpdate = flecks.instanceColor.needsUpdate = true
  }
}

export function crosswind(scene, train, id) {
  const bird = glider(scene, id)
  const wheel = sparks(train, id)
  return (t, shot) => {
    bird(t, shot)
    wheel(t, shot)
  }
}
