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
  let sky = new T.Mesh(new T.SphereGeometry(395, 32, 24), new T.ShaderMaterial({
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
 varying vec3 v;
 uniform sampler2D randomTex; uniform float tm;
 float n(vec2 uv){return texture2D(randomTex,(uv+.5)/256.).r;}
 float f(vec2 u){float b=0.,m=.56;for(int i=0;i<5;i++){b+=n(u)*m;u=mat2(1.54,1.31,-1.31,1.54)*u+4.2;m*=.5;}return b;}
 float galaxy(vec2 uv){
 vec2 cell=floor(uv),d=fract(uv)-.5;d+=.72*(vec2(n(cell),n(cell+46.))-.5);
 float b=n(cell+83.);return (1.-smoothstep(.0,.046+.104*pow(b,8.),length(d)))*smoothstep(.72,1.,b);}
 void main(){
 vec3 d=normalize(v);vec2 p=vec2(atan(d.x,-d.z),asin(d.y));float u=p.x,h=p.y;
 vec3 C;
 #if MODE==1
 vec2 q=vec2(u,h)*3.2+vec2(.052*tm,-.031*tm);
 float r=f(q*1.3),v1=f(q*2.+r*4.3);
 float fil=exp(-2.8*abs(sin(u*2.+1.)*.66+h*2.43-.33+r*2.7-1.43));
 C=mix(vec3(.006,.004,.061),vec3(.153,.017,.479),r*r);
 C+=vec3(1.32,.09,.52)*fil*pow(v1,2.)+vec3(.008,.28,1.7)*smoothstep(.42,.91,r)*(.45+fil);
 C+=vec3(1.8,1.56,1.15)*(galaxy(p*79.)*.9+galaxy(p*234.)*.49+galaxy(p*40.)*.44);
 #elif MODE==2
 float cloud=f(vec2(u*5.,h*26.)+tm*.08);
 C=vec3(.71+.61*cloud);
 for(int i=0;i<3;i++){
 float t=float(i),a=h-.046*t-.047*tm*.0;
 float top=(f(vec2(u*6.+t*54.,t))-.386)*(.6+t*.12)+.017;
 float ink=smoothstep(-.002,.0024,top-a)*smoothstep(-.165,.152,a-top+.074)*(.31-.068*t);
 C*=1.-ink*(.53+f(p*vec2(55.,13.)+t));
 }
 float distanceSun=length(vec2(u+.056,h-.232));
 C=mix(C,vec3(.9,.022,.007),1.-smoothstep(.102,.103,distanceSun));
 #elif MODE==3
 float a=.26+.134*sin(u*5.+tm*.86)+.092*sin(8.*u-tm*.71)+f(vec2(u*5.+tm*.19,1.))*.35;
 float z=h-a;
 float ribbon=exp(-abs(z)*9.)*(.45+.86*n(vec2(u*123.+tm*4.,h*2.)));
 C=mix(vec3(.161,.023,.418),vec3(.004,.008,.079),smoothstep(-.08,.53,h));
 C+=mix(vec3(.127,2.9,1.73),vec3(1.23,.024,2.67),.5+.48*cos(10.*u+tm*.416))*ribbon;
 C+=vec3(.129,.41,.572)*exp(-10.*abs(h))*f(p*7.)+galaxy(p*117.)*1.2;
 #elif MODE==4
 float wave=f(vec2(u*11.+tm*.17,h*1.6+tm*.4));
 float ray=pow(.5+.42*cos(u*26.-h*3.+wave*5.+tm*.6),4.)+.24*n(vec2(u*69.+tm,h*3.));
 C=mix(vec3(.003,.011,.076),vec3(.001,.23,.511),smoothstep(-.39,.52,h));
 C+=vec3(.057,.435,.681)*ray*smoothstep(-.3,.66,h)+vec3(.23,.73,1.)*smoothstep(.282,1.,h+f(p*10.+tm*.27)*.23);
 #else
 C=mix(vec3(1.46,.605,.413),vec3(.984,.12,.387),smoothstep(-.1,.53,h));
 C=mix(C,vec3(1.6,1.1,.168),1.-smoothstep(.225,.227,length(vec2(u-.09,h-.24))));
 #endif
 gl_FragColor=vec4(C,1.);
 }`,
    defines: {
      MODE: S
    }
  }))
  sky.renderOrder = -70;
  g.add(sky)
  return (t, c) => {
    time.value = t;
    sky.position.copy(c.position)
  }
}
const bright = (hex, k = 1) => new T.MeshBasicMaterial({
  color: new T.Color(hex).multiplyScalar(k)
})

function jewels(g, S) {
  const r = seed(311),
    p = group(g),
    mov = []

  function gem(x, y, z, w, h, tilt, sw) {
    let geo = new T.OctahedronGeometry(1),
      c = []
    for (let k = 0; k < 8; k++) {
      let m = new T.Color(['#6c2ab9', '#4ddbf6', '#fb83ec', '#e0fcff', '#398dec', '#d948c7', '#0dffc1',
        '#ad83ff'
      ][(k + sw) % 8])
      for (let j = 0; j < 3; j++) c.push(...m.clone().multiplyScalar(j === 1 ? 1.48 : .71).toArray())
    }
    geo.setAttribute('color', new T.Float32BufferAttribute(c, 3))
    let a = mesh(p, geo, new T.MeshStandardMaterial({
      vertexColors: true,
      roughness: .135,
      metalness: .47,
      envMapIntensity: 1.86,
      flatShading: true
    }), x, y, z)
    a.scale.set(w, h, w);
    a.rotation.set(.075, sw, tilt)
    if (w > 1.46) {
      let cage = new T.LineSegments(new T.EdgesGeometry(geo), new T.LineBasicMaterial({
        color: new T.Color('#a5fff4').multiplyScalar(2.5)
      }));
      a.add(cage)
    }
    a.castShadow = false;
    return a
  }
  for (let i = 0; i < 94; i++) {
    let w = 1.02 + r() * 4.42,
      x = -132 + 200 * r(),
      z = -23 - 49 * r(),
      h = 12 + r() * 23
    let a = gem(x, -12, z, w, h, r() * .89 - .445, i % 8)
  }
  for (let i = 0; i < 64; i++) {
    let w = .48 + r() * 1.46,
      a = gem(-128 + 199 * r(), 5 + 35 * r(), -22 - 28 * r(), w, w * (1.1 + 1.21 * r()), r() * .9 - .45, i %
        8);
    mov.push([a, a.position.y, i])
  }
  for (let i = 0; i < 19; i++) {
    let w = .267 + r(),
      a = gem(-51 + i * 4, 4.57 + 11 * r(), -13 - 1.5 * r(), w, w * 2.12, i * .23, i % 8);
    mov.push([a, a.position.y, i])
  }
  let pool = new T.ShaderMaterial({
    uniforms: {
      clock: {
        value: 0
      }
    },
    vertexShader: `
 varying vec3 p;
 void main(){p=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    fragmentShader: `varying vec3 p;uniform float clock;
 void main(){
 vec2 u=p.xz+.145*vec2(sin(p.z*2.83+clock*2.072),sin(p.x*.752-clock*1.88));
 float a=abs(fract((u.x+.424*u.y)*.091)-.5);
 float b=abs(fract((u.x-.424*u.y)*.091)-.5);
 float z=pow(.5+.5*cos(p.x*.461+.144*sin(p.z*3.+clock)),6.);
 vec3 c=vec3(.03,.011,.164)+vec3(.078,.017,.373)*z+vec3(.012,.32,.44)*(1.-smoothstep(-22.,-1.,p.z));
 c+=(vec3(.24,.71,1.34)*exp(-137.*min(a,b))+.04*exp(-37.*min(a,b)))*(.35+z);
 gl_FragColor=vec4(c,1.);}`
  })
  let floor = box(g, pool, 0, -13, 0, 342, .1, 321, 0)
  mov.push([floor, -13, -1])
  return t => mov.forEach(([a, y, i]) => {
    if (i === -1) {
      pool.uniforms.clock.value = t;
      return
    }
    a.rotation.y = i + t * .794;
    a.position.y = y + sin(t * 1.6 + i) * 1.55
  })
}

function orbit(g) {
  let r = seed(934),
    planets = []
  let bloom = bright('#ffcb58', 2.53)

  function planet(x, y, z, R, tint, tint2, o) {
    let p = group(g, x, y, z)
    let mat = new T.ShaderMaterial({
      uniforms: {
        tint: {
          value: new T.Color(tint)
        },
        tint2: {
          value: new T.Color(tint2)
        }
      },
      vertexShader: `varying vec3 v;varying vec3 n;void main(){n=normalMatrix*normal;v=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader: `varying vec3 n;varying vec3 v;uniform vec3 tint,tint2;
 void main(){float t=v.y+.027*sin(v.x*4.+v.z*5.+v.y*21.)+.019*sin(v.x*12.+v.y*24.);
 float stripe=.48+.26*sin(t*17.)+.13*cos(t*68.)+.037*sin(t*235.);
 float light=dot(normalize(n),normalize(vec3(-.55,1.,.4)))*.68+.51;
 vec3 C=mix(tint,tint2,stripe)*max(.07,light)+pow(1.-abs(normalize(n).z),2.8)*vec3(.37,.39,1.9);gl_FragColor=vec4(C,1.);}`
    })
    const body = ball(p, mat, 0, 0, 0, R, R, R, 64);
    body.castShadow = false
    p.rotation.z = o;
    p.rotation.x = .32
    for (let j = 0; j < 5; j++) {
      let m = mesh(p, new T.RingGeometry((1.19 + j * .126) * R, (1.205 + j * .126 + (j === 1 ? .086 : 0)) * R,
        128), j === 1 ? bloom : bright(j % 2 ? '#ff66e5' : '#e1aeff', 1.51))
      m.rotation.x = pi / 2;
      m.material.side = T.DoubleSide;
      m.castShadow = false
    }
    planets.push([p, body, o])
  }
  planet(-5.35, 22.3, -54, 8.97, '#3911c7', '#ff975e', -.35)
  planet(-62, 18, -26, 8.4, '#0065fa', '#21fffd', .42)
  planet(19, 9, -35, 4.1, '#ff208f', '#ffd032', -.67)
  planet(-30, 6, -40, 5.41, '#a338fc', '#fc2b76', .26)
  for (let j = 0; j < 8; j++) {
    let a = hoop(g, j % 2 ? bright('#b978ff', 1.55) : bloom, -14, 5, -31, 26 + 7 * j, .026 + j * .007, true)
    a.rotation.z = cos(j) * .85;
    a.rotation.x += .414 * sin(j)
    a.castShadow = false
  }
  for (let j = 0; j < 56; j++) {
    let pos = group(g, -110 + 160 * r(), -22 + 66 * r(), -16 - r() * 55)
    let k = r() ** 3 * 1.31 + .093
    for (let i = 0; i < 2; i++) {
      let a = mesh(pos, new T.OctahedronGeometry(1), bloom);
      a.scale.set(k * .09, k * (1 - .31 * i), k * .126);
      a.rotation.z = i * pi / 2;
      a.castShadow = false
    }
  }
  return t => planets.forEach(([p, b, o]) => {
    b.rotation.y = t * .232;
    p.rotation.x = .28 + .18 * sin(t + o * 4)
  })
}

function inkMountains(g) {
  const r = seed(432),
    black = bright('#171820'),
    red = bright('#dd1209'),
    birds = [],
    float = []
  for (let j = 0; j < 3; j++) {
    let geo = new T.PlaneGeometry(345, 1, 840, 18),
      pts = geo.attributes.position,
      colors = []
    let z = -22 - j * 22
    for (let i = 0; i < pts.count; i++) {
      let x = pts.getX(i) - 37,
        k = pts.getY(i) + .5
      let h = -11 + j * 4.1 + noise(.052 * x, 12 + j * 5) * 17 + 3 * noise(.319 * x, 3 * j) + noise(1.89 * x,
        86) * 1.7
      h += 5.3 * cos(x * .123 + 4 * j)
      let y = -24 + k * (h + 24)
      let v = .66 - .59 * s((k - .56) * 2.16) + .075 * j + noise(x * .76, k * 6) * .14 + .17 * (.7 - noise(x *
        3.4, k * 2.5))
      pts.setXYZ(i, x + (1 - k) * cos(x * .07) * 17, y, z + noise(x * .018, k) * 5.37)
      colors.push(v, v, v)
    }
    geo.setAttribute('color', new T.Float32BufferAttribute(colors, 3))
    let m = mesh(g, geo, new T.MeshBasicMaterial({
      vertexColors: true,
      side: T.DoubleSide
    }));
    m.castShadow = false
  }
  let cloud = box(g, bright('#deddda'), 0, -12, 0, 456, .08, 269, 0)
  // Flocks of folding paper cranes.
  for (let j = 0; j < 25; j++) {
    let p = group(g, -93 + r() * 130, 4 + r() * 24, -12 - r() * 9)
    let wings = []
    let k = .48 + r() * 1.57
    for (let sign of [-1, 1]) {
      let q = group(p),
        geo = new T.BufferGeometry()
      geo.setAttribute('position', new T.Float32BufferAttribute([0, 0, -.16, 1.12, .21, 0, .36, 0, .34, 0, 0,
        .16, 0, 0, -.16, .36, 0, .34
      ], 3))
      black.side = red.side = T.DoubleSide;
      mesh(q, geo, j % 6 === 1 ? red : black);
      wings.push(q)
      q.scale.x = sign
    }
    p.scale.setScalar(k);
    p.rotation.y = .62 * r() - .33;
    birds.push([p, p.position.clone(), wings])
  }
  for (let j = 0; j < 4; j++) {
    let R = j === 0 ? 2.2 : 1.3,
      q = group(g, [-19, -38, 4, -7][j], [-12, -10, -12, -11][j], -5 - j)
    q.scale.setScalar(R);
    q.rotation.z = .17 * cos(j * 4)
    line(q, black, [
      [0, -2, 0],
      [.08, .52, .3],
      [.53, 3, .3],
      [-.21, 5, .6],
      [.25, 6, .25]
    ], .144)
    for (let i = 0; i < 10; i++) {
      let a = 2.39996 * i,
        y = 6 - i * .457,
        x = (1.3 + r() * 1.54) * cos(a),
        z = sin(a) * 1.53
      line(q, black, [
        [0, y - 1, 0],
        [.55 * x, y - .36, z * .7],
        [x, y, z]
      ], .048)
      for (let b = 0; b < 11; b++) ball(q, black, x + r() * 1.73 - .86, y + .52 * r(), z + r() - .5, .186 +
      r() * .42, .062 + r() * .19, .51, 8)
    }
  }
  for (let i = 0; i < 143; i++) {
    let p = mesh(g, new T.OctahedronGeometry(.247), red),
      x = -59 + r() * 86,
      y = -9 + 41 * r(),
      z = -14 + r() * 18
    p.scale.set(.68, .24, 1.6);
    float.push([p, x, y, z])
  }
  return t => {
    birds.forEach(([p, v, b], i) => {
      p.position.set(v.x + 4 * t, v.y + 1.04 * sin(i + t * 2.2), v.z + 1.15 * t)
      b[0].rotation.z = -.27 - .72 * sin(i + t * 4.91);
      b[1].rotation.z = -b[0].rotation.z
    })
    float.forEach(([p, x, y, z], i) => {
      p.position.set(x + sin(i + t * 2) * 2 - 3 * t, y - t * 1.64 + sin(t * 3 + i), z + cos(i + t));
      p.rotation.set(i + t * 4, 2 * i + t * 2, 1.43 * i + t)
    })
  }
}
export function land(g, S) {
  if (S === 1) return orbit(g)
  if (S === 2) return inkMountains(g)
  if (S === 3) return jewels(g, S)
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
  let c = ['', '#d888ff', '#171115', '#5af2ff', '#1cffe5', '#fee26e'][S]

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
  }, (_, i) => vapor(i % 6 === 0 && S !== 2 ? '#fefdda' : c))
  let low = Array.from({
    length: 29
  }, (_, i) => vapor(S === 2 ? '#544f46' : c))
  let mist = Array.from({
    length: 0
  }, () => {
    let o = vapor(S === 2 ? '#537797' : S === 4 ? '#f9b573' : '#e2e6eb')
    o.position.set(-149 + 221 * r(), r() * 14 - 9, -28 - r() * 44);
    let h = 8 + 24 * r()
    o.scale.set(h * 2.73, h * .529, 1);
    o.material.opacity = .19;
    o.material.rotation = (r() - .5) * .391;
    o.renderOrder = -9;
    return o
  })
  const count = S === 1 ? 863 : S === 2 ? 157 : S === 3 ? 526 : S === 4 ? 223 : 85
  const mul = Array.from({
    length: count
  }, () => [r() - .5, r(), r(), r(), r()])
  const isRain = false
  const geo = new T.BufferGeometry(),
    pos = new T.BufferAttribute(new Float32Array(count * (isRain ? 6 : 3)), 3)
  geo.setAttribute('position', pos)
  const snow = new T.PointsMaterial({
    size: .032,
    color: new T.Color(['', '#ffe293', '#e71312', '#fff9ff', '#6cfef8', '#fdebca'][S]).multiplyScalar(
      S === 2 ? .85 : 2.88),
    opacity: .963,
    transparent: true,
    map: tex,
    depthWrite: false,
    blending: S === 2 ? T.NormalBlending : T.AdditiveBlending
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
    mist.forEach((o, i) => o.position.x += 0)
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
      o.material.opacity = (S === 4 ? .19 : .51) * (1 - a) ** 1.317 * s(a * 86)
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
      o.material.opacity = .599 * (1 - k) * s(k * 7)
    })
    let size = j === 1 ? 2.12 : j === 0 ? 16.18 : 55
    snow.size = size * (S === 2 ? .011 : .0053)
    mul.forEach(([x1, y, z, a, b], i) => {
      let v = (y - t * (isRain ? 1.421 : S === 3 ? .341 : .12) * (1 + a * .351) + 20) % 1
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
