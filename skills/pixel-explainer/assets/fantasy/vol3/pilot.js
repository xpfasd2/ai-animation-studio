import {performance as animatePilot} from '../vol1/voyage.js'
import {
  palette
} from './palette.js'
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
    angular = S === 5,
    steam = S === 4 || S === 10
  const pick = (...a) => a[S - 1],
    sw = palette(S)
  const grain = surface(false),
    weave = surface(true, 1.48)
  const mat = (color, roughness = .48, metalness = .0, extra = {}) => new T.MeshStandardMaterial({
    color,
    roughness,
    metalness,
    ...extra
  })
  const fabric = (c, leather = false) => mat(c, leather ? .468 : .818, .01, {
    bumpMap: leather ? grain : weave,
    bumpScale: .00034
  })
  const glow = (c, l = 1.64) => new T.MeshBasicMaterial({
    color: new T.Color(c).multiplyScalar(l)
  })
  const gold = mat(S === 2 ? '#184ab3' : '#ffbf40', .229, .65),
    brass = mat(sw.trim, .249, .546)
  const ink = mat('#110d1a', .428, .173),
    steel = mat('#343943', .341, .769),
    milk = mat('#fff7e9', .337)
  const cloth = fabric(sw.coat),
    leather = fabric(sw.dark, true),
    leatherHi = fabric(S === 1 ? '#743b1f' : sw.coat, true),
    scarf = fabric(sw.accent),
    fleece = fabric(sw.trim)
  const light = glow(sw.light, 2.324),
    spark = glow('#fffdf3', 1.681),
    glass = mat('#067088', .131, .743)
  const root = group(g, 0, 0, .348),
    body = group(root, 0, 1.143, 0),
    neck = group(body, 0, .391, 0)
  const head = group(neck, 0, .12, .01)
  const H = pick(1.35, 1.302, 1.362, 1.291, 1.32, 1.233, 1.377, 1.412, 1.273, 1.263)
  head.scale.setScalar(H)
  cyl(body, leather, 0, .378, 0, .072, .247, .087)
  const tick = [],
    blink = []
  const cheeks = mat('#fe7e67')

  function oval(p, c, x, y, z, w, h = w, d = w, n = 28) {
    return ball(p, c, x, y, z, w, h, d, n)
  }

  function cut(p, c, x, y, z, w, h, d) {
    let o = mesh(p, new T.OctahedronGeometry(1), c, x, y, z)
    o.scale.set(w, h, d);
    return o
  }

  function eye(p, x, y, z, c = ink, w = .012, h = .022) {
    let l = group(p, x, y, z);
    l.rotation.y = x * 2.69
    oval(l, c, 0, 0, 0, w, h, .007)
    oval(l, spark, -w * .24, h * .39, .0058, w * .33, h * .222, .0022, 12)
    blink.push(l);
    return l
  }

  function smile(p, y, z, clr = ink, w = .019) {
    line(p, clr, [
      [-w, y, z - .002],
      [0, y - .008, z],
      [w, y, z - .002]
    ], .0022, 12)
  }

  function faceTick(t) {
    let u = 1 - .974 * Math.exp(-(((t - 2.531) / .051) ** 2))
    blink.forEach(l => l.scale.y = u);
    tick.forEach(f => f(t))
  }
  const pair = [-1, 1]
  if (S === 1) {
    // A bookworm in a mortarboard, with wing-like leaves of paper.
    let leaf = mat('#a4cd37'),
      peel = mat('#75aa24')
    oval(head, peel, 0, -.045, -.023, .12, .089, .119)
    oval(head, leaf, 0, .014, 0, .126, .115, .115, 44)
    for (let j of pair) {
      let e = group(head, .049 * j, .009, .109)
      e.rotation.y = .312 * j
      hoop(e, ink, 0, 0, .009, .045, .0064)
      hoop(e, gold, 0, 0, .014, .046, .0025)
      eye(e, 0, 0, .002, ink, .012, .021)
      oval(head, cheeks, j * .066, -.035, .089, .015, .007, .008)
      line(e, ink, [
        [j * .041, 0, .006],
        [j * .061, .007, -.023],
        [j * .076, .009, -.097]
      ], .0031)
      let page = group(body, .181 * j, .14, -.115)
      for (let i = 0; i < 8; i++) {
        let a = box(page, i === 0 ? leather : i % 2 ? milk : fleece, .035 * j * i, .047 + .02 * i, .014 * i,
          .183, .329, .012, .004)
        a.rotation.z = -j * (.024 + .117 * i)
      }
      tick.push(t => page.rotation.z = .091 * j * sin(6.82 * t))
    }
    smile(head, -.038, .104)
    line(head, ink, [
      [-.008, .016, .137],
      [0, .02, .139],
      [.008, .016, .137]
    ], .004)
    const hat = group(head, 0, .106, -.017);
    hat.rotation.z = -.16
    cyl(hat, cloth, 0, 0, 0, .097, .063, .111, 42)
    let book = group(hat, 0, .049, 0);
    book.rotation.y = .34
    box(book, milk, 0, 0, 0, .277, .025, .222, .005)
    for (let j of pair) box(book, leather, 0, .015 * j, 0, .289, .008, .232, .004)
    box(book, scarf, -.14, 0, 0, .015, .037, .234, .003)
    box(book, scarf, .074, -.007, .136, .021, .005, .062, .001)
    oval(book, gold, 0, .024, 0, .015, .009, .015)
    let tassel = group(book, -.147, .018, .123)
    line(book, gold, [
      [0, .029, .0],
      [-.044, .031, .044],
      [-.147, .021, .123]
    ], .0034)
    cyl(tassel, gold, 0, -.048, 0, .003, .102)
    oval(tassel, light, 0, -.099, 0, .009)
    cyl(tassel, scarf, 0, -.127, 0, .006, .046, .016, 16)
    tick.push(t => tassel.rotation.z = -.19 + .154 * cos(4.71 * t))
  } else if (S === 2) {
    const glaze = mat('#fffdf0', .213, .091),
      blue = mat('#0945b6', .213, .158),
      blue2 = mat('#16afcd', .266, .123)
    oval(head, glaze, 0, .011, -.011, .122, .132, .111, 44)
    oval(head, glaze, 0, -.047, .095, .081, .053, .06)
    for (let j of pair) {
      eye(head, .045 * j, .012, .093, blue, .017, .023)
      oval(head, blue, j * .031, -.032, .147, .011, .007, .006)
      let brow = oval(head, blue, j * .054, .045, .084, .048, .013, .011)
      brow.rotation.z = .34 * j
      for (let i = 0; i < 3; i++) {
        let fin = cut(head, i % 2 ? blue2 : blue, .128 * j, .026 - i * .037, -.026, .029, .087 - i * .009,
          .021)
        fin.rotation.z = -j * (1.03 + .44 * i)
      }
      let horn = group(head, j * .064, .089, -.051)
      line(horn, glaze, [
        [0, 0, 0],
        [j * .031, .062, 0],
        [j * .068, .088, -.031],
        [j * .088, .125, -.041]
      ], .012)
      line(horn, glaze, [
        [j * .052, .081, -.02],
        [j * .041, .108, -.024],
        [j * .042, .143, -.034]
      ], .008)
      for (let k = 0; k < 4; k++) oval(horn, blue, j * (.014 + k * .01), .026 + k * .014, -.003 * k, .014,
        .005, .014)
      let w = group(head, .056 * j, -.046, .137)
      line(w, blue, [
        [0, 0, 0],
        [j * .061, .013, .01],
        [j * .105, .041, -.012],
        [j * .132, .022, -.023],
        [j * .159, .043, -.039]
      ], .0032)
      tick.push(t => w.rotation.z = j * .164 * sin(t * 5))
      for (let k = 0; k < 6; k++) {
        let p = group(body, j * .19, .205, .018)
        p.rotation.z = -j * (.77 + .162 * k)
        oval(p, k % 2 ? blue : glaze, 0, .087, .011 * k, .043, .108, .013)
      }
    }
    for (let i = 0; i < 5; i++) {
      let a = i * 2 * pi / 5
      oval(head, blue, .021 * cos(a), .078 + .021 * sin(a), .079, .009, .015, .006).rotation.z = a - pi / 2
    }
    oval(head, blue2, 0, .078, .087, .009)
    smile(head, -.061, .154, blue, .027)
  } else if (S === 3) {
    const rubber = mat('#120921', .301, .431),
      caseBlue = mat('#171955', .281, .69),
      pink = glow('#ff178c', 2.69)
    box(head, rubber, 0, .0, -.003, .251, .212, .218, .069)
    box(head, caseBlue, 0, .003, .062, .251, .172, .122, .038)
    box(head, ink, 0, .007, .104, .235, .153, .059, .026)
    for (let j of pair) {
      let ear = group(head, .087 * j, .106, -.019);
      ear.rotation.z = -j * .31
      cyl(ear, caseBlue, 0, 0, 0, .009, .147, .064, 3)
      cyl(ear, pink, 0, -.005, .011, .004, .104, .044, 3)
      let e = group(head, j * .05, .015, .14)
      for (let i = -2; i < 3; i++) {
        let q = box(e, light, .007 * i, 0, 0, .005, .052 - .005 * i * i, .005, 0)
        tick.push(t => q.scale.y = .85 + .15 * cos(t * 9 + i * 2.366))
      }
      blink.push(e)
      for (let i = 0; i < 2; i++) box(head, pink, j * .083, -.015 - i * .013, .136, .028, .004, .005, .001)
        .rotation.z = j * .24
      let dial = group(head, .127 * j, 0, -.003);
      dial.rotation.y = j * pi / 2
      cyl(dial, rubber, 0, 0, 0, .062, .034, .062, 40).rotation.x = pi / 2
      hoop(dial, pink, 0, 0, .019, .047, .005)
      hoop(dial, light, 0, 0, .02, .034, .0027)
      for (let i = 0; i < 2; i++) line(head, light, [
        [j * .084, -.035, .123],
        [j * .142, -.037 + .014 * i, .113],
        [j * .17, -.044 + .021 * i, .113]
      ], .0017)
      for (let i = 0; i < 3; i++) box(body, i % 2 ? pink : light, .18 * j, .129 - .035 * i, .128, .068, .014,
        .012, .004).rotation.z = .175 * j
    }
    line(head, pink, [
      [-.034, -.012, .136],
      [-.017, -.027, .136],
      [0, -.017, .136],
      [.017, -.027, .136],
      [.034, -.012, .136]
    ], .003)
    for (let j of pair) line(head, pink, [
      [j * .022, .069, .126],
      [j * .085, .069, .126],
      [j * .111, .051, .12]
    ], .0026)
  } else if (S === 4) {
    const obs = mat('#110e24', .322, .224),
      lapis = mat('#14406c', .271, .386)
    oval(head, obs, 0, .003, -.008, .112, .129, .107, 36)
    oval(head, obs, 0, -.048, .089, .061, .043, .071)
    oval(head, ink, 0, -.035, .157, .028, .017, .012)
    let disc = group(head, 0, .135, -.079)
    oval(disc, glow('#ff9015', 2.84), 0, 0, 0, .079, .079, .018)
    hoop(disc, gold, 0, 0, 0, .081, .006)
    for (let i = 0; i < 16; i++) {
      let p = group(disc);
      p.rotation.z = i * pi / 8;
      cut(p, gold, 0, .093, 0, .008, .023, .006)
    }
    tick.push(t => disc.rotation.z = .527 * t)
    for (let j of pair) {
      const ear = group(head, j * .082, .114, -.029)
      ear.rotation.z = -j * .27
      cyl(ear, obs, 0, 0, 0, .004, .229, .068, 5)
      cyl(ear, gold, 0, .003, .009, .002, .177, .057, 5)
      cyl(ear, lapis, 0, .003, .02, .004, .138, .036, 5)
      let side = group(head, .119 * j, -.011, -.031);
      side.rotation.z = j * .261
      for (let i = 0; i < 12; i++) {
        let h = .091 - i * .021
        oval(side, i % 2 ? gold : lapis, 0, h, 0, .039 + .001 * i, .016, .083 - .0015 * i)
      }
      let e = eye(head, j * .042, .01, .093, light, .025, .011)
      e.rotation.z = .301 * j
      oval(e, ink, 0, 0, .007, .004, .009, .002)
      line(head, gold, [
        [.019 * j, .027, .098],
        [.055 * j, .038, .085],
        [.091 * j, .04, .054],
        [.112 * j, .057, .021]
      ], .0053)
      for (let i = 0; i < 3; i++) cut(head, gold, j * (.063 + .011 * i), -.017, .079 - .01 * i, .005, .029 -
        i * .005, .008).rotation.z = -.427 * j
    }
    cut(head, gold, 0, .062, .094, .024, .045, .012)
    cut(head, lapis, 0, .064, .104, .014, .027, .012)
    for (let i = 0; i < 5; i++) {
      let arc = hoop(body, i % 2 ? lapis : gold, 0, .206 - i * .026, 0, .209 + .011 * i, .015, true)
      arc.rotation.x += .462
    }
  } else if (S === 5) {
    const white = mat('#fff9e8', .79),
      verm = mat('#bb1510', .726)
    mesh(head, new T.IcosahedronGeometry(.119, 1), white)
    let crest = mesh(head, new T.IcosahedronGeometry(.069, 0), verm, 0, .085, -.005);
    crest.scale.set(1.18, .643, 1.173)

    function fold(p, pts, c) {
      const geom = new T.BufferGeometry()
      geom.setAttribute('position', new T.Float32BufferAttribute(pts.flat(), 3));
      geom.computeVertexNormals()
      c.side = T.DoubleSide
      return mesh(p, geom, c)
    }
    for (let j of pair) {
      let e = eye(head, .045 * j, .01, .106, ink, .012, .019)
      let wing = group(head, .076 * j, -.016, -.01)
      wing.scale.x = j
      let origin = [0, -.048, .034],
        prev = [.031, .019, .071]
      for (let k = 0; k < 8; k++) {
        let u = k / 7,
          p = [.039 + u * .112, .179 - u * .216, k % 2 ? .01 : -.042]
        fold(wing, [origin, prev, p], [white, gold, white, verm][k % 4])
        prev = p
      }
      tick.push(t => {
        wing.rotation.y = j * (.173 + .33 * sin(t * 5.5));
        wing.rotation.z = -.218 * j + .097 * j * cos(t * 5.52)
      })
      line(head, ink, [
        [j * .056, .019, .099],
        [.081 * j, .029, .08],
        [.114 * j, .039, .031]
      ], .0071)
      let fin = group(body, j * .179, .239, -.048)
      for (let i = 0; i < 5; i++) {
        let a = cut(fin, i % 2 ? white : gold, 0, .036 * i, .019 * i, .041, .174 - i * .015, .022)
        a.rotation.z = -j * (1.211 - i * .149)
      }
    }
    let beak = cyl(head, gold, 0, -.025, .142, .001, .126, .037, 4)
    beak.rotation.x = 1.73
    line(head, ink, [
      [0, -.026, .121],
      [0, -.035, .164],
      [0, -.035, .201]
    ], .0022)
  } else if (S === 6) {
    const orange = mat('#f85b0c', .42, .08, {
        emissive: '#881203',
        emissiveIntensity: .492
      }),
      plum = mat('#280e3a')
    for (let i = 0; i < 11; i++) {
      let a = group(head);
      a.rotation.y = i * tau / 11
      oval(a, orange, 0, 0, .068, .062, .125, .076, 30)
    }
    for (let j of pair) {
      let v = group(head, .053 * j, .022, .126);
      v.rotation.set(-.176, j * .353, j * .215)
      cyl(v, plum, 0, 0, 0, .001, .073, .043, 3).rotation.y = pi
      cyl(v, light, 0, -.005, .012, .002, .059, .036, 3).rotation.y = pi
      let k = group(head, .048 * j, -.048, .13)
      k.rotation.z = j * .342;
      k.rotation.y = j * .378
      oval(k, plum, 0, 0, 0, .049, .02, .012)
      oval(k, light, 0, 0, .004, .047, .014, .013)
      box(k, plum, -j * .015, .013, .018, .011, .019, .009, 0)
    }
    let hat = group(head, -.049, .097, -.012)
    hat.rotation.z = .327
    cyl(hat, plum, 0, 0, 0, .121, .011, .121, 42)
    cyl(hat, plum, 0, .056, 0, .083, .115, .071, 36)
    cyl(hat, scarf, 0, .028, 0, .077, .028, .074, 36)
    hoop(hat, gold, 0, .11, 0, .084, .0035, true)
    box(hat, brass, 0, .029, .077, .033, .033, .007, .003)
    box(hat, plum, 0, .029, .082, .02, .021, .006, 0)
    let ghost = group(head, .155, .125, -.019)
    oval(ghost, milk, 0, 0, 0, .039, .046, .034)
    for (let i = -1; i <= 1; i++) oval(ghost, milk, .022 * i, -.033, 0, .017, .021, .021)
    for (let j of pair) oval(ghost, ink, j * .013, 0, .032, .005, .01, .004)
    tick.push(t => {
      ghost.position.y = .114 + .033 * sin(t * 6);
      ghost.position.x = .155 + .022 * cos(5 * t);
      ghost.rotation.z = .233 * sin(6 * t);
      hat.rotation.z = .301 + .081 * cos(5 * t)
    })
  } else if (S === 7) {
    let yellow = mat('#ffbd21', .572),
      brown = mat('#421813', .59)
    oval(head, brown, 0, .0, -.022, .137, .133, .13, 42)
    oval(head, yellow, 0, 0, .034, .123, .116, .092, 44)
    for (let j of pair) {
      eye(head, j * .046, .011, .12, brown, .015, .023)
      oval(head, cheeks, j * .074, -.019, .105, .021, .012, .006)
      let ant = group(head, .048 * j, .09, .019)
      line(ant, brown, [
        [0, 0, 0],
        [.007 * j, .037, 0],
        [j * .027, .081, .026],
        [.055 * j, .092, .048]
      ], .005)
      oval(ant, brown, j * .055, .092, .048, .017)
      tick.push(t => ant.rotation.z = .217 * sin(t * 5.6 + j))
      let ear = group(head, j * .122, .0, -.003)
      for (let i = 0; i < 7; i++) {
        let a = i * tau / 7
        oval(ear, milk, .036 * cos(a), .036 * sin(a), 0, .016, .027, .022).rotation.z = a - pi / 2
      }
      oval(ear, scarf, 0, 0, .017, .023)
      let wings = group(body, .165 * j, .318, -.126)
      for (let i = 0; i < 2; i++) {
        let part = group(wings);
        part.rotation.z = -j * (.71 + .52 * i)
        let sheen = mat('#c0fff2', .23, .141, {
          transparent: true,
          opacity: .79
        })
        oval(part, sheen, 0, .177, 0, .097, .218, .021)
        let rim = hoop(part, milk, 0, .177, 0, .21, .004)
        rim.scale.x = .462
        line(part, milk, [
          [0, 0, .021],
          [0, .166, .023],
          [.043, .331, .012]
        ], .0038)
      }
      tick.push(t => wings.rotation.y = j * (.367 + .441 * sin(t * 19.18)))
    }
    for (let k = 0; k < 3; k++) oval(body, brown, 0, -.23 + .132 * k, 0, .226, .047, .149)
    smile(head, -.019, .126, brown)
  } else if (S === 8) {
    const fur = mat('#fff7dc', .92),
      black = mat('#121320', .8),
      reed = mat('#ad7430', .676),
      green = mat('#4abb6d')
    oval(head, fur, 0, .003, .005, .133, .125, .115, 48)
    for (let j of pair) {
      oval(head, black, j * .1, .086, -.011, .049, .05, .037)
      let mask = oval(head, black, j * .052, .011, .103, .031, .048, .014)
      mask.rotation.set(0, j * .412, .497 * j)
      eye(head, j * .046, .017, .119, milk, .012, .013)
      oval(head, ink, j * .045, .018, .127, .008, .01, .003)
      oval(head, spark, j * .043, .022, .128, .003)
      oval(head, cheeks, j * .083, -.033, .086, .012, .006, .004)
      let branch = group(body, .179 * j, .311, .011)
      for (let i = 0; i < 5; i++) {
        let l = oval(branch, i % 2 ? cloth : green, j * (.039 + .018 * i), .078 - .037 * i, .014 * i, .021,
          .119, .016)
        l.rotation.z = -j * (.743 + i * .391)
      }
    }
    oval(head, black, 0, -.023, .119, .019, .012, .01)
    smile(head, -.038, .116)
    let cap = group(head, .018, .121, -.033);
    cap.rotation.z = -.187
    cyl(cap, reed, 0, .019, 0, .019, .114, .191, 48)
    hoop(cap, gold, 0, -.038, 0, .19, .006, true)
    for (let i = 0; i < 14; i++) {
      let u = i / 14
      hoop(cap, i % 3 ? reed : brass, 0, -.038 + .114 * u, 0, .19 - .171 * u, .0025, true)
    }
    for (let i = 0; i < 13; i++) {
      let p = group(cap);
      p.rotation.y = i * tau / 13
      line(p, leather, [
        [0, .077, .022],
        [0, .026, .102],
        [0, -.039, .191]
      ], .0016)
    }
    let frond = group(cap, -.068, .04, 0)
    line(frond, cloth, [
      [0, 0, 0],
      [-.071, .034, 0],
      [-.12, .031, 0]
    ], .0035)
    for (let i = 0; i < 3; i++) oval(frond, green, -.063 - .02 * i, .043, .01 * i, .013, .046, .008).rotation
      .z = i * 1.13
    tick.push(t => frond.rotation.z = .137 * cos(t * 5.311))
  } else if (S === 9) {
    const silver = mat('#b6e4ff', .207, .83),
      snow = mat('#f0fafc', .48),
      mid = mat('#294985', .29, .42)
    let skull = mesh(head, new T.IcosahedronGeometry(.126, 1), mid);
    skull.scale.set(.852, 1.09, .943)
    let face = mesh(head, new T.IcosahedronGeometry(.073, 1), snow, 0, -.037, .088)
    face.scale.set(.824, .804, 1.012)
    oval(head, leather, 0, -.039, .153, .027, .017, .012)
    for (let j of pair) {
      let p = group(head, .049 * j, .087, -.038);
      p.scale.x = j
      let path = [
        [0, 0, 0],
        [.032, .053, -.024],
        [.094, .081, -.062],
        [.148, .14, -.041],
        [.149, .198, -.017]
      ]
      line(p, silver, path, .0132)
      line(p, light, path, .007)
      for (let i = 1; i < 4; i++) {
        let [x, y, z] = path[i]
        line(p, silver, [
          [x, y, z],
          [x - .016, y + .038, z + .017],
          [x - .011, y + .073, z + .041]
        ], .0074)
        cut(p, light, x - .011, y + .079, z + .041, .009, .036, .01)
      }
      cut(p, light, .149, .207, -.017, .013, .044, .013)
      cut(head, silver, j * .11, .041, -.01, .036, .098, .029).rotation.z = -1.077 * j
      cut(head, mid, j * .115, .041, .018, .022, .066, .012).rotation.z = -1.077 * j
      let eye1 = eye(head, j * .049, .016, .105, light, .015, .012);
      eye1.rotation.z = .312 * j
      cut(head, silver, .075 * j, -.024, .081, .021, .069, .019).rotation.z = -.512 * j
      cut(head, light, .077 * j, -.03, .098, .004, .048, .004).rotation.z = -.512 * j
      for (let i = 0; i < 4; i++) {
        let pt = mesh(body, new T.IcosahedronGeometry(.091, 0), i % 2 ? silver : mid, j * (.18 + i * .015),
          .296 - .024 * i, -.005)
        pt.scale.set(1.32, .542, 1.315)
      }
    }
    cut(head, silver, 0, .078, .095, .029, .079, .014)
    cut(head, light, 0, .076, .111, .014, .047, .009)
  } else {
    let blue = mat('#164bb5', .198, .51),
      jade = mat('#02a488', .233, .576),
      ruby = mat('#f42064', .23, .335),
      indigo = mat('#1e0863', .136, .67),
      lime = mat('#85c217', .329, .451)
    oval(head, blue, 0, .007, -.005, .105, .138, .11, 44)
    for (let j of pair) {
      oval(head, milk, .048 * j, .011, .091, .031, .031, .01).rotation.y = .372 * j
      eye(head, .046 * j, .014, .102, indigo, .017, .022)
      line(head, gold, [
        [.018 * j, .024, .11],
        [.041 * j, .045, .098],
        [.072 * j, .046, .079],
        [.106 * j, .077, .038]
      ], .0049)
      oval(head, ruby, .061 * j, -.018, .087, .018, .005, .004)
      oval(head, gold, .098 * j, -.027, .015, .012)
      cut(head, ruby, .098 * j, -.071, .015, .014, .042, .015)
    }
    cut(head, gold, 0, -.029, .106, .024, .032, .046)
    let fan = group(head, 0, -.034, -.126)
    for (let i = -7; i <= 7; i++) {
      let q = group(fan)
      let R = .229 + .018 * cos(pi * i)
      oval(q, i % 2 ? jade : lime, 0, .146, 0, .04, .143, .014)
      oval(q, jade, 0, R - .013, .011, .042, .054, .012)
      oval(q, gold, 0, R - .012, .02, .03, .039, .009)
      oval(q, blue, 0, R - .011, .028, .024, .031, .007)
      oval(q, indigo, 0, R - .01, .032, .016, .022, .007)
      oval(q, light, 0, R - .006, .038, .005, .006, .003)
      line(q, brass, [
        [0, .029, .018],
        [0, .124, .018],
        [0, R - .052, .016]
      ], .0018)
      tick.push(t => {
        q.rotation.z = i * (.202 + .047 * s((t - 2.203) / .659) + .005 * sin(4.92 * t + i));
        q.rotation.x = .051 * cos(t * 3.7 + i)
      })
    }
    for (let i = -2; i <= 2; i++) {
      let p = group(head, 0, .124, .0)
      line(p, gold, [
        [0, 0, 0],
        [.005 * i, .036, 0],
        [.016 * i, .068, .009]
      ], .0022)
      oval(p, ruby, .016 * i, .068, .009, .009, .016, .011)
    }
    for (let j of pair)
      for (let k = 0; k < 5; k++) oval(body, k % 2 ? ruby : jade, j * .19, .209, .128 - .038 * k, .035, .13,
        .025).rotation.z = -j * (.479 + .28 * k)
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
  for (let i = 0; i < (S === 10 ? 2 : 4); i++) {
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
  const pose = animatePilot(49 + S, body, g, scope, glass, gold, blink)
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
  if (angular) root.traverse(o => {
    if (o.material?.isMeshStandardMaterial) o.material.flatShading = true
  })
  return t => {
    faceTick(t)
    let lower = s((t - 2.061) / .667),
      look = s((t - 2.357) / .621),
      nod = sin(lower * pi)
    root.rotation.set(.028 + .046 * sin(t * 3.87), .291, .024 * cos(t * 3.2))
    body.rotation.x = .101 + .046 * nod
    const {pitch,yaw,tilt,settle,hand,sweep} = pose(t)
    neck.rotation.set(.137 - .221 * look + .091 * nod + pitch, .213 - .516 * look + yaw,
      -.026 + .073 * nod + tilt, 'YXZ')
    let eye = V(S === 1 ? .049 : .044, .012, pick(.132, .111, .15, .109, .12, .166, .129, .125, .111, .113))
      .multiplyScalar(H).add(head.position).applyEuler(neck.rotation).add(neck.position)
    scope.position.copy(eye.lerp(V(-.086, .091, .261), lower));
    scope.position.z += .076 * nod
    scope.position.y -= settle
    scope.rotation.set(.241 - .101 * lower + .078 * nod + settle*2.67,
      .348 - .317 * lower - .114 * nod - sweep, -.062*nod, 'YXZ')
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
