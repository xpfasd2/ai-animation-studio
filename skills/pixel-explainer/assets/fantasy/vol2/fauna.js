import * as T from 'three';

// Everything is placed in the same coordinate frame as the train. Moving
// groups and procedural materials all read the supplied film time.
export function fauna(scene, S) {
  if (![1, 2, 5].includes(S)) return () => {};
  const world = new T.Group();
  scene.add(world);
  world.name = ({
    1: 'Golden hours',
    2: 'Glowcap forest',
    5: 'Cathedral of light'
  })[S];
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

  const gold = 0xffbe50,
    bronze = 0xaa5426,
    ivory = 0xffedbb,
    ink = 0x102246;
  const metal = new T.MeshStandardMaterial({
    roughness: .277,
    metalness: .739,
    side: T.DoubleSide
  });
  const flat = new T.PlaneGeometry(1, 1),
    circle = new T.CircleGeometry(1, 84);

  function paint(draw, w = 1024, h = w) {
    const canvas = document.createElement('canvas');
    canvas.width = w;
    canvas.height = h;
    const c = canvas.getContext('2d');
    draw(c, w, h);
    const map = new T.CanvasTexture(canvas);
    map.colorSpace = T.SRGBColorSpace;
    map.anisotropy = 4;
    return map;
  }
  const blend = (c, opacity) => new T.MeshBasicMaterial({
    color: c,
    depthWrite: false,
    transparent: true,
    opacity,
    side: T.DoubleSide,
    blending: T.AdditiveBlending
  });
  const halo = paint((c, w) => {
    const g = c.createRadialGradient(w * .5, w * .5, 0, w * .5, w * .5, w * .5);
    g.addColorStop(0, '#fff');
    g.addColorStop(.27, '#ffffff40');
    g.addColorStop(1, '#ffffff00');
    c.fillStyle = g;
    c.fillRect(0, 0, w, w);
  }, 96);
  const beam = blend(S === 2 ? 0xffe487 : S === 1 ? 0xffc76d : 0xffd492, S === 5 ? .218 : .133);
  beam.forceSinglePass = true;
  beam.map = paint((c, w, h) => {
    const g = c.createLinearGradient(0, 0, w, 0);
    g.addColorStop(0, '#ffffff00');
    g.addColorStop(.38, '#ffffff87');
    g.addColorStop(.59, '#ffffffdc');
    g.addColorStop(1, '#ffffff00');
    c.fillStyle = g;
    c.fillRect(0, 0, w, h);
  }, 96, 16);
  for (let j = 0; j < 21; j++) {
    let x = between(-109, 48),
      width = between(1.77, 10);
    record(flat, beam, 0xffffff, x, 16, between(-56, -14), width, 106, 1, .052, 0, -.395);
  }
  const sand = S === 1,
    forest = S === 2,
    ground = forest ? 0x06413b : sand ? 0xcf802e : 0x12204e;
  const terrain = surface(111, 72, (u, v) => {
    const x = u * 278 - 164,
      z = v * 172 - 107;
    const f = sin(.113 * x + .074 * z) + .523 * cos(x * .249 - z * .136) + .36 * sin(x * .41 + z * .392);
    return [x, -13 + (S === 5 ? 0 : 1.473 * f), z];
  });
  dynamic(terrain, new T.MeshStandardMaterial({
    color: ground,
    roughness: S === 5 ? .164 : .811,
    side: T.DoubleSide
  }), 0, 0, 0);
  const glow = blend(0xffffff, .891);
  glow.forceSinglePass = true;
  glow.map = halo;
  // Spark points are camera-facing sprites. Heights wrap only under the floor.
  const n = forest ? 794 : sand ? 1658 : 360;
  const arr = [],
    sizes = [];
  for (let j = 0; j < n; j++) {
    let x = between(-94, 48),
      z = between(-59, -12),
      y = between(-14, 54);
    if (sand && j % 3) {
      const ix = j % 13;
      x = -73 + ix * 7.913 + between(-.846, .846);
      z = -25.4 + 4 * cos(ix * .68) + between(-.81, .81);
    }
    arr.push(x, y, z);
    sizes.push(between(.44, 1.23));
  }
  const pointGeo = new T.BufferGeometry();
  pointGeo.setAttribute('position', new T.Float32BufferAttribute(arr, 3));
  pointGeo.setAttribute('s', new T.Float32BufferAttribute(sizes, 1));
  const dust = new T.ShaderMaterial({
    uniforms: {
      filmTime: time
    },
    transparent: true,
    depthWrite: false,
    blending: T.AdditiveBlending,
    vertexShader: `
      uniform float filmTime;attribute float s;varying float pulse;
      void main(){
        vec3 p=position;
        p.x+=sin(p.y*.66+s*21.+filmTime*1.41)*${forest?'1.32':'.37'};
        p.y=mod(p.y+17.+filmTime*s*${sand?'-6.22':forest?'1.18':'.48'},71.)-17.;
        vec4 mv=modelViewMatrix*vec4(p,1.);
        pulse=.58+.42*cos(filmTime*4.5+position.x*31.);
        gl_PointSize=clamp(${forest?'650.':sand?'160.':'236.'}*s/max(.1,-mv.z),1.1,39.);
        gl_Position=projectionMatrix*mv;
      }`,
    fragmentShader: `
      varying float pulse;
      void main(){
        float d=2.*length(gl_PointCoord-.5);float a=max(0.,1.-d);
        gl_FragColor=vec4(${forest?'vec3(1.44,1.67,.114)':sand?'vec3(1.5,.69,.08)':'vec3(1.2,.76,.237)'},pulse*(a*a+.92*(1.-smoothstep(.04,.25,d))));
      }`
  });
  world.add(new T.Points(pointGeo, dust));
  if (sand) {
    // Lacquered palms of time, guilloche dials and toothed, cast wheels.
    const dialMap = paint((c, w) => {
      c.translate(w / 2, w / 2);
      const grad = c.createRadialGradient(0, 0, 17, 0, 0, 512);
      grad.addColorStop(0, '#174b61');
      grad.addColorStop(.632, '#0e3651');
      grad.addColorStop(.642, '#fff5c9');
      grad.addColorStop(1, '#d88d36');
      c.fillStyle = grad;
      c.fillRect(-512, -512, 1024, 1024);

      function ring(r, k, col = '#e5aa47') {
        c.beginPath();
        c.arc(0, 0, r, 0, tau);
        c.strokeStyle = col;
        c.lineWidth = k;
        c.stroke();
      }
      ring(483, 13, '#51311b');
      ring(447, 5, '#5e391b');
      ring(327, 12);
      ring(318, 3, '#4e2718');
      ring(242, 5);
      ring(121, 4);
      ring(55, 17);
      for (let i = 0; i < 120; i++) {
        c.save();
        c.rotate(tau * i / 120);
        c.fillStyle = '#2d1f1a';
        c.fillRect(-2, -474, i % 5 ? 4 : 7, i % 5 ? 16 : 26);
        if (i % 10 === 0) {
          c.font = '900 97px Georgia';
          c.textAlign = 'center';
          c.textBaseline = 'middle';
          c.fillText(['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'][i / 10],
            0, -385, 164);
          c.strokeStyle = '#f4c261';
          c.lineWidth = 3;
          c.beginPath();
          c.ellipse(0, -177, 47, 131, 0, 0, tau);
          c.stroke();
          c.fillStyle = '#ffde7d';
          c.fillRect(-4, -298, 8, 71);
        }
        c.restore();
      }
    });
    const face = new T.MeshBasicMaterial({
      color: 0xb9aea2,
      map: dialMap
    });

    function mount(x, y, z, r, a, fn) {
      const c = cos(a),
        s = sin(a);
      fn((geo, mat, color, dx, dy, dz, w, h, d, rx = 0, rz = 0) => {
        const q = new T.Quaternion().setFromEuler(new T.Euler(rx, a, rz, 'YXZ'));
        record(geo, mat, color, x + r * (dx * c + dz * s), y + r * dy, z + r * (dz * c - dx * s), w * r,
          h * r, d * r, q);
      });
    }
    const hand = new T.Shape();
    hand.moveTo(-.019, -.213);
    hand.lineTo(-.021, .62);
    hand.lineTo(-.057, .708);
    hand.lineTo(0, .952);
    hand.lineTo(.057, .708);
    hand.lineTo(.021, .62);
    hand.lineTo(.019, -.213);
    hand.closePath();
    const minute = new T.ExtrudeGeometry(hand, {
      depth: .02,
      bevelThickness: .004,
      bevelSize: .008,
      bevelSegments: 1
    });

    function watch(x, y, z, r, a, i) {
      mount(x, y, z, r, a, put => {
        put(pole, metal, bronze, 0, 0, 0, 1.092, .27, 1.092, PI / 2);
        put(circle, face, 0xffffff, 0, 0, .14, 1, 1, 1);
        put(hoop, metal, gold, 0, 0, .128, 1.031, 1.031, 1.031);
        put(hoop, metal, bronze, 0, 0, .179, .654, .654, .564);
        put(pole, metal, bronze, 0, 1.136, 0, .122, .19, .122);
        put(hoop, metal, gold, 0, 1.338, 0, .216, .216, .53);
        put(ball, metal, gold, 0, 0, .237, .082, .082, .063);
        for (let j = 0; j < 24; j++) {
          let t = j * tau / 24;
          put(pearl, metal, j % 2 ? gold : ivory, 1.033 * cos(t), 1.033 * sin(t), .183, .027, .027, .023);
        }
      });
      for (let k of [0, 1]) {
        const m = dynamic(minute, new T.MeshStandardMaterial({
            color: k ? gold : 0xfff1b1,
            metalness: .43,
            roughness: .27,
            emissive: 0xb26410,
            emissiveIntensity: .32
          }),
          x + r * sin(a) * (.193 + k * .033), y, z + r * cos(a) * (.193 + k * .033));
        m.scale.set(r, k ? r * .66 : r, r);
        m.rotation.y = a;
        updates.push(t => m.rotation.z = i * 1.17 + (k ? 2.29 - t * .21 : -2.68 * t));
      }
    }
    [
      [-25, 26, -48, 5.68, -.09],
      [17, 15, -39, 5.825, -.27],
      [-32, 10, -23, 8.791, .47],
      [-61, 8, -20, 9.033, 1.05],
      [-87, 6, -28, 11.4, 1.1],
      [0, 2, -28, 4.395, -.14],
      [-17, 4, -23, 4.13, .23],
      [12, 37, -49, 11, -.21],
      [-33, 36, -56, 14, .23]
    ].forEach((a, i) => watch(...a, i));

    function gear(n) {
      const sh = new T.Shape();
      for (let i = 0; i < 4 * n; i++) {
        const a = i * tau / (4 * n),
          r = i % 4 < 2 ? 1 : .86;
        sh[i ? 'lineTo' : 'moveTo'](r * cos(a), r * sin(a));
      }
      sh.closePath();
      for (let i = 0; i < 7; i++) {
        const a = i * tau / 7,
          p = new T.Path();
        p.absarc(.527 * cos(a), .527 * sin(a), .194, 0, tau, true);
        sh.holes.push(p);
      }
      const bore = new T.Path();
      bore.absarc(0, 0, .152, 0, tau, true);
      sh.holes.push(bore);
      return new T.ExtrudeGeometry(sh, {
        depth: .085,
        bevelThickness: .014,
        bevelSize: .009,
        bevelSegments: 1,
        curveSegments: 6
      });
    }
    const cog = gear(27),
      cog2 = gear(15);
    const wheels = [
      [-18, 14, -25, 4.45],
      [1, 16, -27, 3.62],
      [8, 27, -35, 6.71],
      [-4, 9, -20, 2.21],
      [-22, 25, -36, 6.87],
      [-46, 7, -17, 5.81],
      [-72, 14, -18, 6.26]
    ];
    for (let i = 0; i < 24; i++) wheels.push([between(-86, 46), between(-3, 49), between(-77, -43), between(
      3.17, 9.2)]);
    wheels.forEach(([x, y, z, r], i) => {
      const m = dynamic(i % 2 ? cog : cog2, new T.MeshStandardMaterial({
        color: i % 3 ? gold : 0xcb6930,
        roughness: .277,
        metalness: .71
      }), x, y, z);
      m.scale.setScalar(r);
      m.rotation.y = between(-.48, .86);
      updates.push(t => m.rotation.z = i + t * (i % 2 ? .44 : -.81));
    });
    const dome = new T.SphereGeometry(1, 22, 12, 0, tau, 0, PI / 2);
    for (let i = 0; i < 19; i++) {
      let x = -95 + i * 8.2,
        z = -67 + 11 * cos(i * 2.44),
        h = between(30, 59);
      record(pole, lit, 0x20596c, x, h * .5 - 13, z, 3.921, h, 3.921);
      for (let y of [h - 13, h - 16, h - 28]) record(pole, metal, gold, x, y, z, 4.183, .647, 4.183);
      record(dome, metal, gold, x, h - 13, z, 4.014, 5.621, 4.014);
      record(spike, metal, gold, x, h - 5.719, z, .488, 5.81, .488);
      for (let d of [-1, 1]) record(pole, lit, ivory, x + 2.117 * d, h * .5 - 13, z + 3.481, .623, h, .623);
    }
    const dune = surface(170, 103, (u, v) => {
      const x = u * 202 - 127,
        z = v * 87 - 84;
      const w = x * .188 + .813 * sin(.237 * z);
      return [x, -10.23 + 1.96 * cos(w) + .626 * sin(.552 * x - .142 * z) + .464 * cos(z * .68) + .119 *
        sin(z * 2.42 + w * 1.114), z
      ];
    });
    const silk = new T.MeshStandardMaterial({
      color: 0xffc64c,
      metalness: .427,
      roughness: .54,
      side: T.DoubleSide
    });
    silk.onBeforeCompile = sh => {
      sh.uniforms.filmTime = time;
      sh.vertexShader = 'varying vec2 silkUv;\n' + sh.vertexShader.replace('#include <begin_vertex>',
        '#include <begin_vertex>\nsilkUv=position.xz;');
      sh.fragmentShader = 'varying vec2 silkUv;uniform float filmTime;\n' + sh.fragmentShader.replace(
        '#include <color_fragment>', `
        float a=cos(silkUv.y*3.+3.8*sin(silkUv.x*.44)+filmTime);
        diffuseColor.rgb*=.74+.261*a;
        totalEmissiveRadiance+=vec3(.39,.195,.044)*smoothstep(.87,.995,a);`);
    };
    dynamic(dune, silk, 0, 0, 0);
    const span = new T.TorusGeometry(1, .098, 8, 32, PI);
    for (let j = 0; j < 14; j++) {
      let x = -93 + j * 9.08;
      record(span, metal, gold, x, 2, -50, 4.542, 6.101, 4);
      record(pole, lit, ivory, x - 4.54, -5, -50, .666, 14, .666);
      record(pole, metal, gold, x - 4.54, 1.717, -50, .96, .714, .96);
    }
  } else if (forest) {
    const foliage = [0x06483d, 0x1c6041, 0x3a7832, 0x0b6248],
      leaves = [0x91b84a, 0x49b26e, 0x389756];
    const moss = warp(new T.MeshStandardMaterial({
        color: 0xffffff,
        side: T.DoubleSide,
        roughness: .85
      }),
      'transformed.x+=.17*sin(filmTime*1.42+instanceMatrix[3].x+position.y)*(1.+position.y);');
    const bell = surface(32, 13, (u, v) => {
      const a = tau * u,
        b = (.001 + v) * 1.746,
        r = sin(b) * (1 + .024 * cos(5 * a));
      return [r * cos(a), .667 * cos(b) + .035 * sin(4 * a) * v, r * sin(a)];
    });
    const skirt = surface(82, 5, (u, v) => {
      const f = .96 * v * (1 + .024 * cos(tau * u * 5));
      return [f * cos(tau * u), -.142 - .184 * (1 - v) + .031 * cos(tau * u * 4) * v + .027 * cos(tau *
        u * 41) * (1 - v), f * sin(tau * u)];
    });
    const stem = surface(14, 10, (u, v) => {
      const a = u * tau,
        r = .177 + .106 * (1 - v) + .15 * (1 - v) ** 6 + .046 * cos(v * tau);
      return [r * cos(a) + .16 * sin(v * tau), v, r * sin(a)];
    });
    const dots = paint((c, w, h) => {
      c.fillStyle = 'white';
      c.fillRect(0, 0, w, h);
      // Mask for cap speckles. Their albedo remains ivory under every cap tint.
      c.fillStyle = 'black';
      for (let j = 0; j < 5; j++) {
        let count = 6 + j * 3;
        for (let i = 0; i < count; i++) {
          const y = 1 - (j + 1) * .161,
            x = (i + .37 + .186 * sin(2 * j + i)) / count;
          const r = between(.025, .061);
          c.beginPath();
          c.ellipse(w * x, y * h, r * w * 3.8 / count, r * h, 0, 0, tau);
          c.fill();
        }
      }
    }, 1024, 512);
    const cap = new T.MeshStandardMaterial({
      map: dots,
      side: T.DoubleSide,
      roughness: .392
    });
    cap.onBeforeCompile = sh => {
      sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', '').replace(
        '#include <color_fragment>', `
        #include <color_fragment>
        float edge=texture2D(map,vMapUv).r;
        diffuseColor.rgb=mix(vec3(1.,.931,.73),diffuseColor.rgb,edge);
        totalEmissiveRadiance+=diffuseColor.rgb*(.21+.38*smoothstep(.72,.99,1.-vMapUv.y));
      `);
    };
    const lantern = new T.MeshStandardMaterial({
      emissive: 0xff8d45,
      emissiveIntensity: .592,
      side: T.DoubleSide
    });

    function mushroom(x, y, z, r, tint) {
      let h = y + 14.3;
      record(stem, lit, 0xffd58e, x, -14.3, z, r, h, r);
      record(bell, cap, tint, x, y, z, r, r, r);
      record(skirt, lantern, 0xffd486, x, y, z, r, r, r);
      record(hoop, vivid, 0xffb15e, x, y - .124 * r, z, .968 * r, .898 * r, .962 * r, PI / 2);
      record(flat, glow, 0xffab35, x, y - .35 * r, z + .4 * r, 2.3 * r, 1.15 * r, 1);
    }
    const focal = [
      [-71, 9, -15, 7.46],
      [-49, 5, -19, 7.4],
      [-29, 8, -21, 5.3],
      [-21, 12, -31, 5.25],
      [-9, 5, -41, 5.103],
      [8, 10, -27, 4.87],
      [14, 22, -34, 8.543],
      [-21, 26, -42, 9.43],
      [-12, 1, -23, 2.698],
      [12, -2, -18, 4.48]
    ];
    focal.forEach(([x, y, z, r], i) => mushroom(x, y, z, r, [0xc1232c, 0xe74d05, 0x991436][i % 3]));
    for (let i = 0; i < 25; i++) mushroom(between(-88, 44), between(-7.31, 16.22), between(-77, -41), between(
      2.64, 6.67), pick([0xdd2426, 0xff7214, 0xee3f26]));
    for (let j = 0; j < 59; j++) {
      const x = between(-112, 58),
        z = between(-83, -34),
        y = between(30, 62);
      record(stem, lit, pick([0x13423e, 0x153e32, 0x344831]), x, -15, z, 8.14, y + 15, 8.14);
      for (let n = -1; n <= 1; n++) record(ball, lit, pick(foliage), x + n * 5.77, y - 2.56 * Math.abs(n), z,
        8.61, 4.836, 7.75);
    }
    for (let j = 0; j < 33; j++) {
      const x = between(-94, 39),
        z = between(-46, -18),
        h = between(9, 32);
      let px = x;
      for (let k = 0; k < 9; k++) {
        let X = x + 1.116 * sin(.8 * k + x),
          y = h + 3.461 * k;
        rod(px, y, z, X, y + 3.49, z, .083, 0x457334);
        for (let a of [-1, 1]) record(pearl, moss, pick(leaves), px + a * .409, y + .137, z, .224, .795, .128,
          .18, 0, a * .752);
        px = X;
      }
    }
    for (let i = 0; i < 93; i++) {
      const x = between(-96, 61),
        z = between(-53, -7),
        h = between(1.6, 6.39);
      record(pearl, lit, pick(foliage), x, -14, z, 5.45, h, 4.74);
      for (let b = 0; b < 2; b++) {
        const top = -14 + h,
          y = top + between(2, 5),
          dx = between(-3, 3);
        rod(x, top, z, x + dx, y, z, .089, pick(leaves), spike);
        for (let j = 0; j < 5; j++)
          for (let s of [-1, 1]) record(pearl, moss, pick(leaves), x + dx * j / 5 + s * .697, top + (y -
            top) * j / 5 + .334, z, .194, .91, .137, .05, .18, s * 1.077);
      }
    }
  } else {
    // Leaded lancets and a twelve-fold rose, drawn as architectural glazing.
    const palette = ['#0324ad', '#032e78', '#d40a30', '#2785fe', '#dc1438', '#0d61da', '#ffb623', '#3b1faf'];

    function glazing(c, w) {
      const arc = (x, y, r, fill, line = 6) => {
        c.beginPath();
        c.arc(x, y, r, 0, tau);
        c.fillStyle = fill;
        c.fill();
        c.lineWidth = line;
        c.strokeStyle = '#402036';
        c.stroke();
      };
      c.translate(w / 2, w / 2);
      c.scale(w / 1024, w / 1024);
      arc(0, 0, 507, '#f7bc47');
      arc(0, 0, 490, '#12275f');
      for (let j = 0; j < 48; j++) {
        c.save();
        c.rotate(tau * j / 48);
        arc(0, 458, 28, palette[j % 8], 4);
        arc(0, 458, 9, '#fff2a7', 2);
        c.restore();
      }
      arc(0, 0, 429, '#e6ac42');
      arc(0, 0, 415, '#102455');
      for (let i = 0; i < 12; i++) {
        c.save();
        c.rotate(tau * i / 12);
        c.beginPath();
        c.moveTo(0, 80);
        c.bezierCurveTo(-81, 213, -102, 342, 0, 411);
        c.bezierCurveTo(102, 342, 81, 213, 0, 80);
        c.fillStyle = i % 2 ? '#1b68ed' : '#ce1030';
        c.fill();
        c.lineWidth = 7;
        c.strokeStyle = '#eebb56';
        c.stroke();
        for (let y of [177, 239, 307]) arc(0, y, 23 + (y - 177) * .144, i % 2 ? '#890929' : '#123ebb');
        for (let j = 0; j < 4; j++) arc(19 * cos(j * PI / 2), 307 + 19 * sin(j * PI / 2), 13.2, '#ffcc45', 4);
        arc(0, 307, 10, '#fffdd4', 3);
        arc(0, 371, 12, '#f1b12f', 3);
        c.rotate(PI / 12);
        arc(0, 391, 29, '#3779ff', 4);
        arc(0, 391, 14, '#ffe175', 2);
        c.restore();
      }
      arc(0, 0, 134, '#f8c458');
      arc(0, 0, 116, '#b11948');
      for (let i = 0; i < 8; i++) arc(69 * sin(i * PI / 4), 69 * cos(i * PI / 4), 32, '#318fff', 4);
      arc(0, 0, 48, '#ffc337');
      arc(0, 0, 29, '#fff7b9');
    }
    const rose = new T.MeshBasicMaterial({
      color: 0x7c78d7,
      map: paint(glazing, 1536, 1536),
      side: T.DoubleSide
    });
    const glass = new T.MeshBasicMaterial({
      map: paint((c, w, h) => {
        c.fillStyle = '#0f225c';
        c.fillRect(0, 0, w, h);
        c.lineWidth = 4;
        c.strokeStyle = '#130f36';
        for (let j = -1; j < 28; j++)
          for (let i = -1; i < 7; i++) {
            let x = i * 50 + (j % 2) * 25,
              y = j * 39;
            c.fillStyle = palette[(Math.abs(j * 3 + i)) % 8];
            c.beginPath();
            c.moveTo(x - 25, y);
            c.lineTo(x, y - 39);
            c.lineTo(x + 25, y);
            c.lineTo(x, y + 39);
            c.closePath();
            c.fill();
            c.stroke();
          }
        for (let x of [5, 44, 128, 212, 251]) {
          c.fillStyle = '#ecaf49';
          c.fillRect(x, 0, 5, h);
        }
        for (let j = 0; j < 5; j++) {
          c.save();
          c.translate(128, 99 + j * 203);
          c.scale(.151, .151);
          c.translate(-512, -512);
          glazing(c, 1024);
          c.restore();
        }
      }, 256, 1024),
      side: T.DoubleSide
    });
    const rib = new T.TorusGeometry(1, .027, 6, 64);
    const tracery = surface(22, 1, (u, t) => [u - .5, t * (.729 + .271 * Math.sqrt(1 - Math.abs(2 * u - 1))),
      0
    ]);
    const outer = 0x263170,
      inner = 0x432248,
      limestone = 0xffdfa8;
    for (let i = 0; i < 10; i++) {
      let x = -100 + i * 17,
        z = -51.2;
      block(x, 10, z - 1, 17.01, 53, 1.66, outer);
      for (let a of [-1, 0, 1]) {
        const X = x + a * 4.382;
        record(tracery, glass, 0xffffff, X, -10, z, 3.951, 26, 1);
        for (let s of [-1, 1]) rod(X + s * 2, -11, z + .397, X + s * 2, 9, z + .397, .18, gold);
      }
      record(circle, rose, 0xffffff, x, 24, z, 7.21);
      record(rib, metal, gold, x, 24, z + .1, 7.37);
      for (let y of [-8, 33]) block(x, y, z + .38, 17.16, .372, .922, gold);
    }

    function roseBay(x, y, z, r, a) {
      record(circle, rose, 0xffffff, x, y, z, r, r, r, 0, a);
      for (let f of [1, 1.094, 1.157]) record(rib, metal, f === 1.094 ? outer : gold, x, y, z, r * f, r * f,
        r * f, 0, a);
      for (let k = 0; k < 16; k++) {
        let X = 1.094 * r * sin(k * PI / 8),
          Y = 1.094 * r * cos(k * PI / 8);
        record(pearl, metal, gold, x + X * cos(a), y + Y, z - X * sin(a), .039 * r);
      }
      for (let s of [-1, 1]) {
        let cx = x + 1.216 * r * cos(a) * s,
          cz = z - 1.216 * r * sin(a) * s;
        record(pole, lit, outer, cx, (y - 13) * .5, cz, .104 * r, y + 13, .104 * r);
        for (let h of [y - .47 * r, y - .13 * r, y]) record(pole, metal, gold, cx, h, cz, .149 * r, .058 * r,
          .149 * r);
        record(spike, metal, gold, cx, y + .886 * r, cz, .111 * r, 1.71 * r, .111 * r);
      }
      let b = new T.TorusGeometry(1, .044, 6, 42, PI);
      record(b, metal, gold, x, y, z, r * 1.227, r * 1.227, r * 1.227, 0, a);
      record(flat, glow, 0xff9361, x, y, z + .354, r * 2.817, r * 2.787, 1, 0, a);
    }
    roseBay(-16.45, 22, -31, 6.057, .19);
    roseBay(-56, 8, -17, 8.65, 1.031);
    roseBay(-29, 10, -26, 7.711, .376);
    roseBay(18, 12, -33, 7.19, -.216);
    const trumpet = new T.CylinderGeometry(1.81, 1, 1, 16);
    for (let i = 0; i < 12; i++) {
      const x = -98 + i * 17.414,
        z = -35.4;
      for (let k of [-1, 0, 1]) {
        record(pole, lit, k ? limestone : inner, x + k * .751, 8, z, .575, 42, .62);
        record(pole, metal, gold, x + k * .74, 7, z + .587, .112, 40, .096);
      }
      for (let h of [-10, 8, 9, 28, 29]) record(trumpet, metal, gold, x, h, z, 1.543, .88, 1.277);
      for (let j = 0; j < 14; j++) {
        const a = j * PI / 14,
          b = (j + 1) * PI / 14;
        rod(x + 8.707 * (1 - cos(a)), 29 + 9.8 * sin(a), z, x + 8.707 * (1 - cos(b)), 29 + 9.8 * sin(b), z,
          .362, gold);
      }
    }
    const vault = surface(60, 20, (u, t) => {
      let a = t * PI * .491;
      return [cos(a) * sin(tau * u), sin(a), cos(a) * cos(tau * u)];
    });
    record(vault, new T.MeshStandardMaterial({
      color: 0x173260,
      side: T.DoubleSide
    }), 0xffffff, -8, 32, -32, 50, 35, 50);
    for (let j = 0; j < 20; j++) {
      let a = j * tau / 20;
      for (let k = 0; k < 10; k++) {
        const u = k * .153,
          v = (k + 1) * .153;
        rod(-8 + 49.86 * cos(u) * sin(a), 32 + 34.83 * sin(u), -32 + 49.86 * cos(u) * cos(a),
          -8 + 49.86 * cos(v) * sin(a), 32 + 34.83 * sin(v), -32 + 49.86 * cos(v) * cos(a), .239, gold);
      }
    }
    for (let i = 0; i < 41; i++) block(-108 + 4 * i, -12.982, -17, .031, .014, 170, gold);
    for (let i = 0; i < 31; i++) block(-24, -12.982, -70 + i * 4, 170, .014, .041, gold);
    for (let i = 0; i < 8; i++) record(circle, rose, 0x995c71, -76 + i * 18, -12.979, -15, 8, 8, 8, -PI / 2);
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
    time.value = t;
    for (const update of updates) update(t);
  };
}
