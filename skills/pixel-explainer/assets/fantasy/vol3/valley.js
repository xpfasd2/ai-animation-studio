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
const fbm = `
uniform sampler2D randomTex;
float N(vec2 uv){return texture2D(randomTex,uv*.00390625).r;}
float fbm(vec2 q){
 mat2 r=mat2(1.63,1.15,-1.15,1.63);
 return N(q)*.454+N(r*q)*.26+N(r*r*q)*.15+N(r*r*r*q)*.084+N(r*r*r*r*q)*.052;
}
`

function shader(g, geo, values, vertexShader, fragmentShader, options = {}) {
  let uniforms = {
    randomTex: {
      value: map
    },
    time: {
      value: 0
    }
  }
  for (let [k, v] of Object.entries(values)) uniforms[k] = {
    value: v
  }
  let o = mesh(g, geo, new T.ShaderMaterial({
    uniforms,
    vertexShader,
    fragmentShader,
    ...options
  }))
  o.castShadow = o.receiveShadow = false
  return o
}
import {
  scenery
} from './scenery.js'
import {
  palette
} from './palette.js'
export function sky(scene, S, tones, sun) {
  const dome = shader(scene, new T.SphereGeometry(421, 32, 24), {
      sun,
      zenith: new T.Color(tones[0]),
      horizon: new T.Color(tones[1]),
      glare: new T.Color(tones[2])
    },
    `varying vec3 ray;void main(){ray=position.xyz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fbm + `
 varying vec3 ray;
 uniform float time;
 uniform vec3 sun,zenith,horizon,glare;
 float stars(vec2 uv){
 vec2 cell=floor(uv),d=fract(uv)-.5;d+=.718*(vec2(N(cell),N(cell+46.))-.5);
 float b=N(cell+83.);return (1.-smoothstep(.0,.046+.143*pow(b,8.),length(d)))*smoothstep(.746,1.,b);}
 float bolt(vec2 p,float off){
 float y=1.-p.y;float x=p.x+.161*p.y-.119*abs(p.y-.41);
 float n=fbm(vec2(23.*off+floor(time*2.3),y*11.2))-.48;
 float gap=abs(x+.14*n);
 float glow=exp(-gap*44.);
 return (3.68*exp(-gap*637.)+.479*glow)*smoothstep(.0,.125,p.y);}
 void main(){
 vec3 d=normalize(ray);
 vec2 p=vec2(atan(d.x,-d.z),asin(d.y));float h=p.y;
 float q=max(0.,dot(sun,d));
 float v=fbm(vec2(p.x*4.,h*8.)+vec2(time*.207,-time*.079));
 float w=fbm(vec2(p.x*9.,h*17.)+v*1.62+vec2(time*.233,0.));
 vec3 air=mix(horizon,zenith,smoothstep(-.174,.574,h+.133*(v-.48)));
 #if MODE==3
 float r=length(p+vec2(.152,-.228));
 vec3 C=mix(vec3(1.072,.019,.236),vec3(.043,.002,.131),smoothstep(-.06,.414,h));
 C+=stars(p*102.)*smoothstep(.04,.37,h);
 vec3 disc=mix(vec3(2.,.006,.246),vec3(2.,1.124,.062),smoothstep(.1,.39,h));
 float stripe=smoothstep(.22,.27,fract(h*46.+time*.041));
 C=mix(C,disc,(1.-smoothstep(.171,.174,r))*max(stripe,step(.223,h)))+exp(-11.*r)*vec3(.65,.045,.239);
 air=C;
 #elif MODE==8
 vec2 u=p+vec2(.092,-.234);
 float r=length(u);
 air=.49*air+vec3(.021,.525,.388)*exp(-6.4*r)+stars(p*112.)*.611;
 air=mix(air,vec3(1.66,1.95,1.364)*(.75+.23*fbm(p*42.)),1.-smoothstep(.126,.129,r));
 air=mix(air,vec3(.021,.146,.175),smoothstep(.519,.742,v*.611+w*.52)*.746);
 #elif MODE==9
 air=air*mix(.19,1.43,v)+vec3(.078,.115,.306)*pow(w,2.);
 float flash=.151+.867*pow(.5+.5*cos(time*4.84),5.);
 for(int i=0;i<6;i++){
 float k=float(i),x=.383*k-1.79;
 vec2 rel=p-vec2(x,0.);
 float a=bolt(rel,k)+.387*bolt(rel*vec2(-1.1,.75)+vec2(.03,-.154),k+.441);
 air+=vec3(.19,.51,1.65)*a*flash;
 }
 #elif MODE==5
 air=mix(vec3(1.09,.827,.49),vec3(.816,.14,.09),smoothstep(-.15,.61,h));
 float cloud=fbm(vec2(4.,19.)*p+time*.064);
 air=mix(air,vec3(1.48,.894,.394),.73*smoothstep(.58,.605,cloud));
 air=mix(air,vec3(1.63,.991,.271),1.-smoothstep(.127,.13,length(p+vec2(.07,-.26))));
 #elif MODE==6
 air=air*.45+vec3(.16,.03,.36)*v+stars(p*107.)*.51;
 float r=length(p-vec2(.021,.263));
 air+=vec3(.706,.012,.261)*exp(-10.*r);
 #elif MODE==4
 air+=vec3(1.,.373,.072)*exp(-5.6*length(p+vec2(.176,-.229)));
 air=mix(air,vec3(2.61,1.561,.47),1.-smoothstep(.149,.152,length(p+vec2(.176,-.229))));
 air+=vec3(.58,.237,.049)*smoothstep(.441,.781,w);
 #else
 air+=vec3(1.,.436,.31)*pow(q,41.);
 float cloud=smoothstep(.414,.812,v*.732+w*.412);
 air=mix(air,mix(vec3(1.34),glare,.221),cloud*.947);
 air+=glare*pow(q,140.)*(1.-cloud);
 #endif
 gl_FragColor=vec4(air,1.);
 }`, {
      side: T.BackSide,
      depthWrite: false,
      defines: {
        MODE: S
      }
    })
  dome.renderOrder = -80
  return (t, cam) => {
    dome.position.copy(cam.position);
    dome.material.uniforms.time.value = t
  }
}
export function land(g, S) {
  const environment = scenery(g, S)
  const r = seed(93231)
  const m = new T.MeshStandardMaterial({
    color: palette(S).light,
    emissive: palette(S).light,
    emissiveIntensity: S === 1 || S === 6 || S === 8 ? 2.26 : .56,
    roughness: .33
  })
  let isLeaf = [1, 5, 7, 8, 10].includes(S)
  let geo = S === 1 ? new T.BoxGeometry(1, .039, 1.43) : isLeaf ? new T.SphereGeometry(1, 8, 5) : new T
    .OctahedronGeometry(1)
  let batch = new T.InstancedMesh(geo, m, 361),
    one = new T.Object3D(),
    parts = []
  g.add(batch)
  for (let i = 0; i < 361; i++) parts.push([-66 + 93 * r(), -8 + r() * 42, -19 + r() * 28, (.018 + .049 *
  r()) * (S === 1 ? 3.24 : 1.)
  ])
  return (t, cam, i) => {
    environment(t, cam, i)
    parts.forEach(([x, y, z, h], i) => {
      one.position.set(x - 1.94 * t + 1.53 * sin(2.13 * t + i), y - .931 * t + .849 * sin(2 * t + i *
        3), z + .675 * cos(.948 * t + i))
      one.scale.set(h, isLeaf ? h * .163 : h * .811, h * 1.81)
      one.rotation.set(i + t * 3.312, 2 * i + t * 1.566, i * 2.79 + t * 2.9)
      one.updateMatrix();
      batch.setMatrixAt(i, one.matrix)
    })
    batch.instanceMatrix.needsUpdate = true
  }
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
  let c = ['', '#ffd78c', '#d7edff', '#ff36d9', '#ffc265', '#ffce77', '#b272ff', '#ffe790', '#85f7d8',
    '#5ebefe', '#ff94b6'
  ][S]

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
  }, (_, i) => vapor(i % 6 === 0 ? '#93a2a9' : c))
  let low = Array.from({
    length: 29
  }, (_, i) => vapor('#c7d6d7'))
  const count = S === 9 ? 1013 : S === 8 ? 415 : 225
  const mul = Array.from({
    length: count
  }, () => [r() - .5, r(), r(), r(), r()])
  const isRain = S === 9
  const geo = new T.BufferGeometry(),
    pos = new T.BufferAttribute(new Float32Array(count * (isRain ? 6 : 3)), 3)
  geo.setAttribute('position', pos)
  const snow = new T.PointsMaterial({
    size: .032,
    color: palette(S).light,
    opacity: .812,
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
      o.material.opacity = .432 * (1 - a) ** 1.317 * s(a * 86)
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
      o.material.opacity = .332 * (1 - k) * s(k * 7)
    })
    let size = j === 1 ? 2.12 : j === 0 ? 16.18 : 55
    snow.size = size * (S === 8 ? .007 : .0037)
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
