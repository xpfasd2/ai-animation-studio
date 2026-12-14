import {performance as animatePilot} from './voyage.js'
import * as T from 'three'
import {
  group,
  mesh,
  box,
  ball,
  cyl,
  hoop,
  line,
  V,
  pi,
  clamp,
  s,
  mix
} from '../model.js'
const {
  sin,
  cos,
  pow,
  abs,
  sqrt,
  sign
} = Math, tau = 2 * pi
let seed = 945

function rnd() {
  return (seed = Math.imul(seed, 1664525) + 1013904223 >>> 0) / 4294967296
}

function surface(textile, repeat = 1) {
  let w = 512,
    data = new Uint8Array(w * w)
  for (let y = 0; y < w; y++)
    for (let x = 0; x < w; x++) {
      let wave = sin(y * pi / 2 + sin(x * pi / 4)) * .52 + sin(x * pi / 2) * .32
      data[y * w + x] = Math.round(128 + ((rnd() - .5) * 82) + (textile ? wave * 50 : (sin(x * .171 + cos(y *
        .279)) + sin(y * .215 + cos(x * .197))) * 13))
    }
  let t = new T.DataTexture(data, w, w, T.RedFormat);
  t.wrapS = t.wrapT = T.RepeatWrapping;
  t.generateMipmaps = true;
  t.minFilter = T.LinearMipMapLinearFilter;
  t.magFilter = T.LinearFilter;
  t.repeat.set(repeat, repeat);
  t.needsUpdate = true;
  return t
}

function shape(g, m, rows, change, n = 64) {
  const geo = new T.BufferGeometry(),
    pos = [],
    idx = [],
    uv = []
  for (let j = 0; j < rows.length; j++) {
    let [y, w, d, cz = 0, p = 1] = rows[j]
    for (let i = 0; i <= n; i++) {
      let a = i * tau / n,
        x = sin(a),
        z = cos(a),
        X = w * sign(x) * pow(abs(x), p),
        Z = d * sign(z) * pow(abs(z), p) + cz
      pos.push(...(change ? change(X, y, Z, a, j) : [X, y, Z]));
      uv.push(i / n, j / (rows.length - 1))
      if (i < n && j < rows.length - 1) {
        let h = j * (n + 1) + i;
        idx.push(h, h + 1, h + n + 1, h + n + 1, h + 1, h + n + 2)
      }
    }
  }
  geo.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new T.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals()
  const normal = geo.attributes.normal
  for (let j = 0; j < rows.length; j++) {
    let k = j * (n + 1),
      a = V().fromBufferAttribute(normal, k).add(V().fromBufferAttribute(normal, k + n)).normalize();
    normal.setXYZ(k, ...a.toArray());
    normal.setXYZ(k + n, ...a.toArray())
  }
  return mesh(g, geo, m)
}
export function pilot(g, style) {
  const S = style,
    F = S === 5,
    snow = S === 3,
    steam = S === 4,
    noir = S === 2
  const pick = (...a) => a[S - 1]
  const grain = surface(false),
    weave = surface(true, 1.5)
  const mat = (color, roughness = .63, metalness = 0, extra = {}) => new T.MeshStandardMaterial({
    color,
    roughness,
    metalness,
    ...extra
  })
  const fabric = (c, k = .00025, leather = false) => mat(c, leather ? .49 : .867, 0, {
    bumpMap: leather ? grain : weave,
    bumpScale: k
  })
  const brass = mat(pick('#ffb136', '#b32815', '#d1edff', '#48eee9', '#ffc200'), .257, .714)
  const gold = mat(pick('#ffe49a', '#fff6ef', '#53ffff', '#ff5995', '#103ddc'), .239, .528)
  const ink = mat('#130f12', .44, .22),
    steel = mat('#343943', .341, .769)
  const cloth = fabric(pick('#291965', '#151517', '#622d97', '#034360', '#1555e5'), .00038)
  const leather = fabric(pick('#181343', '#242019', '#251455', '#0f1f57', '#131529'), .00033, true)
  const leatherHi = fabric(pick('#7545c6', '#201b1e', '#345ebf', '#064d7a', '#ea1722'), .00023, true)
  const scarf = fabric(pick('#7f32c2', '#bb0b09', '#28eac4', '#ff2983', '#eb0a27'), .00034)
  const fleece = fabric(pick('#ecae33', '#ece1d3', '#c687ff', '#43dfef', '#ffce0b'), .00064)
  const stitch = mat(pick('#dea560', '#60768e', '#e5d4bf', '#e6a94d', '#ffdc8b'), .67)
  const glass = mat(pick('#3c6f81', '#1d2c44', '#df6529', '#0b7774', '#296e89'), F ? .214 : .093, .816, {
    envMapIntensity: 1.85
  })
  const root = group(g, 0, 0, .348),
    body = group(root, 0, 1.143, 0),
    neck = group(body, 0, .391, 0)
  const head = group(neck, 0, .12, .01)
  const H = pick(1.32, 1.33, 1.27, 1.31, 1.38)
  head.scale.setScalar(H)
  cyl(body, leather, 0, .378, 0, .072, .247, .087)
  const lit = (c, p = 1.3) => new T.MeshBasicMaterial({
    color: new T.Color(c).multiplyScalar(p)
  })
  let light = lit(pick('#ffcf5c', '#dc1111', '#68fafc', '#12ffeb', '#ffcf00'), S === 2 ? 1.1 : 2.97)
  let pupil = lit('#080719', .7),
    milk = lit('#fffff5', 1.51),
    ruby = mat('#be1011')
  let blink = [],
    moves = []

  function eye(p, x, y, z, scale, c = milk) {
    let v = group(p, x, y, z);
    v.scale.setScalar(scale)
    v.rotation.y = 2.76 * x
    let lid = group(v)
    ball(lid, c, 0, 0, 0, .011, .022, .005)
    blink.push(lid)
    return lid
  }

  function facet(p, m, x, y, z, a, b, c) {
    let o = mesh(p, new T.OctahedronGeometry(1), m, x, y, z);
    o.scale.set(a, b, c)
    return o
  }

  function ray(p, m, x, y, z, r) {
    let a = group(p, x, y, z)
    for (let k = 0; k < 2; k++) facet(a, m, 0, 0, 0, r * .189, r * (1 - .34 * k), r * .168).rotation.z = pi *
      .5 * k
    return a
  }
  if (S === 1) {
    let face = mat('#090420', .199, .522, {
      envMapIntensity: .37
    })
    ball(head, face, 0, 0, 0, .118, .127, .112, 56)
    hoop(head, brass, 0, 0, .041, .115, .007)
    let crown = group(head, 0, .019, -.083)
    for (let j = 0; j < 3; j++) {
      let m = hoop(crown, j === 0 ? light : brass, 0, 0, 0, .152 + j * .028, .0024 + j * .00064)
      m.rotation.y = .1 * j
    }
    for (let i = 0; i < 24; i++) {
      let p = group(crown);
      p.rotation.z = i * pi / 12
      let len = i % 3 ? .024 : .066
      facet(p, i % 3 ? brass : light, 0, .189 + .42 * len, 0, .006, len, .004)
    }
    for (let i = 0; i < 8; i++) {
      let a = group(crown);
      a.rotation.z = i * pi / 4
      ball(a, i % 2 ? brass : light, 0, .157, 0, .009)
    }
    let ring = group(head, 0, .099, 0)
    hoop(ring, brass, 0, 0, 0, .156, .004, true)
    for (let i = 0; i < 7; i++) {
      let p = group(ring);
      p.rotation.y = i * 2 * pi / 7
      ball(p, i % 2 ? light : scarf, 0, 0, .156, .007 + i * .0014)
    }
    moves.push(t => {
      crown.rotation.z = .454 * t;
      ring.rotation.set(-.22 + .064 * sin(t * 5), t * 1.61, .266, 'ZXY')
    })
    for (let j of [-1, 1]) {
      let l = eye(head, j * .042, .012, .106, 1.13, light)
      ray(l, milk, 0, 0, .004, .018)
      line(head, brass, [
        [j * .017, -.073, .092],
        [j * .068, -.052, .087],
        [j * .1, -.013, .056],
        [j * .116, .01, .036]
      ], .002)
    }
    ray(head, light, 0, .067, .096, .028)
    for (let i = 0; i < 48; i++) {
      let x = rnd() * .183 - .091,
        y = rnd() * .16 - .07
      if (Math.hypot(x, y) > .101 || abs(y - .012) < .029) continue
      ball(head, milk, x, y, .111 * sqrt(1 - (x / .118) ** 2 - (y / .127) ** 2), .0015)
    }
  } else if (S === 2) {
    const white = mat('#fff8e9', .61),
      red = mat('#ce100c', .67)
    ball(head, pupil, 0, 0, -.021, .115, .131, .108)
    let mask = shape(head, white, [
      [-.105, .012, .031, .074],
      [-.088, .057, .064, .043],
      [-.05, .096, .078, .036],
      [.001, .109, .096, .018],
      [.043, .105, .09, .018],
      [.083, .083, .068, .014],
      [.105, .05, .053, .008],
      [.114, .001, .001, .008]
    ])
    let muzzle = ball(head, white, 0, -.05, .102, .056, .044, .047)
    ball(head, pupil, 0, -.04, .143, .019, .011, .011)
    for (let j of [-1, 1]) {
      let e = group(head, j * .082, .108, -.009);
      e.rotation.z = -j * .428
      let ear = cyl(e, white, 0, 0, 0, .002, .174, .062, 24);
      ear.scale.z = .56
      let inner = cyl(e, red, 0, .006, .012, .001, .13, .042, 24);
      inner.scale.z = .536
      let k = group(head, j * .047, .01, .105)
      k.rotation.set(-.11, j * .347, j * .28, 'YXZ')
      let l = ball(k, pupil, 0, 0, 0, .035, .012, .005)
      blink.push({
        scale: {
          set y(y) {
            l.scale.y = .012 * y
          }
        }
      })
      ball(k, light, 0, 0, .002, .006, .009, .004)
      line(k, red, [
        [-.023 * j, .014, 0],
        [.007 * j, .018, .002],
        [.032 * j, .016, .001],
        [.053 * j, .034, -.01]
      ], .0046)
      line(k, pupil, [
        [.019 * j, 0, 0],
        [.034 * j, .002, 0],
        [.049 * j, .016, -.01]
      ], .0033)
      for (let i = 0; i < 3; i++) line(head, red, [
        [.041 * j, -.021 - .011 * i, .109],
        [j * .066, -.014 - i * .011, .1],
        [.092 * j, -.008 - .011 * i, .078]
      ], .0029)
      line(head, pupil, [
        [0, -.047, .147],
        [.011 * j, -.06, .148],
        [.027 * j, -.058, .142]
      ], .0015)
      let cord = group(head, j * .113, -.012, -.017)
      ball(cord, red, 0, 0, 0, .018);
      ball(cord, brass, 0, -.021, 0, .009)
      cyl(cord, red, 0, -.064, 0, .005, .081, .013, 14)
      moves.push(t => cord.rotation.z = .216 * sin(t * 5) + .13 * j)
    }
    facet(head, red, 0, .058, .102, .014, .032, .006)
    for (let j of [-1, 1]) facet(head, red, j * .019, .052, .106, .006, .018, .003).rotation.z = -j * .53
  } else if (S === 3) {
    let face = mat('#21116b', .108, .592, {
      flatShading: true,
      envMapIntensity: .44
    })
    let gem = mat('#14ebee', .08, .554, {
      flatShading: true,
      emissive: '#007789',
      emissiveIntensity: .7
    })
    let lilac = mat('#ec5bfd', .08, .738, {
      flatShading: true,
      emissive: '#751681',
      emissiveIntensity: .513
    })
    mesh(head, new T.IcosahedronGeometry(.122, 1), face).scale.y = 1.07
    for (let j of [-1, 1]) {
      let p = eye(head, j * .042, .012, .111, 1.1, light)
      facet(p, milk, 0, 0, .008, .028, .008, .004).rotation.z = .31 * j
    }
    for (let i = -7; i <= 7; i++) {
      let p = group(head, 0, 0, -.043),
        d = abs(i)
      let h = .096 - .005 * d + .031 * cos(i * 2.95)
      p.rotation.z = i * .252
      let a = facet(p, i % 2 ? lilac : gem, 0, .114 + h * .47, 0, .043, h, .05)
      let b = facet(p, i % 2 ? gem : brass, 0, .108, .082, .025, h * .511, .022)
      moves.push(t => {
        a.rotation.y = i + t * .938;
        b.position.y = .119 + .0033 * sin(t * 7 + i)
      })
    }
    facet(head, light, 0, .068, .094, .016, .028, .012)
    for (let j of [-1, 1]) {
      facet(head, lilac, .081 * j, -.054, .084, .025, .056, .015).rotation.z = -j * .71
      facet(head, light, .107 * j, -.078, .007, .012, .046, .01)
    }
  } else if (S === 4) {
    let skin = mat('#023855', .439, .263, {
      emissive: '#06163c'
    })
    ball(head, skin, 0, 0, 0, .112, .115, .107, 40)
    let cap = mat('#e62d95', .263, .202, {
      emissive: '#d81658',
      emissiveIntensity: .583
    })
    let bell = group(head, 0, .046, -.011)
    shape(bell, cap, [
      [-.006, .163, .161, 0],
      [.003, .186, .174, 0],
      [.032, .162, .153, 0],
      [.081, .14, .139, 0],
      [.127, .101, .107, 0],
      [.151, .035, .047, 0],
      [.154, .001, .001, 0]
    ], (x, y, z, a, i) => [x, y + .01 * cos(a * 13) * (1 - i / 8), z], 96)
    for (let i = 0; i < 26; i++) {
      let v = group(bell);
      v.rotation.y = pi * i / 13
      ball(v, i % 2 ? light : milk, 0, .003 + .009 * cos(i * pi), .165, .021, .009, .009, 12)
      if (!(i % 2)) {
        line(v, light, [
          [0, .01, .172],
          [0, .065, .149],
          [0, .117, .12],
          [0, .15, .043]
        ], .0015)
        ball(v, milk, .015, .062, .146, .006, .007, .006)
      }
    }
    moves.push(t => {
      bell.scale.y = 1 + .077 * cos(t * 7);
      bell.rotation.y = t * .233
    })
    for (let j of [-1, 1]) {
      let l = eye(head, j * .042, .012, .099, 1.17, light)
      for (let q = 0; q < 3; q++) ball(head, light, j * (.052 + q * .013), -.024 + .005 * q, .093 - q * .009,
        .0027)
      for (let i = 0; i < 5; i++) {
        let r = group(head, j * (.107 + i * .008), .042, .055 - .033 * i)
        line(r, i % 2 ? cap : light, [
          [0, 0, 0],
          [.023 * j, -.052, 0],
          [.016 * j, -.128, 0],
          [.032 * j, -.162 - .018 * i, 0]
        ], i % 2 ? .009 : .0026)
        ball(r, light, .032 * j, -.162 - .018 * i, 0, .005)
        moves.push(t => {
          r.rotation.z = .133 * cos(t * 5 + i) + .075 * j;
          r.rotation.x = .217 * sin(t * 6 + i)
        })
      }
    }
    line(head, light, [
      [-.017, -.032, .102],
      [0, -.039, .102],
      [.017, -.032, .102]
    ], .0019)
  } else {
    let red = mat('#fb072b'),
      blue = mat('#082acc'),
      yellow = mat('#ffbe00'),
      white = mat('#faf4ed')
    box(head, blue, -.011, 0, -.022, .173, .203, .165, .031).rotation.z = .212
    let orb = ball(head, white, 0, .004, .01, .125, .128, .113, 48)
    let iris = group(head, 0, .012, .119)
    hoop(iris, pupil, 0, 0, -.006, .067, .007)
    ball(iris, red, 0, 0, -.006, .064, .064, .018)
    for (let i = 0; i < 20; i++) {
      let p = group(iris);
      p.rotation.z = i * pi / 10;
      box(p, i % 2 ? yellow : blue, 0, .054, .005, .008, .022, .007, 0)
    }
    ball(iris, pupil, 0, 0, .009, .042, .042, .014)
    ball(iris, milk, -.016, .02, .022, .012)
    blink.push(iris)
    moves.push(t => iris.position.x = .042 - .043 * s((t - 2.2) / .5) + .009 * cos(t * 7))
    hoop(head, yellow, 0, 0, 0, .155, .017).rotation.x = .23
    let top = group(head, 0, .116, 0);
    top.rotation.z = -.311
    cyl(top, red, 0, .049, 0, .001, .145, .067, 32)
    ball(top, light, 0, .13, 0, .021)
    for (let i = 0; i < 12; i++) {
      let v = group(head);
      v.rotation.z = pi * i / 6;
      box(v, i % 2 ? red : yellow, 0, .156, -.019, .034, .057, .036, .004)
    }
    for (let j of [-1, 1]) ball(head, blue, j * .13, .006, 0, .025, .05, .049)
  }

  function maskTick(t) {
    for (let cb of moves) cb(t)
    let b = 1 - .954 * Math.exp(-(((t - 2.52) / .053) ** 2))
    for (let e of blink) e.scale.y = b
  }
  const shirt = [
    [-.346, .21, .118],
    [-.305, .222, .142],
    [-.274, .208, .129],
    [-.187, .188, .126],
    [-.091, .201, .136],
    [.091, .216, .143],
    [.22, .229, .135],
    [.276, .217, .119],
    [.322, .137, .094],
    [.337, .079, .068]
  ]
  shape(body, cloth, shirt, (x, y, z, a) => [x + .005 * sin(7 * a + y * 4), y + .005 * cos(a * 6), z + .004 *
    cos(a * 9 + y * 4)
  ])
  for (let j of [-1, 1]) {
    line(body, leather, [
      [j * .137, .286, -.094],
      [j * .165, .299, .049],
      [j * .124, .203, .121],
      [j * .092, .066, .151],
      [j * .125, -.178, .114]
    ], .022)
    for (let y of [.062, .141, .223]) {
      ball(body, brass, j * .117, y, .158, .011, .012, .006)
    }
    let snap = group(body, j * .102, .094, .168);
    snap.rotation.z = -j * .18
    for (let i = 0; i < 4; i++) {
      let q = group(snap);
      q.rotation.z = i * pi / 2;
      box(q, brass, 0, .027, 0, .056, .006, .008, .002)
    }
    if (steam)
      for (let i = 0; i < 4; i++) ball(body, brass, j * .212, .256 - i * .016, 0, .102, .014, .121)
  }
  for (let i = 0; i < 5; i++) ball(body, brass, 0, .162 - i * .082, .146, .012, .012, .006)
  let lap = group(body, 0, .293, 0)
  for (let j of [-1, 1]) {
    let l = ball(lap, fleece, j * .096, -.006, .096, .065, .131, .048)
    l.rotation.z = -j * .581
  }
  for (let i = 0; i < 4; i++) {
    let ring = hoop(body, scarf, 0, .322 + i * .019, .014, .119 - i * .002, .032, true)
    ring.scale.x = 1.146;
    ring.rotation.y = .124 * cos(i * 4.6);
    ring.rotation.x += .134 * sin(i * 2.06)
  }
  ball(body, scarf, -.143, .311, .146, .069, .056, .061)
  let scarfGeo = new T.PlaneGeometry(1, 1, 30, 4)
  let ribbon = mesh(body, scarfGeo, scarf);
  scarf.side = T.DoubleSide;
  ribbon.frustumCulled = false
  let limbs = [-1, 1].map(j => {
    let upper = group(body),
      fore = group(body),
      hand = group(body)
    for (let part of [fore, upper]) {
      ball(part, cloth, 0, .139, 0, .082, .192, .082, 24)
      for (let k = 0; k < 3; k++) {
        let r = hoop(part, cloth, 0, .047 + k * .031, 0, .067 + k * .004, .012, true);
        r.rotation.x += .126 * cos(k * 2.2)
      }
    }
    cyl(fore, leather, 0, .246, 0, .068, .086, .073, 24)
    hoop(fore, brass, 0, .247, 0, .071, .005, true)
    ball(hand, leatherHi, 0, 0, 0, .053, .053, .065)
    for (let k = -1; k <= 2; k++) {
      let f = ball(hand, leatherHi, -j * .019, .03, (k - .5) * .023, .051, .026, .016, 16)
      f.rotation.z = .476 * j
    }
    ball(hand, leather, .022 * j, .053, .023, .022, .042, .032)

    function bone(p, a, b) {
      let v = b.clone().sub(a);
      p.position.copy(a);
      p.scale.y = v.length() / .278;
      p.quaternion.setFromUnitVectors(V(0, 1, 0), v.normalize())
    }
    return (target) => {
      let start = V(j * .207, .246, 0),
        mid = start.clone().lerp(target, .481)
      let reach = Math.sqrt(Math.max(.011, .334 ** 2 - .25 * target.distanceToSquared(start)))
      mid.addScaledVector(V(j * .389, -.813, -.232).normalize(), reach)
      bone(upper, start, mid);
      bone(fore, mid, target);
      hand.position.copy(target);
      hand.rotation.z = -j * .295
    }
  })
  let scope = group(body)
  const pose = animatePilot(39 + S, body, g, scope, glass, gold, blink)
  for (let [z, r, len, c] of [
      [.024, .026, .044, ink],
      [.066, .02, .081, brass],
      [.174, .026, .153, gold],
      [.299, .032, .182, leather],
      [.424, .041, .162, brass],
      [.498, .048, .048, leatherHi],
      [.526, .05, .022, brass],
      [.539, .045, .006, glass]
    ]) {
    cyl(scope, c, 0, 0, z, r, len, r, 44).rotation.x = pi / 2
  }
  for (let [z, r] of [
      [.011, .027],
      [.098, .027],
      [.206, .032],
      [.232, .034],
      [.346, .037],
      [.409, .042],
      [.467, .044],
      [.498, .048],
      [.53, .051]
    ]) hoop(scope, gold, 0, 0, z, r, .0037)
  for (let j of [-1, 1]) {
    cyl(root, cloth, .105 * j, .563, 0, .092, .709, .073)
    cyl(root, leather, .105 * j, .211, 0, .083, .318, .076)
    ball(root, leather, .105 * j, .069, .052, .088, .067, .162)
  }
  return t => {
    maskTick(t)
    let lower = s((t - 2.061) / .667),
      look = s((t - 2.357) / .621),
      nod = sin(lower * pi)
    root.rotation.set(.028 + .046 * sin(t * 3.87), .291, .024 * cos(t * 3.2))
    body.rotation.x = .113 + .048 * nod
    const {pitch,yaw,tilt,settle,hand} = pose(t)
    neck.rotation.set(.137 - .221 * look + .091 * nod + pitch, .213 - .516 * look + yaw,
      -.026 + .073 * nod + tilt, 'YXZ')
    let eye = V(F ? 0 : .042, .012, F ? .148 : S === 1 || snow ? .116 : .111).multiplyScalar(H).add(head.position)
      .applyEuler(neck.rotation).add(neck.position)
    scope.position.copy(eye.lerp(V(-.099, .091, .269), lower));
    scope.position.z += .059 * nod
    scope.position.y -= settle
    scope.rotation.set(.241 - .101 * lower + .078 * nod + settle*2.67,
      .348 - .317 * lower - .114 * nod, -.062*nod, 'YXZ')
    limbs[1](V(.034, -.042, .277).applyEuler(scope.rotation).add(scope.position))
    limbs[0](hand())
    let a = scarfGeo.attributes.position
    for (let i = 0; i < a.count; i++) {
      let u = i % 31 / 30,
        v = Math.floor(i / 31) / 4 - .5
      const gust = s((t-2.293-u*.17)/.219) - s((t-2.638-u*.17)/.348)
      a.setXYZ(i, -.143 - u * .662, .295 + v * .089 + u * (.101*gust + .094 * sin(8 * u - 10 * t) + .044 * cos(12 * u -
        17 * t) - .028), .144 - .248 * u + u * (.053 + .046 * v) * sin(13 * u - t * 9.1))
    }
    a.needsUpdate = true;
    scarfGeo.computeVertexNormals()
  }
}
