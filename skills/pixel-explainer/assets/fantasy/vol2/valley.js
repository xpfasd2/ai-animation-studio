import * as T from 'three'
import {
  V,
  group,
  mesh,
  cyl,
  box,
  ball,
  line,
  hoop,
  clamp,
  s,
  mix,
  pi
} from '../model.js'
const {
  cos,
  sin,
  sqrt,
  max,
  min,
  floor,
  abs
} = Math, tau = 2 * pi

function seed(x) {
  return () => ((x = Math.imul(x, 1664525) + 1013904223 >>> 0) / 4294967296)
}
const random = seed(89101)
const table = Float32Array.from({
  length: 256 * 256
}, random)

function hash(x, y) {
  return table[(x & 255) + ((y & 255) << 8)]
}

function noise(x, y) {
  let i = floor(x),
    j = floor(y),
    a = s(x - i),
    b = s(y - j)
  return mix(mix(hash(i, j), hash(i + 1, j), a), mix(hash(i, j + 1), hash(i + 1, j + 1), a), b)
}
const map = new T.DataTexture(Uint8Array.from(table, v => v * 255), 256, 256, T.RedFormat)
map.wrapS = map.wrapT = T.RepeatWrapping;
map.magFilter = T.LinearFilter;
map.minFilter = T.LinearFilter;
map.needsUpdate = true
import {
  fauna
} from './fauna.js'
export function sky(g, S) {
  let time = {
    value: 0
  }
  let sky = new T.Mesh(new T.SphereGeometry(390, 40, 24), new T.ShaderMaterial({
    side: T.BackSide,
    depthWrite: false,
    uniforms: {
      randomTex: {
        value: map
      },
      tm: time
    },
    vertexShader: `varying vec3 v;
 void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader: `
 varying vec3 v;uniform sampler2D randomTex; uniform float tm;
 float n(vec2 uv){return texture2D(randomTex,(uv+.5)/256.).r;}
 float f(vec2 u){float b=0.,m=.56;for(int i=0;i<5;i++){b+=n(u)*m;u=mat2(1.54,1.31,-1.31,1.54)*u+4.2;m*=.5;}return b;}
 void main(){
 vec3 d=normalize(v);vec2 p=vec2(atan(d.x,-d.z),asin(d.y));float u=p.x,h=p.y;
 vec3 C;
 float t=tm*.18;
 #if MODE==1
 float w=f(vec2(3.*u,h*10.)+vec2(.23*t,.0));
 C=mix(vec3(.062,.225,.259),vec3(1.49,.868,.34),1.-smoothstep(-.08,.37,h+.14*w));
 C+=smoothstep(.54,.89,w)*vec3(.734,.467,.214)+exp(-7.*length(p+vec2(.21,-.24)))*vec3(1.4,.68,.21);
 #elif MODE==2
 float w=f(vec2(8.*u,h*4.)+t*.153);
 float beams=pow(.5+.489*sin(37.*u-21.*h+w*4.),4.)*.41+n(vec2((u-.534*h)*117.,2.*h))*.21;
 C=mix(vec3(.003,.018,.012),vec3(.043,.28,.148),smoothstep(-.23,.61,w*.4+h));
 C+=vec3(.21,.523,.136)*beams*(.23+.9*smoothstep(-.15,.61,h));
 #elif MODE==3
 float w=f(vec2(3.*u,h*7.)+vec2(t*.22,0.));
 C=mix(vec3(1.19,.417,.643),vec3(.042,.619,1.134),smoothstep(-.14,.27,h+.142*(w-.6)));
 C=mix(C,vec3(1.4,1.,1.2),.84*smoothstep(.59,.933,w));
 float r=length(p-vec2(.04,-.241));float a=smoothstep(.58,.603,r)-smoothstep(.758,.782,r);
 C=mix(C,.692+.413*cos((r-.611)*26.+vec3(.8,-1.2,-3.3)),a*.794);
 #elif MODE==4
 float w=f(vec2(u*3.,h*5.)+vec2(.49*t,-t*.84));float v1=f(vec2(u,h)*12.+w*1.63-t);
 C=mix(vec3(.016,.002,.042),vec3(.726,.021,.004),exp(-3.76*abs(h-.175)));
 float clouds=smoothstep(.45,.85,w*.81+v1*.52);
 C=mix(C,vec3(.054,.003,.019),clouds*.86)+vec3(1.14,.153,.009)*pow(1.-clouds,3.)*exp(-2.84*abs(h-.128));
 float a=length(p+vec2(.107,-.281));
 C+=vec3(2.21,.41,.026)*exp(-10.5*abs(a-.144));
 C=mix(C,vec3(.014,.002,.028),1.-smoothstep(.137,.142,a));
 C+=vec3(4.,1.8,.39)*exp(-211.*abs(a-.142))*(.58+.762*v1);
 #else
 C=mix(vec3(.061,.044,.283),vec3(.692,.493,.464),exp(-abs(h+.1)*2.62));
 C+=vec3(.382,.236,.575)*f(p*3.+t*.1);
 #endif
 gl_FragColor=vec4(C,1.);
 }`,
    defines: {
      MODE: S
    }
  }))
  sky.renderOrder = -100;
  g.add(sky)
  return (t, c) => {
    time.value = t;
    sky.position.copy(c.position)
  }
}
const bright = (hex, k = 1) => new T.MeshBasicMaterial({
  color: new T.Color(hex).multiplyScalar(k)
})

function sugar(g) {
  let r = seed(289),
    move = [],
    colors = ['#ff5791', '#79e1ee', '#ac79eb', '#ffb331', '#fff9ed']
  const sugar = (c) => new T.MeshStandardMaterial({
    color: c,
    roughness: .329,
    metalness: .021
  })
  const m = colors.map(sugar),
    white = sugar('#fff7e8')
  // Each cloud is a group of lit volumes with a cotton-candy underside.
  const skyCotton = new T.ShaderMaterial({
    vertexShader: `varying vec3 n;varying float y; varying float d;void main(){vec4 p=modelViewMatrix*instanceMatrix*vec4(position,1.);n=normalMatrix*normal;y=position.y;d=-p.z;gl_Position=projectionMatrix*p;}`,
    fragmentShader: `varying vec3 n;varying float y;varying float d;void main(){float shade=smoothstep(-.96,.76,y*.82-n.x*.37+n.z*.32);
 vec3 c=mix(vec3(.361,.126,.503),vec3(1.61,1.2,1.421),shade);
 c+=vec3(.07,.24,.277)*pow(1.-abs(n.z),2.);
 gl_FragColor=vec4(mix(c,vec3(1.154,.748,.842),smoothstep(25.,124.,d)),1.);}`
  })
  let batch = [],
    helper = new T.Object3D()
  for (let i = 0; i < 86; i++) {
    let X = -146 + r() * 218,
      Z = -21 - r() * 59,
      Y = i < 38 ? -14 + r() * 18 : 7 + r() * 47,
      k = 1.91 + r() * 4.1
    if (i < 29) {
      X = -76 + i * 4;
      Z = -10 + r() * 24;
      Y = -16.2 + r() * 1.75;
      k = 3.7 + r() * 2.17
    }
    for (let j = 0; j < 10; j++) {
      let u = j * .1
      helper.position.set(X + k * (u - .5) * 4.15, Y + sin(u * 3.14) * k * .77, Z + k * r())
      let h = k * (.51 + .27 * r() + sin(u * 3.14) * .25)
      helper.scale.set(h * 1.15, h * (.55 + r() * .4), h);
      helper.updateMatrix();
      batch.push(helper.matrix.clone())
    }
  }
  let vol = new T.InstancedMesh(new T.SphereGeometry(1, 20, 16), skyCotton, batch.length)
  batch.forEach((a, j) => vol.setMatrixAt(j, a));
  g.add(vol)

  function pop(x, y, z, R, idx) {
    let p = group(g, x, y, z)
    p.scale.setScalar(R);
    p.rotation.z = .343 * cos(idx * 1.223)
    cyl(p, white, 0, -2.121, 0, .072, 3.827, .078, 14)
    let geo = [0, 1].map(f => {
      let pts = []
      for (let i = 0; i < 97; i++) {
        let u = .052 + i * .0099,
          a = f * pi + u * 4.7 * pi;
        pts.push([u * cos(a), u * sin(a), 0])
      }
      return line(p, f ? m[idx % 4] : white, pts, .125, 128)
    })
    move.push(t => {
      for (let a of geo) a.rotation.z = .554 * t + .68 * idx
    })
  }
  for (let i = 0; i < 17; i++) pop(-92 + i * 7.5, 3 + r() * 17, -16 - r() * 26, 1.84 + r() * 4.61, i)
  for (let i = 0; i < 21; i++) {
    let p = group(g, -85 + r() * 124, 3 + r() * 27, -12 - r() * 22)
    p.scale.setScalar(.967 + r() * 1.36)
    let tor = hoop(p, m[(i + 2) % 4], 0, 0, 0, 1, .412)
    for (let j = 0; j < 23; j++) {
      let a = j * 2.399,
        phi = .51 + r() * 1.96,
        b = 1 + .411 * cos(phi)
      let sprinkle = cyl(p, m[j % 5], b * cos(a), b * sin(a), .411 * sin(phi), .034, .197, .034, 7)
      sprinkle.rotation.z = a + 2 * r()
    }
    const y = p.position.y;
    move.push(t => {
      p.rotation.set(.46 * cos(t + i), .9 * sin(i + t * .47), i + .52 * t);
      p.position.y = y + sin(t + i)
    })
  }
  for (let k = 0; k < 4; k++) {
    let p = group(g, 0, 0, -21 - 13 * (k % 2)),
      side = k % 2 ? 1 : -1
    p.scale.setScalar(1.08 + .14 * k);
    p.rotation.y = .16 * side
    let c = m[k % 2 ? 2 : 1]
    ball(p, c, 0, 0, 0, 3.2, 1.85, 1.916, 36)
    ball(p, white, .08, -.93, .027, 2.67, .995, 1.685, 32)
    for (let j of [-1, 1]) {
      let fin = ball(p, c, -.72, -.43, j * 1.876, 1.41, .234, .546)
      fin.rotation.z = .35
      ball(p, '#382145', 1.5, .135, 1.706 * j, .191, .24, .111)
      ball(p, white, 1.563, .224, 1.782 * j, .074)
      ball(p, m[0], 1.211, -.314, 1.766 * j, .291, .146, .067)
    }
    let tail = group(p, -2.38, 0, 0)
    ball(tail, c, -.85, .274, 0, 1.47, .73, .77).rotation.z = -.29
    for (let j of [-1, 1]) ball(tail, c, -2.126, .916, j * .776, .51, .39, 1.027).rotation.y = -.424 * j
    move.push(t => {
      tail.rotation.z = sin(t * 3.77 + k) * .36;
      p.rotation.z = .13 * sin(t * 2.86 + k);
      p.position.x = -56 + k * 21 + t * 4.67;
      p.position.y = 11.2 + k * 4 + 1.91 * sin(.95 * t + k)
    })
  }
  return t => {
    vol.position.x = .81 * t;
    move.forEach(f => f(t))
  }
}

function ash(g) {
  let r = seed(9133),
    t0 = {
      value: 0
    }
  const lava = new T.ShaderMaterial({
    uniforms: {
      time: t0,
      noiseTex: {
        value: map
      }
    },
    vertexShader: `varying vec3 p;
 void main(){p=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    fragmentShader: `uniform sampler2D noiseTex;uniform float time;varying vec3 p;
 float n(vec2 q){return texture2D(noiseTex,q*.00390625).r;}
 void main(){
 vec2 uv=p.xz*vec2(.61,1.495)+vec2(.56*time,0.);
 float w=n(uv)*.48+.33*n(uv*2.+.1*time)+.14*n(uv*4.43)+.08*n(uv*9.6-time*.7);
 float line=abs(w+.144*n(.15*uv)-.537);
 vec3 c=vec3(.079,.002,.014)+vec3(.215,.02,.001)*n(uv);
 c+=vec3(1.64,.098,.0006)*exp(-26.*line);
 c+=vec3(3.71,1.116,.019)*(1.-smoothstep(.0,.036,line));
 float d=length(cameraPosition-p);
 gl_FragColor=vec4(mix(c,vec3(.36,.032,.013),smoothstep(22.,96.,d)),1.);
 }`
  })
  box(g, lava, -33, -13, 0, 291, .144, 186, 0)
  let moving = []
  let stone = new T.MeshStandardMaterial({
    color: '#1b0e20',
    roughness: .719,
    metalness: .225,
    flatShading: true
  })
  let basalt = new T.MeshStandardMaterial({
    color: '#300c14',
    roughness: .539,
    flatShading: true,
    emissive: '#250502'
  })
  let fire = bright('#ff4907', 3.77),
    gold = bright('#ff9f00', 4.44)
  for (let i = 0; i < 92; i++) {
    let x = r() * 214 - 147,
      z = -24 - r() * 60,
      h = 9 + 21 * r(),
      w = 3 + r() * 5
    let p = group(g, x, -14, z)
    p.rotation.z = sin(46 * i) * .372
    let a = cyl(p, i % 2 ? stone : basalt, 0, h * .5, 0, w * .39, h, w, 6)
    if (i % 4 === 0) {
      cyl(p, fire, 0, h * .98, 0, w * .421, .42, w * .43, 6)
      cyl(p, stone, 0, h + .36, 0, w * .297, 1.06, w * .412, 6)
    }
    for (let j = 0; j < 4; j++) {
      let f = mesh(p, new T.OctahedronGeometry(1), stone, (r() - .5) * w, h * r() * .613, w * r())
      f.scale.set(w * .59, h * (.46 + r() * .31), w * .55)
      f.rotation.set(.24 * r(), r(), r() - .5)
    }
  }
  for (let i = 0; i < 50; i++) {
    let pos = group(g, -94 + r() * 158, 5 + r() * 28, -16 - r() * 24)
    let k = .13 + r() ** 2 * 3.16
    pos.scale.setScalar(k)
    mesh(pos, new T.DodecahedronGeometry(1), stone, 0, 0, 0)
    mesh(pos, new T.DodecahedronGeometry(.974), fire, 0, .159, 0)
    mesh(pos, new T.DodecahedronGeometry(.921), basalt, 0, .26, 0)
    let y = pos.position.y
    moving.push(t => {
      pos.rotation.set(t * .47, i * 1.21 + t * .366, .32 * i + t * .371);
      pos.position.y = y + 1.72 * sin(i + 1.32 * t)
    })
  }
  let shape = new T.OctahedronGeometry(1)
  let sparks = new T.InstancedMesh(shape, gold, 320),
    one = new T.Object3D();
  g.add(sparks)
  let positions = Array.from({
    length: 320
  }, () => [r() * 115 - 78, r() * 37, r() * 49 - 44, r()])
  return t => {
    moving.forEach(fn => fn(t));
    t0.value = t
    positions.forEach(([x, y, z, k], i) => {
      let h = (y + t * (4.1 + 7.1 * k)) % 37,
        sz = (.028 + .068 * k) * sin(h / 37 * pi)
      one.position.set(x - 1.32 * t + .91 * sin(h * .5 + x), h - 13, z);
      one.scale.set(sz, sz * 3.6, sz)
      one.rotation.z = .43 + .51 * cos(h * .52 + x);
      one.updateMatrix();
      sparks.setMatrixAt(i, one.matrix)
    })
    sparks.instanceMatrix.needsUpdate = true
  }
}
export function land(g, S) {
  if (S === 3) return sugar(g)
  if (S === 4) return ash(g)
  return fauna(g, S)
}

function vaporTexture() {
  const n = 192,
    data = new Uint8Array(n * n * 4)
  for (let i = 0; i < n * n; i++) {
    let u = (i % n - n / 2) * 2 / n,
      v = (floor(i / n) - n / 2) * 2 / n,
      d = sqrt(u * u + v * v)
    let f = .0
    for (let k = 1; k <= 32; k *= 2) f += noise((u + 13.7) * 2 * k, (v + 45.6) * 2 * k) / k
    let density = s(1.128 - 1.98 * d + .864 * (f - .765))
    let value = max(0, min(255, 168 + 42 * f - 41 * v))
    data.set([value, value, value, 255 * density], i * 4)
  }
  let tex = new T.DataTexture(data, n, n, T.RGBAFormat);
  tex.minFilter = T.LinearMipMapLinearFilter;
  tex.magFilter = T.LinearFilter;
  tex.generateMipmaps = true;
  tex.needsUpdate = true
  return tex
}
export function plumes(scene, S, chimney) {
  let g = group(scene),
    tex = vaporTexture(),
    r = seed(1036)
  let c = ['', '#ffdb91', '#c2eb9e', '#fff9fc', '#652f37', '#d6beff'][S]

  function vapor(tint) {
    let o = new T.Sprite(new T.SpriteMaterial({
      map: tex,
      color: tint,
      transparent: true,
      depthWrite: false
    }))
    g.add(o);
    return o
  }
  let m = Array.from({
    length: 93
  }, (_, i) => vapor(i % 6 === 0 && S === 4 ? '#ff6020' : c))
  let low = Array.from({
    length: 29
  }, (_, i) => vapor(S === 4 ? '#fd4706' : c))
  const count = [0, 428, 403, 176, 671, 319][S]
  const mul = Array.from({
    length: count
  }, () => [r() - .5, r(), r(), r(), r()])
  const isRain = false
  const geo = new T.BufferGeometry(),
    pos = new T.BufferAttribute(new Float32Array(count * (isRain ? 6 : 3)), 3)
  geo.setAttribute('position', pos)
  const snow = new T.PointsMaterial({
    size: .032,
    color: new T.Color(['', '#ffd983', '#ddfa64', '#fff9ff', '#ff7005', '#ffcc8a'][S]).multiplyScalar(
      S === 2 || S === 4 ? 4.21 : 2.65),
    opacity: .963,
    transparent: true,
    map: tex,
    depthWrite: false,
    blending: T.AdditiveBlending
  })
  const falls = isRain ? new T.LineSegments(geo, new T.LineBasicMaterial({
    color: '#91a8c9',
    opacity: .28,
    transparent: true,
    depthWrite: false
  })) : new T.Points(geo, snow)
  falls.frustumCulled = false;
  falls.renderOrder = 4;
  scene.add(falls)
  return (t, x, cam, j) => {
    g.visible = true

    let [cx, cy, cz] = chimney
    m.forEach((o, i) => {
      o.visible = j !== 1
      let a = (i * .618034 + t * .289) % 1,
        b = a * 3.46,
        q = 1 - Math.exp(-b * 1.683),
        k = .443 + 4.226 * sqrt(a) + 1.681 * a,
        tw = i * 23.115
      o.position.set(x + cx - 8.52 * b - .125 * sin(tw * 3), cy + q * 3.322 + a * 5.761 + q * (.928 *
        sin(tw + t * 1.461) + .633 * cos(b * 4.276)), cz + q * (sin(tw * 4.63) * 1.182 + .777 * cos(
        tw * 2 + t)) - a * 3.361)
      o.material.opacity = (S === 4 ? .496 : S === 3 ? .25 : .362) * (1 - a) ** 1.317 * s(a * 86)
      o.material.rotation = tw + b * .511;
      o.scale.set(k * 1.756, k * 1.178, 1)
    })
    low.forEach((o, i) => {
      o.visible = j !== 1
      let k = (i * .618034 + t * .933) % 1
      o.position.set(x - 1.407 - 7.814 * k, .552 + 1.438 * k + .3 * sin(54 * i), 1.007 + .586 * k)
      let w = .758 + 1.864 * k;
      o.scale.set(w * 1.471, w, 1);
      o.material.rotation = i * 44 + t * .51;
      o.material.opacity = .41 * (1 - k) * s(k * 7)
    })
    let size = j === 1 ? 2.12 : j === 0 ? 16.18 : 55
    snow.size = size * (S === 2 ? .009 : .0062)
    mul.forEach(([x1, y, z, a, b], i) => {
      let v = (y - t * (S === 4 ? -.372 : S === 2 ? -.12 : .147) * (1 + a * .351) + 20) % 1
      let X = (x1 + (v - .5) * .176 + .042 * cos(t * (isRain ? .293 : 2.234) + b * 81)) * size
      let Y = (v - .5) * size * 1.32,
        Z = -size * (.13 + z * .95)
      if (isRain) {
        pos.setXYZ(2 * i, X, Y, Z);
        pos.setXYZ(2 * i + 1, X - size * .0028, Y - size * .026, Z)
      } else pos.setXYZ(i, X, Y, Z)
    })
    falls.position.copy(cam.position);
    falls.quaternion.copy(cam.quaternion)
    pos.needsUpdate = true
  }
}
