import * as T from 'three';

const {
  sin,
  cos,
  PI,
  abs,
  max,
  min,
  floor,
  sqrt
} = Math, TAU = 2 * PI;
const V = (...v) => new T.Vector3(...v),
  color = c => new T.Color(c);
const grid = (nx, ny, fn, facets = false) => {
  const p = [],
    idx = [],
    uv = [],
    rgb = [];
  for (let j = 0; j <= ny; j++)
    for (let i = 0; i <= nx; i++) {
      const u = i / nx,
        v = j / ny,
        k = p.length / 3,
        [x, y, z, c = 0xffffff] = fn(u, v);
      p.push(x, y, z);
      uv.push(u, v);
      rgb.push(...color(c).toArray());
      if (i && j) idx.push(k - nx - 2, k - nx - 1, k, k - nx - 2, k, k - 1);
    }
  let m = new T.BufferGeometry();
  m.setIndex(idx);
  for (const [key, data, n] of [
      ['position', p, 3],
      ['color', rgb, 3],
      ['uv', uv, 2]
    ])
    m.setAttribute(key, new T.Float32BufferAttribute(data, n));
  if (facets) m = m.toNonIndexed();
  m.computeVertexNormals();
  return m;
};

function texture(w, h, draw) {
  const e = document.createElement('canvas');
  e.width = w;
  e.height = h;
  draw(e.getContext('2d'), w, h);
  const t = new T.CanvasTexture(e);
  t.colorSpace = T.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}
export function scenery(g, S) {
  let anchor = null;
  const world = new T.Group();
  g.add(world);
  world.name = 'Fable' + S;
  let seed = 600 + S * 158;
  const rand = () => ((seed = Math.imul(seed, 1664525) + 1013904223 >>> 0) / 4294967296);
  const R = (a, b) => a + (b - a) * rand(),
    pick = a => a[floor(rand() * a.length)];
  const clock = {
      value: 0
    },
    updates = [],
    packets = new Map(),
    obj = new T.Object3D();
  const lit = new T.MeshStandardMaterial({
    roughness: .74,
    side: T.DoubleSide
  });
  const raw = new T.MeshBasicMaterial({
    side: T.DoubleSide
  });
  const marble = new T.MeshStandardMaterial({
    metalness: .67,
    roughness: .329,
    side: T.DoubleSide
  });
  const vertex = new T.MeshStandardMaterial({
    vertexColors: true,
    roughness: .79,
    side: T.DoubleSide,
    flatShading: S === 5 || S === 9
  });
  const paper = new T.MeshBasicMaterial({
    vertexColors: true,
    side: T.DoubleSide
  });
  const red = 0xc23e33,
    white = 0xfff8e6,
    cream = 0xffe4be,
    blue = 0x325b83,
    wood = 0x753d2e,
    gold = 0xfeb342,
    inkBlue = 0x19253a,
    limestone = 0xdacbb0,
    scarlet = 0xe44025,
    green = 0x295e46,
    teal = 0x257b79;
  const cube = new T.BoxGeometry(),
    cyl = new T.CylinderGeometry(1, 1, 1, 12),
    cone = new T.ConeGeometry(1, 1, 10),
    flat = new T.PlaneGeometry(),
    circle = new T.CircleGeometry(1, 24),
    ball = new T.SphereGeometry(1, 11, 8),
    pebble = new T.IcosahedronGeometry(1, 0),
    spire = new T.ConeGeometry(1, 1, 4),
    arch = new T.TorusGeometry(1, .063, 5, 21, PI);

  function put(geo, m, c, x, y, z, w, h = w, d = w, a = 0, b = 0, e = 0) {
    if (!packets.has(geo)) packets.set(geo, new Map());
    const bucket = packets.get(geo);
    if (!bucket.has(m)) bucket.set(m, []);
    obj.position.set(x, y, z);
    obj.scale.set(w, h, d);
    if (a?.isQuaternion) obj.quaternion.copy(a);
    else obj.rotation.set(a, b, e);
    obj.updateMatrix();
    bucket.get(m).push([obj.matrix.clone(), color(c), anchor]);
  }

  function box(x, y, z, w, h, d, c, a = 0, b = 0, e = 0) {
    put(cube, lit, c, x, y, z, w, h, d, a, b, e);
  }

  function stripe(x, y, z, w, h, d, c, gain = 1) {
    put(cube, raw, color(c).multiplyScalar(gain), x, y, z, w, h, d);
  }

  function rod(x, y, z, X, Y, Z, r, c, shape = cyl) {
    const dir = V(X - x, Y - y, Z - z),
      len = dir.length();
    put(shape, lit, c, (X + x) * .5, (Y + y) * .5, (Z + z) * .5, r, len, r, new T.Quaternion()
      .setFromUnitVectors(V(0, 1, 0), dir.normalize()));
  }

  function mesh(geo, mat, x = 0, y = 0, z = 0) {
    let m = new T.Mesh(geo, mat);
    m.position.set(x, y, z);
    world.add(m);
    return m;
  }

  function custom(m, vert, frag = '') {
    m.onBeforeCompile = s => {
      s.uniforms.clock = clock;
      s.vertexShader = 'uniform float clock; varying vec3 coord;\n' + s.vertexShader.replace(
        '#include <begin_vertex>', '#include <begin_vertex>\ncoord=position;\n' + vert);
      s.fragmentShader = 'uniform float clock; varying vec3 coord;\n' + s.fragmentShader.replace(
        '#include <color_fragment>', '#include <color_fragment>\n' + frag);
    };
    m.customProgramCacheKey = () => vert + frag;
    return m;
  }

  const both = [-1, 1],
    neon = (c, k = 2) => color(c).multiplyScalar(k),
    ring = new T.TorusGeometry(1, .05, 6, 32);
  const glow = new T.MeshBasicMaterial({
    transparent: true,
    depthWrite: false,
    blending: T.AdditiveBlending,
    map: texture(64, 64, ctx => {
      const f = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
      f.addColorStop(0, '#fffb');
      f.addColorStop(.25, '#fff4');
      f.addColorStop(1, '#fff0');
      ctx.fillStyle = f;
      ctx.fillRect(0, 0, 64, 64);
    })
  });

  function flame(x, y, z, r, c = 0xffae35) {
    put(ball, raw, neon(c, 4), x, y, z, r, r * 1.44, r);
    put(flat, glow, c, x, y, z + r, r * 20);
  }

  function moving(x, y, z, size, draw, v = 0, b = 0) {
    const a = anchor = new T.Object3D(),
      f = R(0, TAU);
    a.scale.setScalar(size);
    draw();
    anchor = null;
    updates.push(t => {
      a.position.set(x + v * t, y + size * .57 * sin(t * 1.52 + f), z + .48 * cos(t + f));
      a.rotation.set(.14 * sin(t + f), b + .36 * cos(.8 * t + f), .12 * sin(2 * t + f));
      a.updateMatrix()
    });
  }

  function candles() {
    for (let k = 0; k < 84; k++) moving(R(-104, 36), R(-10, 31), R(-33, -16), R(.23, 1.1), () => {
      put(cyl, lit, cream, 0, 0, 0, .24, 1.24, .24);
      put(cyl, marble, gold, 0, -.64, 0, .41, .16, .41);
      flame(0, .88, 0, .184);
    });
  }
  const floorCols = [0x164b44, 0x238ad2, 0x160f43, 0xe69842, 0xf5c9a3, 0x522036, 0xda7217, 0x1e5145, 0x57759a,
    0x168477
  ];
  if (S !== 3) {
    const f = grid(90, 55, (u, v) => {
      let x = 380 * u - 190,
        z = 100 - v * 250,
        y = sin(x * .145 + z * .057) + cos(z * .37);
      return [x, -15 + (S === 4 ? 2 : S === 5 ? 1.6 : .125) * y, z, color(floorCols[S - 1])
        .multiplyScalar(.87 + .19 * y)
      ];
    }, S === 5);
    mesh(f, S === 2 || S === 8 ? custom(vertex.clone(), '',
      'diffuseColor.rgb+=.17*pow(max(0.,cos(coord.z*2.16+sin(coord.x*.87+clock)+clock)),8.)*smoothstep(-.6,.6,sin(.3*coord.x+coord.z*.7+clock*.3));'
      ) : vertex);
  }
  if (S === 1) {
    const shelves = new T.MeshStandardMaterial({
      map: texture(768, 1024, ctx => {
        ctx.fillStyle = '#191526';
        ctx.fillRect(0, 0, 768, 1024);
        for (let j = 1; j <= 8; j++) {
          for (let x = 0; x < 752;) {
            let w = R(10, 30),
              h = R(79, 118),
              y = j * 128 - 13 - h;
            ctx.fillStyle = pick(['#25665b', '#098f7d', '#772e37', '#274561', '#aa5541', '#5a1a2a',
              '#12624a'
            ]);
            ctx.fillRect(x, y, w - 1, h);
            ctx.fillStyle = '#f9bd58';
            for (let d of [7, 10, h - 6, h - 13]) ctx.fillRect(x, y + d, w - 1, 2);
            ctx.fillRect(x + 4, y + 22, w - 8, 10);
            x += w;
          }
          ctx.fillStyle = '#6b3126';
          ctx.fillRect(0, 128 * j - 14, 768, 14);
          ctx.fillStyle = '#d48535';
          ctx.fillRect(0, 128 * j - 13, 768, 3);
        }
      }),
      side: T.DoubleSide
    });
    for (let k = -6; k <= 2; k++) {
      let x = k * 20,
        z = -36 + R(-4, 11),
        y = R(16, 29);
      for (let j = 0; j < 2; j++) {
        put(flat, shelves, white, x, y - 12 - j * 24, z, 20, 24, 1);
        for (let s of both) put(flat, shelves, white, x + s * 9.91, y - 12 - j * 24, z - 3.25, 6.54, 24, 1, 0,
          s * PI / 2);
      }
      for (let d of both) {
        put(cyl, lit, wood, x + d * 9.5, y - 18, z + .6, .92, 37, .92);
        for (let h of [0, -1, -10, -22, -31]) put(cyl, marble, gold, x + d * 9.5, y + h, z + .6, 1.18, .44,
          1.18);
      }
      put(arch, lit, wood, x, y, z, 10, 9, 4);
      put(arch, marble, gold, x, y, z + .25, 9.25, 8.3, 3);
      put(circle, lit, teal, x, y + 3.8, z, 3.6);
      put(ring, marble, gold, x, y + 3.8, z + .2, 3.5);
      for (let d = 0; d < 8; d++) put(pebble, marble, gold, x + 1.62 * sin(d * PI / 4), y + 3.8 + 1.62 * cos(
        d * PI / 4), z + .4, .41, 1.28, .41, 0, 0, -d * PI / 4);
    }
    for (let n = 0; n < 44; n++) moving(R(-97, 28), R(-8, 34), R(-23, -17), R(.68, 2.6), () => {
      let c = pick([teal, wood, red, blue]);
      for (let d of both) {
        box(.9 * d, .28, 0, 2, .24, 2.55, c, 0, 0, .33 * d);
        box(.8 * d, .51, 0, 1.7, .27, 2.43, white, 0, 0, .33 * d);
        box(.8 * d, .71, 0, 1.67, .04, 2.41, cream, 0, 0, .5 * d);
        for (let z of [-.89, .89]) put(cube, marble, gold, .964 * d, .12, z, 1.85, .06, .105, 0, 0, .33 *
          d);
      }
    }, 1.23, R(-1, 1));
    for (let k = 0; k < 100; k++) put(ball, lit, 0x81bbb0, R(-110, 36), R(-17, -12), R(-29, 3), R(5, 11), R(2,
      5), R(4, 8));
    candles();
  }
  if (S === 2) {
    let cobalt = 0x123ca7;
    const porcelain = new T.MeshStandardMaterial({
      roughness: .24,
      map: texture(768, 128, ctx => {
        ctx.fillStyle = '#fffdf1';
        ctx.fillRect(0, 0, 768, 128);
        ctx.strokeStyle = '#113794';
        ctx.lineWidth = 5;
        ctx.strokeRect(-20, 9, 824, 110);
        for (let j = 0; j < 10; j++) {
          for (let i = 0; i < 8; i++) {
            ctx.beginPath();
            ctx.ellipse(j * 77, 64, 8, 33, i * .394, 0, TAU);
            ctx.stroke()
          }
        }
      })
    });
    const roof = grid(36, 6, (u, v) => {
      let a = u * TAU,
        r = .34 + .66 * v;
      return [sin(a) * r, (1 - v) ** 2 + .33 * v ** 4 * cos(6 * a), cos(a) * r]
    }, true);
    for (let k = -5; k <= 2; k++) {
      let x = k * 22 + 4,
        z = -39 + R(-12, 12),
        N = k % 3 === 0 ? 7 : (k % 2 ? 4 : 6);
      for (let j = 0; j < N; j++) {
        let y = -12 + j * 6.05,
          r = 10 - j * .75;
        put(cyl, porcelain, 0xffffff, x, y, z, r * .66, 6, r * .66);
        for (let a = 0; a < 6; a++) {
          let angle = a * PI / 3;
          put(cyl, lit, cobalt, x + r * .68 * sin(angle), y, z + r * .68 * cos(angle), .31, 6, .31);
          put(cyl, marble, gold, x + r * sin(angle), y + 2.4, z + r * cos(angle), .053, 1.64, .053);
          put(ball, raw, neon(0xffad38, 2.43), x + r * sin(angle), y + 1.42, z + r * cos(angle), .37, .61,
            .37);
        }
        put(cyl, lit, cobalt, x, y + 1.35, z, r * .68, .24, r * .68);
        put(roof, lit, cobalt, x, y + 2, z, r, 3.9, r);
        put(roof, lit, white, x, y + 1.56, z, r, 3.9, r);
      }
      put(cone, marble, gold, x, -9 + 6 * N, z, .8, 6, .8);
    }
    for (let k = 0; k < 51; k++) moving(R(-98, 33), R(-15, -13.7), R(-29, -5), R(.7, 2.8), () => {
      put(cyl, lit, teal, 0, -.39, 0, 2.2, .12, 2.2);
      for (let i = 0; i < 10; i++) put(ball, lit, i % 2 ? 0xff91b7 : white, sin(i * .628), .29, cos(i *
        .628), .48, .37, 1.12, -.61, i * .628, 0);
      put(ball, raw, neon(0xffb124, 1.4), 0, .5, 0, .39);
    });
  }
  if (S === 3) {
    const net = custom(raw.clone(), '',
      'vec2 g=abs(fract(coord.xz/4.)-.5);float a=max(g.x,g.y);diffuseColor.rgb+=vec3(.65,.04,1.4)*smoothstep(.47,.498,a)*(.7+.45*sin(clock+coord.z*.11));'
      );
    mesh(grid(1, 1, (u, v) => [420 * u - 210, -14, 100 - v * 280]), net).material.color.set(0x12052b);
    for (let j = 0; j < 105; j++) {
      let x = R(-139, 63),
        z = R(-98, -25),
        w = R(3, 10),
        h = R(12, 48),
        c = pick([0x22dcff, 0xfd1bad, 0x773cff]);
      if (abs(x + 4) < 20) h *= .38;
      box(x, -14 + h / 2, z, w, h, w, 0x120d2f);
      for (let d of both) {
        stripe(x + d * .491 * w, -14 + h / 2, z + w * .51, .117, h, .1, c, 2.5);
        stripe(x, -14 + h, z + d * .5 * w, w, .17, .17, c, 3);
        stripe(x + d * .5 * w, -14 + h, z, .16, .16, w, c, 2.3);
        for (let v of [-.44, -.35, 0, .28]) stripe(x + d * .502 * w, -14 + h / 2, z + w * v, .065, h, .076, c,
          .68);
      }
      for (let a = 1; a < h; a += 1.31)
        if (rand() < .72) stripe(x, a - 14, z + .51 * w, w * .74, .18, .07, c, rand() + .24);
      stripe(x, h - 11, z, .08, 6, .08, c);
    }
    for (let n = 0; n < 67; n++) moving(R(-120, 30), R(-13, 24), R(-44, -15), R(.5, 2), () => stripe(0, 0, 0,
      4, .046, .05, pick([0xff09ab, 0x16edff]), 3), R(8, 21));
  }
  if (S === 4) {
    let ochre = 0xefad58,
      azure = 0x079897;
    const rocks = custom(lit.clone(), '',
      'float row=coord.y*33.;float col=coord.x*21.+coord.z*21.+.5*mod(floor(row),2.);diffuseColor.rgb*=.82+.18*smoothstep(.0,.12,fract(row))*smoothstep(.0,.08,fract(col));'
      );
    for (let [x, z, h] of [
        [-124, -60, 56],
        [-72, -52, 44],
        [-48, -86, 61],
        [-19, -68, 64],
        [15, -46, 43],
        [52, -73, 57]
      ]) {
      let r = h * .78;
      put(spire, rocks, 0xd18237, x, -17 + h * .5, z, r, h, r, 0, .02, 0);
      put(spire, marble, gold, x, -17 + h * .95, z, r * .103, h * .105, r * .103, 0, .02);
      put(spire, lit, azure, x, -17 + h * .86, z, r * .144, h * .14, r * .144, 0, .02);
    }
    const script = new T.MeshStandardMaterial({
      map: texture(128, 1024, ctx => {
        ctx.fillStyle = '#065559';
        ctx.fillRect(0, 0, 128, 1024);
        ctx.strokeStyle = '#ffd567';
        ctx.lineWidth = 7;
        ctx.lineJoin = 'round';
        ctx.lineCap = 'round';
        ctx.strokeRect(7, 3, 114, 1018);
        for (let i = 0; i < 10; i++) {
          let y = i * 99 + 65;
          ctx.beginPath();
          if (i % 3 === 0) {
            ctx.ellipse(64, y - 16, 19, 24, 0, 0, TAU);
            ctx.moveTo(64, y + 5);
            ctx.lineTo(64, y + 41);
            ctx.moveTo(31, y + 6);
            ctx.lineTo(97, y + 6);
          } else if (i % 3 === 1) {
            ctx.moveTo(27, y);
            ctx.quadraticCurveTo(64, y - 45, 101, y);
            ctx.quadraticCurveTo(64, y + 46, 27, y);
            ctx.moveTo(73, y);
            ctx.arc(64, y, 9, 0, TAU);
            ctx.moveTo(53, y + 17);
            ctx.lineTo(47, y + 37);
          } else {
            for (let j = -1; j < 2; j++) {
              ctx.moveTo(27, y + j * 20);
              for (let k = 1; k <= 4; k++) ctx.lineTo(27 + 18 * k, y + j * 20 - 14 * (k % 2))
            }
          }
          ctx.stroke();
        }
      })
    });
    for (let [x, z, h] of [
        [-92, -29, 32],
        [-55, -27, 39],
        [-31, -23, 28],
        [-12, -24, 35],
        [7, -27, 35],
        [28, -21, 26]
      ]) {
      let y = h - 14;
      box(x, y - h / 2, z, 4, h, 4, ochre);
      put(flat, script, white, x, y - h / 2, z + 2.02, 2.61, h - 3, 1);
      for (let i = 0; i < 5; i++) box(x, y - i * .6, z, i === 0 ? 5 : 4.16, .34, 4.33, i % 2 ? azure : gold);
      put(spire, marble, gold, x, y + 2, z, 3.3, 4, 3.3, 0, PI / 4);
      put(ring, marble, gold, x, y + 5.3, z, 1.9);
      flame(x, y + 5.3, z, .93);
    }
    for (let n = 0; n < 32; n++) {
      let x = R(-106, 44),
        z = R(-33, -15),
        y = R(-9, 0);
      put(cyl, lit, wood, x, (y - 18) * .5, z, .34, y + 18, .34);
      for (let a = 0; a < TAU; a += .68) {
        let q = new T.Quaternion().setFromUnitVectors(V(0, 0, 1), V(sin(a), R(-.53, .72), cos(a))
      .normalize());
        put(pebble, lit, pick([0x105c59, 0x219873]), x + 2 * sin(a), y + .3, z + 2 * cos(a), .86, .31, 3, q);
      }
    }
    for (let i = 0; i < 80; i++) moving(R(-92, 30), R(-13, 16), R(-49, -16), R(.2, .72), () => put(pebble,
      raw, neon(gold), 0, 0, 0, .7, .17, .13), 3);
  }
  if (S === 5) {
    const ivory = 0xfff5df,
      vermilion = 0xc82021;
    for (let k = 0; k < 4; k++) {
      let d = -23 - k * 17;
      const mountains = grid(61, 3, (u, v) => {
        let x = -137 + u * 207,
          h = 8 + 9 * k + 11 * abs(sin(.141 * x + k)) + R(-4, 6);
        return [x + R(-1, 1), -18 + h * v, d + R(-6, 5), pick([
          [0x911e2d, 0xe63128],
          [0xffb365, 0xffe6b4],
          [ivory, white],
          [0xd52e2c, 0xff9c85]
        ][k])];
      }, true);
      mesh(mountains, vertex);
    }
    const fold = (pts, faces) => {
      let geo = new T.BufferGeometry();
      geo.setAttribute('position', new T.Float32BufferAttribute(faces.flatMap(i => pts[i]), 3));
      geo.computeVertexNormals();
      return geo;
    };
    const crane = fold([
        [-1.95, 1.12, 0],
        [-.5, .05, .3],
        [-.5, .05, -.3],
        [.55, -.32, 0],
        [.55, .08, .3],
        [.55, .08, -.3],
        [1.13, 1.48, 0],
        [1.18, .97, 0],
        [1.75, .83, 0],
        [0, .48, 0]
      ],
      [0, 1, 9, 0, 2, 9, 1, 4, 9, 2, 5, 9, 1, 3, 4, 2, 3, 5, 1, 2, 3, 4, 6, 7, 5, 6, 7, 4, 5, 6, 4, 3, 7, 5,
        3, 7, 6, 7, 8
      ]);
    const wing = fold([
      [-.59, 0, 0],
      [.53, 0, 0],
      [-1.16, 1.56, 1.89],
      [-.31, .34, .78]
    ], [0, 3, 2, 3, 1, 2, 0, 1, 3]);
    const flap = custom(lit.clone(),
      'float a=.75*sin(3.8*clock+.53*instanceMatrix[3].y)-.18; transformed.yz=mat2(cos(a),sin(a),-sin(a),cos(a))*position.yz;'
      );
    for (let n = 0; n < 57; n++) {
      let c = pick([vermilion, ivory, gold, ivory]);
      moving(R(-121, 21), R(-6, 36), R(-51, -16), R(.5, 2.41), () => {
        put(crane, lit, c, 0, 0, 0, 1);
        for (let d of both) put(wing, flap, c === gold ? ivory : c, 0, 0, .14 * d, 1, 1, d);
      }, R(2, 5), -.52);
    }
  }
  if (S === 6) {
    const violet = 0x410f57,
      velvet = 0x801033,
      pumpkin = 0xff6507;
    const curtain = grid(170, 4, (u, v) => {
      let a = PI * u;
      return [u - .5, v, 2 * sin(a * 29) * (.3 + .7 * v), color(velvet).multiplyScalar(1 + .46 * cos(a *
        29))];
    });
    const frill = grid(90, 4, (u, v) => {
      let y = sin(PI * u);
      return [u - .5, 1 - y * (.94 - .52 * v), 2 * sin(PI * u * 20) + v * 3, color(violet).multiplyScalar(
        1 + .42 * cos(u * 51))];
    });
    for (let k = -5; k < 2; k++) {
      let x = k * 29 + 6,
        z = -36 + R(-1, 3);
      box(x, 10, z - 8, 31, 60, 1, 0x220e30);
      put(curtain, vertex, white, x - 14.5, -17, z, 8, 66, .71);
      put(frill, vertex, white, x, 14, z, 29, 19, .43);
      for (let d of both) {
        put(cyl, lit, 0xab512e, x + 9.7 * d, 3, z - .52, .63, 36, .63);
        for (let y = -10; y < 20; y += 2.1) flame(x + 9.7 * d, y, z + .4, .22);
      }
      put(arch, marble, gold, x, 14, z - 3, 10, 10, 7);
      for (let i = 0; i <= 32; i++) flame(x + 14.5 - 29 * i / 32, 32 - 18 * sin(PI * i / 32), z + .79, .23);
      for (let j = 0; j < 31; j++) put(pebble, raw, neon(gold, 3), R(x - 12, x + 12), R(-8, 20), z - 5, .12,
        .25, .12);
    }
    const ghost = grid(24, 9, (u, v) => {
      let a = TAU * u,
        r = v > .56 ? sqrt(max(0, 1 - ((v - .56) / .44) ** 2)) : 1 + .31 * (1 - v) ** 6;
      return [r * sin(a), 2.62 * v - 1.31 + .23 * sin(6 * a) * (1 - v) ** 7, r * cos(a), color(0xe5fcff)
        .lerp(color(0x9672ff), (1 - v) ** 5)
      ];
    });
    const spirit = custom(paper.clone(),
      'transformed.x+=sin(position.y*4.+clock*4.)*.126*max(0.,-position.y);');

    function boo() {
      put(ghost, spirit, white, 0, 0, 0, 1);
      for (let d of both) {
        put(ball, raw, 0x321c49, d * .383, .42, .921, .145, .24, .116);
        put(ball, raw, white, d * .378, .5, 1.02, .055);
        put(ball, raw, 0xdfedff, d * 1.15, -.04, 0, .536, .24, .26, 0, 0, d * .72);
        put(ball, raw, 0xff94be, d * .59, .04, .812, .184, .093, .084);
      }
      put(ball, raw, 0x4d254f, 0, -.06, .999, .14, .19, .085);
      put(flat, glow, 0xb38dff, 0, 0, -.27, 8.1);
    }
    for (let i = 0; i < 33; i++) moving(R(-108, 27), R(-8, 27), R(-30, -16), R(.73, 2.52), boo, 1.85);
    const tri = new T.CircleGeometry(1, 3, PI / 2);
    for (let i = 0; i < 40; i++) {
      let x = R(-102, 27),
        z = R(-28, -14),
        y = R(-15, -4),
        r = R(1, 3.24);
      moving(x, y, z, r, () => {
        for (let k = 0; k < 8; k++) put(ball, lit, pumpkin, .67 * sin(k * .7854), 0, .67 * cos(k * .7854),
          .56, .97, .56);
        put(cyl, lit, 0x567031, 0, .97, 0, .161, .6, .16, 0, 0, .25);
        for (let d of both) put(tri, raw, neon(gold, 4), d * .44, .14, 1.206, .32, .42, .25, 0, d * .28,
          d * .18);
        put(arch, raw, neon(gold, 3), 0, -.27, 1.19, .625, .336, .85, 0, 0, PI);
      });
    }
    candles();
  }
  if (S === 7) {
    const amber = 0xef7213,
      molasses = 0x903f0e;
    const comb = new T.TorusGeometry(1, .094, 6, 6),
      shell = new T.CylinderGeometry(1, 1, 1, 6);
    const honey = custom(marble.clone(), '',
      'float a=dot(coord.xy,vec2(.69,.47))+clock*.49;diffuseColor.rgb+=vec3(1.,.4,.03)*.67*pow(max(0.,cos(a*5.)),16.);'
      );
    for (let j = -20; j < 8; j++)
      for (let k = 0; k < 9; k++) {
        let x = j * 6.75,
          y = (k + .5 * (j & 1)) * 7.794 - 18,
          z = -39 + 1.32 * sin(k * .66 + j * .4);
        if (y > 17 + 12 * cos(j * .9) + R(-7, 8)) continue;
        put(comb, lit, 0xffbe26, x, y, z, 4.51);
        put(comb, marble, gold, x, y, z + .36, 4.42, 4.42, 1);
        if (rand() < .62) put(shell, honey, pick([amber, 0xf4aa10, molasses, 0xffbf3e]), x, y, z - 1.04, 4.4,
          2, 4.4, PI / 2, PI / 6);
        if (rand() < .11) put(ball, lit, gold, x, y - 4.4, z + .24, .44, 1.86, .44);
      }
    const wing = custom(raw.clone(), 'transformed.z+=.58*sin(25.*clock+instanceMatrix[3].x)*position.y;');

    function bee() {
      put(ball, lit, 0xffaa16, 0, 0, 0, 1.25, .77, .77);
      for (let x of [-.7, -.06]) put(cyl, lit, 0x482033, x, 0, 0, .791 - x * x * .22, .32, .795 - x * x * .22,
        0, 0, PI / 2);
      put(ball, lit, 0x472137, .94, .063, 0, .71);
      for (let d of both) {
        put(ball, raw, 0xb1ffff, -.04, .99, d * .33, .44, .96, .12, .59 * d, 0, -.11);
        put(ball, raw, white, 1.35, .2, d * .52, .231, .296, .2);
        put(ball, raw, 0x211826, 1.44, .18, d * .665, .109, .17, .105);
        rod(1, .4, d * .12, 1.46, 1.12, d * .41, .036, 0x442225);
        put(ball, lit, 0x42202a, 1.46, 1.12, d * .41, .124);
      }
    }
    for (let k = 0; k < 34; k++) moving(R(-133, 22), R(-10, 31), R(-31, -17), R(.56, 2.2), bee, R(2, 5), -
    .29);
    for (let k = -12; k < 4; k++) {
      let x = k * 8.85,
        y = R(-10, 4),
        z = R(-29, -16);
      rod(x, -16, z, x, y, z, .29, 0x457126);
      for (let d of both) put(ball, lit, 0x648921, x + d * 1.46, y - 6 + d, z, 1.15, 2.85, .37, .2, 0, -d *
        .86);
      for (let j = 0; j < 14; j++) {
        let a = j * TAU / 14;
        put(ball, lit, white, x + 3.53 * sin(a), y + 3.53 * cos(a), z, .85, 2.23, .43, .257, 0, -a);
      }
      put(ball, lit, 0xff8b11, x, y, z + .31, 2.29, 2.29, 1.24);
    }
  }
  if (S === 8) {
    const shades = [0x105260, 0x0d6661, 0x30765d, 0x32754a];
    const bamboo = custom(lit.clone(), '',
      'float k=fract((coord.y+.5)*14.);diffuseColor.rgb*=.85+.28*cos(coord.x*4.)+.83*step(.94,k)-.65*step(.98,k);'
      );
    const leaf = custom(lit.clone(), 'transformed.x+=.18*position.y*sin(clock*1.84+instanceMatrix[3].x);');
    for (let k = 0; k < 238; k++) {
      let x = R(-127, 59),
        z = R(-89, -17),
        h = R(34, 74),
        r = R(.21, .86),
        a = R(-.23, .23),
        c = pick(shades);
      put(cyl, bamboo, c, x, h / 2 - 18, z, r, h, r, 0, 0, a);
      for (let i = 0; i < 3; i++) {
        let d = pick(both),
          y = R(-8, 32),
          X = x - (y - (h / 2 - 18)) * Math.tan(a),
          Z = z + 1;
        if (y > h - 19) continue;
        rod(X, y, z, X + 4 * d, y + 2, Z, .083, c, cone);
        for (let j = 0; j < 7; j++) {
          let v = R(.25, 1);
          put(pebble, leaf, c, X + (4 * v + .95) * d, y + 2 * v + R(-.18, .62), Z, .31, R(1.04, 2.53), .15, 0,
            .44, R(.82, 2.43) * d);
        }
      }
    }
    for (let i = -8; i < 3; i++) {
      let x = i * 13 + 4,
        z = R(-30, -15),
        y = R(-6, 8),
        c = 0x476465;
      put(cyl, lit, c, x, (y - 16) / 2, z, .89, y + 16, .89);
      box(x, y, z, 5, .82, 5, c);
      box(x, y + 2, z, 3.27, 3.62, 3.27, c);
      stripe(x, y + 2, z + 1.66, 2.64, 2.54, .16, 0xffad44, 3.5);
      flame(x, y + 2, z + 1.9, .56);
      for (let d of [-1, 0, 1]) box(x + d * .71, y + 2, z + 1.8, .12, 3, .14, c);
      put(spire, lit, c, x, y + 4.67, z, 4.53, 2.74, 4.53, 0, PI / 4);
      put(ball, lit, c, x, y + 6, z, .74);
    }
    for (let i = 0; i < 390; i++) moving(R(-108, 32), R(-11, 31), R(-39, -11), R(.19, .71), () => flame(0, 0,
      0, .171, 0xcdff43), R(-1, 1));
  }
  if (S === 9) {
    const ice = 0xdaf4ff,
      cyan = 0x32daff,
      stone = 0x384a62;
    const slab = new T.CylinderGeometry(.78, 1, 1, 7);
    const rune = new T.MeshStandardMaterial({
      color: cyan,
      emissive: cyan,
      emissiveIntensity: 2.69
    });
    const sigils = [
      [
        [0, 5, 0, -5],
        [0, 5, 2, 3],
        [2, 3, 0, 0],
        [0, 0, 2, -3],
        [2, -3, 0, -5]
      ],
      [
        [0, 5, 0, -5],
        [-2, 1, 0, 5],
        [2, 1, 0, 5],
        [-2, -1, 0, -5],
        [2, -1, 0, -5]
      ],
      [
        [-2, 5, -2, -5],
        [2, 4, -2, 0],
        [2, 5, 2, -5],
        [-2, -4, 2, 0]
      ],
      [
        [0, 0, -2, 2],
        [-2, 2, 0, 5],
        [0, 5, 2, 2],
        [2, 2, 0, 0],
        [0, 0, 2, -5],
        [0, 0, -2, -5]
      ]
    ];

    function island() {
      put(slab, lit, stone, 0, -2, 0, 9, 4, 7.5);
      put(slab, lit, ice, 0, -.12, 0, 7.44, .69, 6.39);
      for (let i = 0; i < 11; i++) {
        let a = TAU * i / 11,
          h = R(3, 11);
        put(pebble, lit, pick([0x243448, 0x495768, 0x596d81]), 5 * sin(a), -h * .65 - 1.5, 4 * cos(a), R(2,
          4), h * .73, 2.9, .08 * sin(a), a, .15 * sin(a));
      }
      put(slab, lit, stone, 0, 7, 0, 4.86, 16, 3.61, 0, -.47);
      put(pebble, lit, ice, 0, 14.8, 0, 4.27, 1.62, 3.48);
      for (let [x, y, X, Y] of pick(sigils)) {
        let u = V(X - x, Y - y, 0),
          q = new T.Quaternion().setFromUnitVectors(V(0, 1, 0), u.clone().normalize());
        put(cyl, rune, cyan, (X + x) * .5, 7.73 + (Y + y) * .5, 3.43, .157, u.length() + .16, .157, q);
      }
      put(flat, glow, 0x318bcc, 0, 7, 3.65, 18);
    }
    for (let k = -6; k < 3; k++) moving(k * 19 + 6, R(-9, 9), R(-33, -23), R(.65, 1.23), island);
    for (let k = -6; k < 3; k++) moving(25 * k - 7, R(1, 21), R(-83, -54), R(.81, 1.76), island);
    for (let k = 0; k < 144; k++) moving(R(-116, 27), R(-12, 33), R(-52, -15), R(.22, 1.56), () => {
      put(pebble, lit, pick([stone, ice, blue]), 0, 0, 0, 1, 1.62, .83, .39, 0, .43);
    }, -.43);
  }
  if (S === 10) {
    const jade = 0x048472,
      pink = 0xc3175e,
      berry = 0x711237;
    const dome = new T.LatheGeometry([
      [0, 0],
      [.88, 0],
      [1.07, .4],
      [1.11, .69],
      [1.02, .97],
      [.84, 1.18],
      [.45, 1.4],
      [.14, 1.68],
      [0, 1.94]
    ].map(a => new T.Vector2(...a)), 28);
    const colors = [jade, pink, 0xf26293, 0x0c859e];

    function tower(x, y, z, r, c) {
      put(cyl, lit, cream, x, (y - 16) / 2, z, r, y + 16, r);
      for (let j = 0; j < 2; j++) {
        let h = y - r * (.32 + j * 2.05);
        if (h < -14) continue;
        for (let i = 0; i < 12; i++) {
          let a = i * TAU / 12,
            X = x + sin(a) * r,
            Z = z + cos(a) * r;
          put(arch, marble, gold, X, h - .6 * r, Z, r * .231, r * .46, r * .74, 0, a);
          put(circle, lit, berry, X, h - .6 * r, Z, r * .216, r * .434, 1, 0, a);
          put(cube, lit, berry, X, h - 1.06 * r, Z, .429 * r, .934 * r, .043 * r, 0, a);
        }
        for (let k of [0, 1.74]) put(cyl, marble, gold, x, h - k * r, z, r * 1.16, .128 * r, r * 1.16);
      }
      put(dome, lit, c, x, y, z, r);
      for (let i = 0; i < 16; i++) {
        let a = i * TAU / 16;
        put(pebble, marble, gold, x + 1.073 * r * sin(a), y + .57 * r, z + 1.073 * r * cos(a), r * .092, r *
          .306, r * .077, 0, a);
      }
      for (let k of [.12, .24, 1.72]) put(cyl, marble, gold, x, y + k * r, z, (k > 1 ? .16 : 1.03) * r, .066 *
        r, (k > 1 ? .16 : 1.03) * r);
      put(cone, marble, gold, x, y + 2 * r, z, .12 * r, .75 * r, .12 * r);
      flame(x, y + 2.38 * r, z, r * .095);
    }
    for (let j = -3; j < 2; j++) {
      let x = j * 39 + 2,
        z = R(-60, -38),
        y = R(12, 22);
      tower(x, y, z, 8.6, j % 2 ? jade : pink);
      for (let d of both) {
        tower(x + 11 * d, y - 6, z + 3, 4.56, j % 2 ? pink : jade);
        tower(x + 15 * d, y + .97, z + 11, 2.24, j % 2 ? jade : pink);
      }
    }

    function flower() {
      let c = pick([pink, 0xfe5585, 0xff963a]);
      for (let k = 0; k < 14; k++) {
        let a = k * TAU / 14;
        put(ball, lit, k % 2 ? c : pink, 1.58 * sin(a), 1.58 * cos(a), .11 * (k % 2), .84, 2.5, .44, k % 2 ?
          .38 : .07, 0, -a);
        put(pebble, marble, gold, 1.58 * sin(a), 1.58 * cos(a), .61, .09, 1.52, .15, .24, 0, -a);
      }
      put(ball, marble, gold, 0, 0, .56, 1.44, 1.44, .93);
      put(ball, lit, jade, 0, 0, 1.03, 1.08, 1.08, .84);
    }
    for (let k = -14; k < 5; k++) {
      let x = k * 7.84,
        z = R(-32, -16),
        y = R(-10, 5);
      rod(x, -17, z, x, y, z, .56, jade);
      for (let j = -3; j <= 3; j++) {
        let a = j * .51,
          h = R(4, 9);
        put(pebble, lit, pick([jade, 0x006449, 0x11594b]), x + sin(a) * h, -11 + h * cos(a), z - 4, 2.41, h *
          1.34, 1.41, .22, 0, -a);
      }
      moving(x, y, z, R(.7, 1.82), flower);
    }
    for (let k = 0; k < 128; k++) moving(R(-95, 24), R(-11, 28), R(-35, -15), R(.18, .72), () => {
      put(ball, lit, pick(colors), 0, 0, 0, 1, .26, .53, R(0, 3), 0, R(-1, 1));
    }, 2.34);
  }
  for (let [geo, shelf] of packets)
    for (let [m, list] of shelf) {
      const group = new T.InstancedMesh(geo, m, list.length),
        movingItems = [],
        tmp = new T.Matrix4();
      list.forEach(([mat, c, a], i) => {
        group.setMatrixAt(i, mat);
        group.setColorAt(i, c);
        if (a) movingItems.push([i, a, mat]);
      });
      if (movingItems.length) {
        group.frustumCulled = false;
        group.instanceMatrix.setUsage(T.DynamicDrawUsage);
        updates.push(() => {
          for (let [i, a, mat] of movingItems) group.setMatrixAt(i, tmp.multiplyMatrices(a.matrix, mat));
          group.instanceMatrix.needsUpdate = true;
        });
      }
      world.add(group);
    }
  return function(t, cam, i) {
    clock.value = t;
    for (let update of updates) update(t);
  };
}
