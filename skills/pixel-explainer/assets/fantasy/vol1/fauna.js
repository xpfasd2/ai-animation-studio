import * as T from 'three';

// Everything is placed in the same coordinate frame as the train. Moving
// groups and procedural materials all read the supplied film time.
export function fauna(scene, S) {
  if (S !== 4 && S !== 5) return () => {};
  const deep = S === 4,
    world = new T.Group();
  scene.add(world);
  world.name = deep ? 'Pelagic garden' : 'Arcade of impossible stairs';
  const {
    sin,
    cos,
    PI
  } = Math, tau = PI * 2, updates = [], time = {
    value: 0
  };
  let seed = 19012;
  const rand = () => ((seed = Math.imul(1664525, seed) + 1013904223 >>> 0) / 4294967296);
  const between = (a, b) => a + rand() * (b - a),
    pick = a => a[Math.floor(rand() * a.length)];
  const lit = new T.MeshStandardMaterial({
    roughness: .49,
    metalness: .116,
    side: T.DoubleSide
  });
  const vivid = new T.MeshBasicMaterial({
    side: T.DoubleSide
  });
  const cube = new T.BoxGeometry(),
    ball = new T.SphereGeometry(1, 18, 12),
    pearl = new T.SphereGeometry(1, 7, 5),
    pole = new T.CylinderGeometry(1, 1, 1, 20),
    hoop = new T.TorusGeometry(1, .067, 7, 36),
    spike = new T.ConeGeometry(1, 1, 8);
  const buf = new Map(),
    obj = new T.Object3D(),
    V = (...a) => new T.Vector3(...a);

  function record(geo, m, c, x, y, z, w = 1, h = w, d = w, a = 0, b = 0, e = 0) {
    if (!buf.has(geo)) buf.set(geo, new Map());
    const shelf = buf.get(geo);
    if (!shelf.has(m)) shelf.set(m, []);
    obj.position.set(x, y, z);
    obj.scale.set(w, h, d);
    if (a?.isQuaternion) obj.quaternion.copy(a);
    else obj.rotation.set(a, b, e);
    obj.updateMatrix();
    shelf.get(m).push([obj.matrix.clone(), new T.Color(c)]);
  }

  function block(x, y, z, w, h, d, c, a = 0, b = 0, e = 0) {
    record(cube, lit, c, x, y, z, w, h, d, a, b, e);
  }

  function rod(x, y, z, X, Y, Z, r, c, geom = pole) {
    const start = V(x, y, z),
      dir = V(X, Y, Z).sub(start),
      length = dir.length();
    const q = new T.Quaternion().setFromUnitVectors(V(0, 1, 0), dir.normalize());
    record(geom, lit, c, (x + X) / 2, (y + Y) / 2, (z + Z) / 2, r, length, r, q);
  }

  function dynamic(geo, m, x, y, z) {
    let k = new T.Mesh(geo, m);
    k.position.set(x, y, z);
    world.add(k);
    return k;
  }

  function surface(nx, ny, fn) {
    const p = [],
      idx = [],
      uv = [];
    for (let j = 0; j <= ny; j++)
      for (let i = 0; i <= nx; i++) {
        let u = i / nx,
          v = j / ny,
          k = p.length / 3;
        p.push(...fn(u, v));
        uv.push(u, v);
        if (i && j) idx.push(k - nx - 2, k - nx - 1, k, k - nx - 2, k, k - 1);
      }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(p, 3));
    g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2));
    g.setIndex(idx);
    g.computeVertexNormals();
    return g;
  }

  function warp(m, code) {
    m.onBeforeCompile = sh => {
      sh.uniforms.filmTime = time;
      sh.vertexShader = 'uniform float filmTime;\n' + sh.vertexShader.replace('#include <begin_vertex>',
        '#include <begin_vertex>\n' + code);
    };
    m.customProgramCacheKey = () => code;
    return m;
  }
  if (deep) {
    const mint = 0x48ffdf,
      pink = 0xff7f9d,
      blue = 0x39c5ff,
      gold = 0xffc784;
    const reef = [0x075460, 0x0a7776, 0x1c5372, 0x254076],
      buds = [pink, mint, blue, gold, 0xcd89ff];
    const base = surface(82, 48, (u, v) => {
      const x = 240 * u - 137,
        z = 149 * v - 115;
      return [x, -16.4 + 1.4 * cos(x * .144) + 1.2 * sin(z * .212) + .51 * cos(x * .63 - z * .48), z];
    });
    dynamic(base, new T.MeshStandardMaterial({
      color: 0x063949,
      side: T.DoubleSide,
      roughness: .89
    }), 0, 0, 0);
    // The perimeter stays outside the train and balloon flight paths.
    for (let j = 0; j < 76; j++) {
      const x = between(-103, 73),
        z = between(-72, -11),
        h = between(3.5, 9.6);
      record(ball, lit, pick(reef), x, -17, z, between(4, 12), h, between(5, 9));
      for (let n = 0; n < 6; n++) {
        const X = x + between(-2.3, 2.3),
          Z = z + between(-1.6, 1.6),
          f = rand() * 3.95;
        record(spike, lit, rand() < .4 ? 0x19868c : 0x218d79, X, -16 + h, Z, .29, 3 + f, .26, between(-.4,
          .4), 0, between(-.71, .71));
        if (n % 2) continue;
        let cy = h - 17.5,
          dx = between(-.22, .22);
        const c = pick(buds);
        for (let b = 0; b < 3; b++) {
          const k = b === 2 ? X + .6 : X + dx * b;
          rod(X, cy, Z, k, cy + 1.74, Z + .06 * b, .146, c, spike);
          record(pearl, vivid, c, k, cy + 1.74, Z + .06 * b, .18);
          cy += 1.15;
        }
      }
    }
    // Varying sunshafts have a soft, feathered cross section.
    const beam = new T.MeshBasicMaterial({
      transparent: true,
      blending: T.AdditiveBlending,
      side: T.DoubleSide,
      depthWrite: false,
      opacity: .115,
      color: 0x73ebff,
      fog: false
    });
    beam.forceSinglePass = true;
    beam.onBeforeCompile = sh => {
      sh.vertexShader = 'varying vec2 sunUV;\n' + sh.vertexShader.replace('#include <begin_vertex>',
        '#include <begin_vertex>\nsunUV=uv;');
      sh.fragmentShader = 'varying vec2 sunUV;\n' + sh.fragmentShader.replace('#include <color_fragment>', `
        diffuseColor.a*=pow(max(0.,sin(sunUV.x*3.14159)),3.)*smoothstep(.02,.5,sunUV.y);
      `);
    };
    const shaft = surface(1, 1, (u, v) => [(u - .5) * (1.32 - .8 * v) + .8 * v, v, 0]);
    for (let j = 0; j < 27; j++) record(shaft, beam, 0xffffff, between(-119, 43), -27, between(-78, -22),
      between(6, 23), 94, 1, 0, between(-.32, .32), -.117);
    // Luminous bells and scalloped skirts; each radial has a pulse and filaments.
    const bell = surface(38, 10, (u, v) => {
      const a = u * tau,
        q = v * 1.87,
        r = sin(q) * (1 + .051 * cos(a * 12));
      return [r * sin(a), .894 * cos(q) + .063 * v ** 4 * cos(a * 12), r * cos(a)];
    });
    const lace = surface(48, 2, (u, v) => {
      const a = u * tau,
        r = .954 * (1 + .049 * cos(12 * a)) + .016 * v;
      return [r * sin(a), -.222 - .105 * v + .062 * cos(12 * a), r * cos(a)];
    });
    const pinkMat = new T.MeshBasicMaterial({
      transparent: true,
      opacity: .76,
      side: T.DoubleSide,
      depthWrite: false
    });
    pinkMat.forceSinglePass = true;
    pinkMat.onBeforeCompile = sh => {
      sh.vertexShader = 'varying vec2 bellUV;\n' + sh.vertexShader.replace('#include <begin_vertex>',
        '#include <begin_vertex>\nbellUV=uv;');
      sh.fragmentShader = 'varying vec2 bellUV;\n' + sh.fragmentShader.replace('#include <color_fragment>', `
        #include <color_fragment>
        float streak=pow(max(0.,cos(75.398*bellUV.x)),12.);
        float v=bellUV.y;
        diffuseColor.rgb*=.33+.67*abs(v-.56)+streak*.46;
        diffuseColor.rgb+=.33*vec3(.79,1.,1.)*smoothstep(.71,1.,v);
      `);
    };
    const tentacle = new T.MeshBasicMaterial({
      transparent: true,
      opacity: .87,
      side: T.DoubleSide
    });
    warp(tentacle, `
      float a=position.y;
      transformed.x+=.106*cos(3.6*a+filmTime*2.7+position.z*8.)*a;
      transformed.z+=.089*sin(a*3.+filmTime*2.1)*a;`);
    const ribbon = surface(1, 35, (u, v) => [(u - .5) * (.089 - .078 * v), -v * 2.82, 0]);
    const jelly = [
      [-9, 19, -21, 2.4],
      [2.1, 16.6, -21, 2.1],
      [8, 9, -24, 1.5],
      [-16, 13.7, -25, 1.77],
      [-30, 6, -20, 2.54],
      [-38, 12, -16, 2.2],
      [-55, 7, -15, 2.61],
      [-78, 9, -19, 3.5],
      [-13, -.7, -18, 1.82],
      [10, 4, -19, 1.58],
      [-4, 31, -31, 3.6],
      [13, 26, -27, 3.8],
      [-26, 25, -35, 3.44],
      [-1, 1, -41, 2.31]
    ];
    for (let i = 0; i < 25; i++) jelly.push([between(-83, 49), between(0, 43), between(-69, -34), between(1,
      3.3)]);
    jelly.forEach(([x, y, z, r], i) => {
      const c = i % 3 === 0 ? pink : i % 3 === 1 ? mint : blue,
        phase = i * 1.58;
      const m = new T.Group();
      m.position.set(x, y, z);
      world.add(m);
      const cap = new T.InstancedMesh(bell, pinkMat, 1);
      cap.setMatrixAt(0, new T.Matrix4());
      cap.setColorAt(0, new T.Color(c).multiplyScalar(2.6));
      m.add(cap);
      const trim = new T.Mesh(lace, new T.MeshBasicMaterial({
        color: c,
        side: T.DoubleSide
      }));
      m.add(trim);
      const fringe = new T.InstancedMesh(ribbon, tentacle, 9);
      m.add(fringe);
      for (let k = 0; k < 9; k++) {
        const a = tau * k / 9;
        obj.position.set(.626 * sin(a), -.218, .626 * cos(a));
        obj.rotation.set(0, -.23, .066 * sin(a));
        obj.scale.set(1, between(.419, .99), 1);
        obj.updateMatrix();
        fringe.setMatrixAt(k, obj.matrix);
        fringe.setColorAt(k, new T.Color(k % 2 ? c : 0xffe3e4).multiplyScalar(1.41));
      }
      updates.push(t => {
        const p = t * 3.01 + phase,
          q = sin(p);
        m.position.set(x + 1.35 * cos(.6 * t + phase), y + .55 * (t - 2.5) + .34 * sin(p), z + .69 *
          sin(.7 * t + phase));
        m.scale.setScalar(r);
        m.rotation.z = .154 * sin(.91 * t + phase);
        cap.scale.set(1 + .108 * q, 1 - .145 * q, 1 + .108 * q);
        trim.scale.copy(cap.scale);
      });
    });
    // Shoals turn in unison. Their broad fins bend along the span.
    const manta = surface(22, 15, (u, v) => {
      const x = 2 * u - 1,
        d = 2 * v - 1;
      return [d * (1 - .962 * Math.abs(x)) - .47 * x * x - 1.67 * Math.exp(-178 * x * x) * Math.max(0, -
        d) ** 6, .27 * cos(x * PI) * (1 - d * d), x * 1.82
      ];
    });
    const fishMat = warp(new T.MeshStandardMaterial({
      side: T.DoubleSide,
      color: 0x3276a0,
      emissive: 0x0c344a
    }), `
      transformed.y+=.29*position.z*position.z*sin(filmTime*2.42+position.z*.7-position.x);
    `);
    for (let i = 0; i < 16; i++) {
      const x = between(-73, 21),
        y = between(3, 32),
        z = between(-56, -25),
        speed = between(2, 4.53);
      const fish = dynamic(manta, fishMat, x, y, z);
      fish.scale.setScalar(between(.83, 2.14));
      fish.rotation.x = .65;
      updates.push(t => {
        fish.position.x = x + speed * t;
        fish.position.y = y + .857 * sin(t + i);
      });
    }
    const bubbles = new T.InstancedMesh(new T.TorusGeometry(1, .084, 4, 16), new T.MeshBasicMaterial({
      color: 0xbeffff,
      transparent: true,
      opacity: .63,
      depthWrite: false
    }), 255);
    world.add(bubbles);
    bubbles.frustumCulled = false;
    const bubblesAt = Array.from({
      length: 255
    }, () => [between(-74, 34), between(-23, 49), between(-41, -13), between(.017, .161)]);
    updates.push(t => {
      bubblesAt.forEach(([x, y, z, r], j) => {
        obj.position.set(x + .39 * sin(1.88 * t + j), y + t * (1.2 + 6 * r), z);
        obj.scale.setScalar(r);
        obj.rotation.set(.21, -.16, 0);
        obj.updateMatrix();
        bubbles.setMatrixAt(j, obj.matrix);
      });
      bubbles.instanceMatrix.needsUpdate = true;
    });
  } else {
    const red = 0xff314b,
      blue = 0x1559d4,
      yellow = 0xffb90f,
      green = 0x0dc7ad,
      black = 0x181436,
      light = 0xfff1dc,
      pink = 0xff8cb6,
      purple = 0x7656db,
      colors = [red, blue, yellow, green, pink, purple];
    const floor = new T.PlaneGeometry(312, 224);
    const mat = new T.MeshBasicMaterial();
    mat.onBeforeCompile = sh => {
      sh.vertexShader = 'varying vec2 board;\n' + sh.vertexShader.replace('#include <begin_vertex>',
        '#include <begin_vertex>\nboard=position.xy*.33;');
      sh.fragmentShader = 'varying vec2 board;\n' + sh.fragmentShader.replace('#include <color_fragment>', `
        vec2 p=fract(board*.5)*2.-1.;
        float q=smoothstep(-.006,.006,p.x*p.y);
        diffuseColor.rgb=mix(vec3(.012,.007,.027),vec3(1.,.884,.752),q);`);
    };
    dynamic(floor, mat, -20, -14, 0).rotation.x = -PI / 2;

    function column(x, z, h, r, c, stripe) {
      for (let i = 0; i < 10; i++) record(pole, lit, i % 2 ? c : stripe, x, -14 + h * (i + .5) * .1, z, r, h *
        .1, r);
      for (let y of [-13.51, h - 14.4]) record(pole, lit, c, x, y, z, r * 1.24, .922, r * 1.24);
      record(ball, lit, pick(colors), x, h - 13 + r, z, r * .95);
    }
    const lintel = new T.Shape();
    lintel.moveTo(-1.45, 0);
    lintel.absarc(0, 0, 1.45, PI, 0, true);
    lintel.lineTo(1, 0);
    lintel.absarc(0, 0, 1, 0, PI, false);
    lintel.closePath();
    const arch = new T.ExtrudeGeometry(lintel, {
      depth: .52,
      curveSegments: 24,
      bevelEnabled: false
    });

    function gateway(x, y, z, r, c) {
      record(arch, lit, c, x, y, z, r, r, r);
      for (let s of [-1, 1]) {
        block(x + 1.225 * r * s, (y - 14) * .5, z + .26 * r, .45 * r, y + 14, .52 * r, c);
        block(x + 1.225 * r * s, y - .41 * r, z + .26 * r, .49 * r, .084 * r, .56 * r, light);
      }
    }

    function stair(x, y, z, w, n, c, direction) {
      for (let i = 0; i < n; i++) {
        const X = x + w * i * direction,
          Y = y + w * i * .694;
        block(X, Y, z, w * 1.002, w * 1.034, w * 3, c);
        block(X, Y + .55 * w, z, w, .081 * w, w * 3.023, light);
      }
      block(x + direction * w * (n - 1) * .5, y + w * (n - 1) * .347 - .54 * w, z, w * 1.208 * n, w * .37, w *
        2.714, c, 0, 0, direction * .607);
    }
    gateway(-24, 10, -32, 6.7, red);
    gateway(12, 15, -34, 7.4, blue);
    gateway(-56, 7, -22, 7.6, yellow);
    gateway(-87, 8, -28, 7, blue);
    gateway(1, 4, -56, 9, yellow);
    gateway(-8, 26, -68, 10, purple);
    for (let i = 0; i < 21; i++) {
      const x = -91 + i * 6.738,
        z = -52 - 12 * cos(i * 1.87);
      column(x, z, between(16, 48), between(1.17, 2.21), pick([red, blue, green, black]), light);
    }
    for (let i = 0; i < 7; i++) {
      column(-76 + i * 14, -21 + 4 * sin(i * 5), between(14, 26), 1.214, i % 3 ? black : blue, light);
    }
    stair(-20, 4, -19, 1.063, 13, blue, 1);
    stair(-8, 13.3, -32, 1.166, 13, red, 1);
    stair(24, -13, -18, .931, 16, yellow, -1);
    stair(-61, -5, -17, 1.16, 17, green, 1);
    stair(-36, 14, -53, 1.58, 14, yellow, 1);
    stair(-16, -12, -24, 1.175, 12, pink, 1);
    for (let i = 0; i < 164; i++) {
      let x = between(-88, 48),
        z = between(-71, -16),
        h = between(1, 10);
      const c = pick(colors);
      block(x, -14 + h * .5, z, 3.91, h, 3.91, c);
      if (i % 3 === 0) record(ball, lit, pick(colors), x, -14 + h + 1.55, z, 1.55);
    }
    const ring = new T.TorusGeometry(1, .26, 12, 38),
      prism = new T.OctahedronGeometry(1);
    const shapes = [ring, cube, ball, prism, new T.TorusKnotGeometry(.72, .206, 66, 8), new T.ConeGeometry(
      .82, 1.83, 4)];
    const placed = [
      [-9, 21, -25, 3.37],
      [.6, 11.1, -18, 2.16],
      [5.2, 21, -28, 3.8],
      [-15, 13, -24, 3.21],
      [-34, 6.9, -17, 3.6],
      [-67, 6.7, -22, 4.27],
      [-43, 14, -31, 4.3],
      [9.1, 3, -25, 3.6],
      [-24, 29, -29, 4.7],
      [11, 33, -36, 3.11],
      [-4, 36, -45, 6.27]
    ];
    for (let j = 0; j < 35; j++) placed.push([between(-91, 36), between(6, 51), between(-84, -39), between(
      1.31, 5.32)]);
    placed.forEach(([x, y, z, r], i) => {
      const k = dynamic(shapes[i % shapes.length], new T.MeshStandardMaterial({
        color: pick(colors),
        roughness: .359,
        metalness: .082
      }), x, y, z);
      k.scale.setScalar(r);
      updates.push(t => {
        k.rotation.set(.55 * sin(.7 * t + i), .471 * t + .854 * i, .181 * t + i);
        k.position.y = y + sin(1.34 * t + i) * 1.33;
        k.position.x = x + .537 * cos(.8 * t + i);
      });
    });
    for (let i = 0; i < 47; i++) {
      const x = between(-81, 47),
        z = between(-49, -21),
        y = between(3, 42),
        r = between(.154, .64);
      record(hoop, lit, pick([black, blue, light]), x, y, z, r * 2);
      record(ball, lit, pick(colors), x, y, z, r);
    }

  }
  for (const [geo, shelf] of buf)
    for (const [material, list] of shelf) {
      const layer = new T.InstancedMesh(geo, material, list.length);
      list.forEach(([m, c], i) => {
        layer.setMatrixAt(i, m);
        layer.setColorAt(i, c);
      });
      world.add(layer);
    }
  return function(t, cam, i) {
    for (const update of updates) update(t);
  };
}
