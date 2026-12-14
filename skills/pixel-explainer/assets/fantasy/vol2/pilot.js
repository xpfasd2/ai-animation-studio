import {performance as animatePilot} from '../vol1/voyage.js'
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
  const brass = mat(pick('#eba832', '#edb427', '#ffb540', '#ffad08', '#ffbf53'), .246, .676)
  const gold = mat(pick('#ffe9a1', '#fff3ae', '#fff3e1', '#ff5205', '#ffdfab'), .228, .476)
  const ink = mat('#1d1020', .39, .19)
  const cloth = fabric(pick('#075654', '#30601a', '#35a2cf', '#400b13', '#19116a'), .00038)
  const leather = fabric(pick('#4c2411', '#4b220c', '#c51c59', '#130d28', '#0e0b2c'), .00033, true)
  const leatherHi = fabric(pick('#a16a35', '#b77039', '#fff5df', '#821107', '#31216a'), .00023, true)
  const scarf = fabric(pick('#b55015', '#e43709', '#f83780', '#da2905', '#ce0735'), .00034)
  const fleece = fabric(pick('#ffd17a', '#ebe79b', '#fff6e6', '#fa7415', '#ffba32'), .00064)
  const glass = mat(pick('#3c6f81', '#1d2c44', '#df6529', '#0b7774', '#296e89'), F ? .214 : .093, .816, {
    envMapIntensity: 1.85
  })
  const root = group(g, 0, 0, .348),
    body = group(root, 0, 1.143, 0),
    neck = group(body, 0, .391, 0)
  const head = group(neck, 0, .12, .01)
  const H = pick(1.295, 1.352, 1.318, 1.333, 1.348)
  head.scale.setScalar(H)
  cyl(body, leather, 0, .378, 0, .072, .247, .087)
  const lit = (c, p = 1.3) => new T.MeshBasicMaterial({
    color: new T.Color(c).multiplyScalar(p)
  })
  let light = lit(pick('#ffcf5c', '#dafb68', '#fff1cc', '#ff9305', '#7bffff'), S === 4 ? 4.19 : 1.86)
  const pupil = mat('#0f0817', .262, .173, {
      envMapIntensity: .31
    }),
    milk = lit('#fffcf6', 1.225)
  const ivory = mat('#f8eabd'),
    blush = mat('#ff6b6a'),
    aqua = mat('#098991', .274, .37)
  let blink = [],
    moves = []

  function eye(p, x, y, z, scale, c = milk, w = .013, h = .021) {
    let v = group(p, x, y, z);
    v.scale.setScalar(scale)
    v.rotation.y = 2.76 * x
    let lid = group(v)
    ball(lid, c, 0, 0, 0, w, h, .009)
    ball(lid, milk, -w * .27, h * .44, .008, w * .272, h * .189, .0028)
    blink.push(lid)
    return lid
  }

  function facet(p, m, x, y, z, a, b, c) {
    let o = mesh(p, new T.OctahedronGeometry(1), m, x, y, z);
    o.scale.set(a, b, c)
    return o
  }

  function smile(p, y, z) {
    line(p, pupil, [
      [-.016, y, z - .001],
      [0, y - .009, z + .001],
      [.016, y, z - .001]
    ], .0021)
  }
  if (S === 1) {
    // A wind-up owl, brass escapements in both eyes.
    const shell = mat('#044048', .316, .42),
      rim = mat('#a56023', .334, .65)
    ball(head, shell, 0, 0, -.008, .124, .133, .119, 44)
    let key = group(head, 0, .116, -.026)
    cyl(key, brass, 0, .038, 0, .013, .103, .013, 24)
    for (let i = 0; i < 3; i++) hoop(key, i === 1 ? gold : rim, 0, .017 * i, 0, .027, .006, true)
    for (let j of [-1, 1]) hoop(key, brass, j * .029, .102, 0, .031, .008)
    moves.push(t => key.rotation.y = 1.94 * t + .264 * sin(7 * t))
    for (let j of [-1, 1]) {
      let face = group(head, .052 * j, .013, .071);
      face.rotation.y = .18 * j
      ball(face, ivory, 0, -.009, 0, .074, .082, .038, 40)
      cyl(face, rim, 0, 0, .036, .058, .044, .061, 48).rotation.x = pi / 2
      hoop(face, brass, 0, 0, .059, .053, .006)
      cyl(face, shell, 0, 0, .059, .049, .006, .049, 40).rotation.x = pi / 2
      let gear = group(face, 0, 0, .065)
      hoop(gear, light, 0, 0, 0, .035, .002)
      for (let i = 0; i < 18; i++) {
        let t = group(gear);
        t.rotation.z = i * pi / 9
        box(t, i % 3 ? brass : light, 0, .04, 0, .006, .011, .005, 0)
      }
      moves.push(t => gear.rotation.z = j * (.772 * t + .19 * sin(3 * t)))
      let k = eye(face, 0, 0, .069, 1, pupil, .027, .03)
      ball(k, light, 0, 0, .009, .012, .019, .003)
      ball(k, milk, -.007, .009, .013, .005)
      for (let i = 0; i < 3; i++) {
        let f = ball(head, i === 1 ? brass : shell, j * (.082 + .012 * i), .091 - i * .01, .068, .022, .077,
          .023)
        f.rotation.z = -j * (.79 + i * .112)
      }
      for (let i = 0; i < 3; i++) facet(head, i === 1 ? brass : shell, j * (.048 + .017 * i), -.053, .092 -
        i * .007, .009, .024, .011).rotation.z = -.33 * j
      let w = group(body, .209 * j, .274, 0)
      for (let i = 0; i < 5; i++) ball(w, i % 2 ? shell : brass, j * (i * .016), .017 * i - .052, .041, .046,
        .103, .089).rotation.z = -j * (.131 * i + .405)
    }
    facet(head, brass, 0, -.027, .139, .023, .046, .034)
  } else if (S === 2) {
    const cream = mat('#ffe2a0', .76),
      leaf = mat('#83c921'),
      cherry = mat('#e6340a', .38, .05),
      cap = group(head, 0, .068, .001)
    ball(head, cream, 0, 0, 0, .118, .116, .104, 40)
    ball(cap, ivory, 0, .005, -.017, .177, .037, .157, 52)
    shape(cap, cherry, [
      [.001, .18, .157, -.018],
      [.016, .188, .168, -.018],
      [.08, .142, .138, -.02],
      [.132, .081, .089, -.012],
      [.153, .028, .034, -.008],
      [.156, .001, .001, -.008]
    ], (x, y, z, a, k) => [x - .033 * k / 5, y + .005 * sin(6 * a) * (1. - k * .18), z], 64)
    for (let i = 0; i < 27; i++) {
      let a = i * 2.39996,
        b = i % 3,
        h = [.031, .077, .121][b],
        R = [.18, .148, .103][b],
        u = group(cap, -b * .008, 0, -.017)
      u.rotation.y = a
      let spot = ball(u, ivory, 0, h, R - .006, .016 + rnd() * .012, .021, .012, 16);
      spot.rotation.x = -.55
    }
    for (let i = 0; i < 22; i++) {
      let p = group(cap);
      p.rotation.y = i * pi / 11;
      ball(p, ivory, 0, -.007, .149, .024, .016, .033, 16)
    }
    for (let j of [-1, 1]) {
      let e = group(head, .11 * j, -.003, -.007);
      e.rotation.z = -j * 1.041
      ball(e, leaf, 0, .032, 0, .03, .057, .014)
      line(e, cloth, [
        [0, .003, .015],
        [0, .031, .014],
        [0, .071, .009]
      ], .0019)
      eye(head, j * .044, .002, .098, 1.058, pupil)
      ball(head, blush, j * .068, -.023, .083, .017, .009, .007)
      let arm = group(body, .183 * j, .283, .008)
      for (let i = 0; i < 5; i++) ball(arm, i % 2 ? leaf : cloth, j * .019 * i, -.013 * i, .068 - .033 * i,
        .041, .107, .048).rotation.z = -j * (1.34 + .18 * i)
    }
    smile(head, -.021, .101)
    let sprout = group(cap, -.058, .132, -.011)
    line(sprout, leaf, [
      [0, 0, 0],
      [-.014, .038, 0],
      [0, .076, 0]
    ], .0053)
    for (let j of [-1, 1]) ball(sprout, leaf, j * .029, .074, 0, .018, .04, .009).rotation.z = -j * 1.23
    ball(sprout, light, 0, .086, 0, .011)
    let firefly = group(head)
    ball(firefly, light, 0, 0, 0, .011);
    ball(firefly, leather, .009, .005, .0, .007)
    for (let j of [-1, 1]) ball(firefly, milk, 0, .013, .007 * j, .006, .012, .004).rotation.x = .64 * j
    moves.push(t => {
      sprout.rotation.z = .188 * cos(3.64 * t);
      cap.rotation.z = .072 * sin(t * 3.65);
      firefly.position.set(-.164 + .027 * sin(t * 4.14), .092 + .072 * sin(t * 4.83), .128 + .046 * cos(
        t * 6))
    })
  } else if (S === 3) {
    const cake = mat('#fff8ea', .832),
      jelly = mat('#ea4889', .416),
      jam = mat('#ec829f'),
      mint = mat('#23cbcb')
    ball(head, cake, 0, 0, 0, .128, .113, .109, 44)
    for (let j of [-1, 1]) {
      let ear = group(head, .049 * j, .054, -.012)
      ball(ear, cake, 0, .089, 0, .042, .111, .029, 32)
      ball(ear, jam, 0, .097, .013, .026, .084, .018, 28)
      moves.push(t => {
        ear.rotation.z = -j * (.334 + .15 * sin(t * 4.62 + j));
        ear.rotation.x = -.241 - .21 * cos(t * 4.63 + j)
      })
      eye(head, j * .046, .011, .101, 1.06, pupil, .013, .019)
      ball(head, jam, j * .074, -.018, .087, .022, .012, .007)
      ball(head, cake, j * .015, -.028, .104, .019, .013, .007)
    }
    for (let j of [-1, 1]) line(head, pupil, [
      [0, -.022, .116],
      [.009 * j, -.032, .114],
      [.02 * j, -.027, .111]
    ], .00165)
    ball(head, jelly, 0, -.012, .113, .009, .006, .007)
    let icing = group(head, -.072, .089, .055)
    for (let i = 0; i < 10; i++) {
      let a = i * pi / 5
      ball(icing, cake, .034 * cos(a), .005, .033 * sin(a), .018, .021, .018)
    }
    ball(icing, jelly, 0, .034, 0, .031)
    line(icing, cloth, [
      [.002, .061, 0],
      [.011, .087, .004],
      [.033, .096, .009]
    ], .0023)
    ball(icing, mint, .024, .079, .003, .009, .019, .007).rotation.z = -1.013
    for (let i = 0; i < 18; i++) {
      let x = rnd() * .118 - .041,
        y = .047 + rnd() * .047,
        z = .11 * sqrt(Math.max(.024, 1. - (x / .131) ** 2 - (y / .118) ** 2))
      cyl(head, [mint, jelly, brass][i % 3], x, y, z, .0028, .013, .0029, 9).rotation.z = i * 2.456
    }
  } else if (S === 4) {
    const charcoal = mat('#240b23', .3, .648),
      red = mat('#a70e04', .356, .319, {
        emissive: '#700501'
      }),
      fire = lit('#ff4402', 2.981)
    ball(head, charcoal, 0, 0, -.005, .119, .119, .114, 44)
    for (let j of [-1, 1]) {
      let face = ball(head, red, .056 * j, .023, .066, .061, .075, .036)
      face.rotation.z = -j * .376
      let l = eye(head, .046 * j, .008, .109, 1, light, .027, .012)
      l.parent.rotation.z = j * .364
      ball(l, pupil, 0, 0, .01, .004, .011, .003)
      let cheek = group(head, j * .088, -.029, .079)
      for (let i = 0; i < 3; i++) {
        let a = facet(cheek, [brass, red, fire][i], .008 * i * j, -.005 * i, 0, .012, .058 - .006 * i, .012)
        a.rotation.z = -.727 * j
      }
      for (let i = 0; i < 5; i++) {
        let p = group(head, .047 * j, .049 - i * .012, .098 - i * .017)
        let h = .084 + i * .0089
        facet(p, i % 2 === 0 ? brass : red, 0, h * .81, 0, .021, h, .013)
        facet(p, i % 2 === 0 ? fire : light, 0, h * 1.19, .009, .008, h * .56, .006)
        moves.push(t => {
          p.rotation.z = -j * (.74 + .075 * i + .08 * cos(t * 5.07 + i));
          p.rotation.x = -.33 - .117 * cos(t * 6.27 - i)
        })
      }
      let shoulder = group(body, .139 * j, .253, -.038)
      for (let i = 0; i < 6; i++) {
        let pen = group(shoulder, j * (.109 - .021 * i), i * .016, 0)
        facet(pen, i % 2 ? charcoal : red, 0, .114, 0, .044, .179, .042)
        facet(pen, i % 2 ? fire : brass, 0, .124, .029, .018, .166, .016)
        moves.push(t => {
          pen.rotation.z = -j * (1.46 - .194 * i + .095 * sin(t * 5 + i))
        })
      }
    }
    for (let i = -2; i <= 2; i++) {
      let plume = group(head, .025 * i, .081, -.019)
      let h = .156 - .024 * abs(i)
      facet(plume, red, 0, h * .52, 0, .033, h * .66, .03)
      facet(plume, fire, 0, h * .62, .017, .022, h * .72, .021)
      moves.push(t => {
        plume.rotation.z = -i * .246 + .075 * cos(t * 6 + 2 * i);
        plume.rotation.x = -.38 - .192 * sin(t * 6 + .3 * i)
      })
    }
    facet(head, brass, 0, -.019, .111, .026, .051, .046)
    facet(head, light, 0, .053, .101, .012, .026, .006)
  } else {
    // Mosaic butterfly with articulated, leaded-glass wings.
    const lead = mat('#151434', .235, .455),
      face = mat('#142576', .26, .544, {
        envMapIntensity: .641
      })
    const colors = ['#028edc', '#ff1a38', '#2f39ca', '#f47d00', '#03d697', '#9820db', '#ffe474']
    const glasswork = colors.map(c => mat(c, .26, .337, {
      emissive: c,
      emissiveIntensity: .539
    }))
    ball(head, face, 0, 0, 0, .109, .117, .11, 44)
    for (let j of [-1, 1]) {
      let l = eye(head, j * .042, .012, .102, 1, light, .012, .022)
      line(head, brass, [
        [.029 * j, .092, 0],
        [.046 * j, .153, .01],
        [.097 * j, .183, .036],
        [.116 * j, .147, .028]
      ], .0041)
      ball(head, light, .116 * j, .147, .028, .008)
      for (let a = 0; a < 3; a++) facet(head, glasswork[a + 1], (.062 + .013 * a) * j, -.022 - .008 * a,
        .087 - .007 * a, .006, .013, .006).rotation.z = -j * .67
      let w = group(head, j * .079, .002, -.016)

      function wing(P, Q, R, cidx) {
        let p = new T.Shape()
        p.moveTo(...P);
        p.quadraticCurveTo(Q[0], Q[1], R[0], R[1]);
        p.lineTo(.0, .0);
        p.closePath()
        let geo = new T.ExtrudeGeometry(p, {
          depth: .008,
          bevelEnabled: false,
          curveSegments: 8
        })
        let fl = mesh(w, geo, glasswork[cidx % 7]);
        fl.material.side = T.DoubleSide
        line(w, lead, [
          [P[0], P[1], .009],
          [(P[0] + R[0] + 2 * Q[0]) / 4, (P[1] + R[1] + 2 * Q[1]) / 4, .009],
          [R[0], R[1], .009]
        ], .0051)
        line(w, brass, [
          [P[0], P[1], .011],
          [P[0] * .5, P[1] * .5, .011],
          [0, 0, .011]
        ], .0022)
      }
      let points = [
        [.004, .088],
        [.031, .13],
        [.109, .177],
        [.174, .181],
        [.175, .12],
        [.128, .051],
        [.08, .012],
        [.116, -.041],
        [.108, -.095],
        [.077, -.126],
        [.03, -.092],
        [.006, -.056]
      ]
      for (let i = 0; i < points.length - 1; i++) {
        let a = points[i],
          b = points[i + 1]
        wing(a, [(a[0] + b[0]) * .532 + .006, (a[1] + b[1]) * .536], b, [2, 0, 4, 1, 3, 2, 4, 1, 5, 2, 6][i])
        ball(w, brass, a[0], a[1], .008, .0061)
      }
      for (let [x, y, k] of [
          [.101, .089, 1],
          [.069, -.052, .59]
        ]) {
        hoop(w, brass, x, y, .014, k * .044, .004)
        ball(w, glasswork[k === 1 ? 1 : 0], x, y, .016, k * .038, k * .038, .009)
        for (let i = 0; i < 8; i++) {
          let a = pi * i / 4;
          ball(w, i % 2 ? light : gold, x + .023 * k * cos(a), y + .023 * k * sin(a), .022, k * .006, k *
            .012, .005).rotation.z = a - pi / 2
        }
        ball(w, light, x, y, .023, k * .009)
      }
      w.scale.x = j
      moves.push(t => {
        w.rotation.y = j * (.461 + .322 * cos(t * 6.43));
        w.rotation.z = .127 * j * sin(t * 6.43)
      })
    }
    hoop(head, brass, 0, 0, .019, .113, .006)
    facet(head, brass, 0, .072, .083, .022, .047, .017)
    facet(head, glasswork[1], 0, .071, .092, .016, .031, .012)
    smile(head, -.032, .103)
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
  const pose = animatePilot(44 + S, body, g, scope, glass, gold, blink)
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
    let eye = V(S === 1 ? .054 : .043, S === 2 ? .002 : .012, S === 1 ? .151 : .115).multiplyScalar(H).add(
      head.position).applyEuler(neck.rotation).add(neck.position)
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
