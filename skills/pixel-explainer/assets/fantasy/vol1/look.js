import {dispatch} from './voyage.js'
import * as T from 'three'
import {
  V,
  s,
  mix,
  group,
  clamp,
  pi
} from '../model.js'
import {
  locomotive
} from './loco.js'
import {
  viaduct
} from './bridge.js'
import {
  balloon
} from './balloon.js'
import {
  pilot
} from './pilot.js'
import {
  land,
  sky,
  plumes
} from './valley.js'
const args = new URLSearchParams(location.search)
const W = +args.get('w') || 540,
  H = W * 16 / 9,
  S = +args.get('style') || 1,
  pick = (...a) => a[S - 1]
const renderer = new T.WebGLRenderer({
  preserveDrawingBuffer: true,
  powerPreference: 'high-performance'
})
renderer.setSize(W, H, false)
renderer.shadowMap.enabled = true
renderer.shadowMap.type = T.PCFSoftShadowMap
const out = renderer.domElement;
document.body.appendChild(out)
const scene = new T.Scene(),
  cam = new T.PerspectiveCamera(42, 9 / 16, .1, 650)
const skyTone = pick(['#180e68', '#6c62d6', '#cca6ff'], ['#f8f3dc', '#fffdf1', '#ffeae1'], ['#2254a9',
  '#5ff4f2', '#faacff'
], ['#4ebfe4', '#073361', '#38fcf7'], ['#f8879c', '#ffeac0', '#ffda60'])
const fogColor = pick('#311985', '#e7e3d7', '#5d5fbd', '#064878', '#fd9b99')
scene.fog = new T.FogExp2(fogColor, .008)
const sun = V(...pick([-.425, .147, -.838], [-.233, .211, -.892], [-.267, .196, -.932], [-.302, .152, -.896],
  [-.517, .672, -.45])).normalize()

function environment() {
  const map = new Float32Array(512 * 256 * 4)
  const high = new T.Color(skyTone[0]),
    low = new T.Color(skyTone[1]),
    base = new T.Color(pick('#544035', '#192235', '#b3c4d6', '#582f26', '#a57653')),
    tint = new T.Color(skyTone[2])
  for (let y = 0; y < 256; y++)
    for (let x = 0; x < 512; x++) {
      let u = (x / 512 - .5) * pi * 2,
        v = (y / 256 - .5) * pi
      const normal = V(Math.cos(u) * Math.cos(v), Math.sin(v), Math.sin(u) * Math.cos(v)),
        q = Math.max(0, normal.dot(sun))
      let c = low.clone().lerp(high, clamp(normal.y * 1.8)).lerp(base, s((.04 - normal.y) / .17))
        .multiplyScalar(1.32)

      c.add(tint.clone().multiplyScalar(q ** 31 * 2.7 + q ** 654 * 19))
      if (y > 130 && y < 163 && (x % 190 > 53 && x % 190 < 93)) c.multiplyScalar(2.3)
      let i = (y * 512 + x) * 4
      map[i] = c.r;
      map[i + 1] = c.g;
      map[i + 2] = c.b;
      map[i + 3] = 1
    }
  let tx = new T.DataTexture(map, 512, 256, T.RGBAFormat, T.FloatType)
  tx.mapping = T.EquirectangularReflectionMapping;
  tx.needsUpdate = true
  let pm = new T.PMREMGenerator(renderer);
  scene.environment = pm.fromEquirectangular(tx).texture
  scene.environmentIntensity = pick(.56, .43, .56, .49, .63)
  tx.dispose();
  pm.dispose()
}
environment()

function dir(c, i, x, y, z) {
  let m = new T.DirectionalLight(c, i);
  m.position.set(x, y, z);
  scene.add(m, m.target);
  return m
}
const main = dir(pick('#d4c7ff', '#ffeae1', '#d7feff', '#67dfec', '#fff1e6'), pick(2.81, 2.95, 2.61, 2.45,
  3.54), -1, 2, 1)
main.castShadow = true;
main.shadow.mapSize.set(2048, 2048);
main.shadow.bias = -.00019
const rim = dir(pick('#ffab49', '#fff3e7', '#ff61df', '#09ffff', '#ff8b75'), pick(6.88, 3.31, 5.23, 6.22,
  2.72), -.67, .61, -.96)
const fill = dir(pick('#60aeff', '#ffdccc', '#a388ff', '#cb87ff', '#ffbebb'), pick(1.342, .472, 1.03, 1.35,
  .889), 1, .47, .27)
scene.add(new T.HemisphereLight(pick('#f5faff', '#89bce4', '#ffffff', '#ffe1c3', '#f5ede5'), pick('#826457',
  '#3e4264', '#cadeee', '#8d5a48', '#998366'), pick(.864, .65, 1.03, .92, 1.002)))
const terrain = group(scene),
  bridge = group(scene),
  train = group(scene),
  air = group(scene),
  envelope = group(air)
const skyTick = sky(scene, S, skyTone, sun)
const landscape = land(terrain, S)
const path = viaduct(bridge, S, train)
const engine = locomotive(train, S)
const aerostat = balloon(envelope, S)
const person = pilot(air, S)
let steam = plumes(scene, S, engine.chimney)
const soft = new T.PointLight(pick('#fa9c66', '#fffffe', '#dd55ff', '#ff4cc8', '#ff9944'), .01, .92)
soft.position.set(-.48, 1.49, .809);
air.add(soft)
const action = dispatch(39 + S, scene, train, air, rim, fill, soft)
let track

function camera(x, y, z, width, yaw, pitch, fov, roll = 0) {
  const [slide,rise,sweep,zoom,bank] = track
  x += slide
  y += rise
  yaw += sweep
  width *= zoom
  roll += bank
  cam.fov = fov
  const dist = width / (2 * cam.aspect * Math.tan(fov * pi / 360)),
    d = Math.cos(pitch) * dist
  cam.position.set(x + d * Math.sin(yaw), y + dist * Math.sin(pitch), z + d * Math.cos(yaw))
  cam.lookAt(x, y, z);
  cam.rotateZ(roll);
  cam.updateProjectionMatrix()
}
const rt = [0, 1].map(() => new T.WebGLRenderTarget(W, H, {
  type: T.HalfFloatType,
  samples: 2,
  depthTexture: new T.DepthTexture(W, H),
  generateMipmaps: true,
  minFilter: T.LinearMipmapLinearFilter
}))
const fx = new T.Scene(),
  ortho = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1)
const uniforms = {
  a: {
    value: rt[0].texture
  },
  b: {
    value: rt[1].texture
  },
  depth: {
    value: rt[0].depthTexture
  },
  blend: {
    value: 0
  },
  tick: {
    value: 0
  },
  clip: {
    value: new T.Vector2()
  },
  exp: {
    value: pick(1.092, 1.175, .894, 1.014, 1.118)
  },
  mood: {
    value: S
  }
}
fx.add(new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({
  uniforms,
  depthTest: false,
  depthWrite: false,
  vertexShader: 'varying vec2 q;void main(){q=uv;gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader: `
varying vec2 q;
uniform sampler2D a,b,depth;
uniform vec2 clip;
uniform float blend,tick,exp,mood;
float at(vec2 p){return clip.x/(1.-texture2D(depth,p).r*(1.-clip.x/clip.y));}
float hash(vec2 p){vec3 h=fract(p.xyx*.1031);h+=dot(h,h.yzx+33.33);return fract((h.x+h.y)*h.z);}
vec3 grade(vec3 c){
 c=max(vec3(0.),c*exp);
 // filmic shoulder
 return clamp((c*(1.938*c+.067))/(c*(1.86*c+.76)+.181),0.,1.);
}
void main(){
 vec2 dir=vec2(.934,.355);
 float z=at(q),ao=0.;
 for(int i=0;i<10;i++){
 vec2 d=dir*vec2(1.,.5625)*(.002+.0014*float(i));
 float x=(z-at(q+d))/z,y=(z-at(q-d))/z;
 ao+=clamp((x+y)*87.-.086,0.,1.)*(1.-smoothstep(.033,.117,max(abs(x),abs(y))));
 dir=mat2(-.765,.644,-.644,-.765)*dir;
 }
 vec3 c=texture2D(a,q).rgb;
 vec3 lo=textureLod(a,q,1.3).rgb;
 c+=.123*(c-lo);
 c*=1.-.054*ao;
 vec3 glow=textureLod(a,q,4.3).rgb*.62+textureLod(a,q,6.5).rgb*.38;
 c+=max(vec3(0.),glow-(mood==2.||mood==5.?.745:.262))*(mood==2.||mood==5.?.106:(mood==3.?.157:.35));
 if(blend>0.)c=mix(c,texture2D(b,q).rgb,blend);
 vec2 d=2.*q-1.;
 c*=1.-.315*smoothstep(.17,1.96,dot(d,d));
 c=grade(c);
 float l=dot(vec3(.2126,.7152,.0722),c);
 vec3 shade=mix(vec3(.71,.85,1.1),vec3(1.08,1.,.927),smoothstep(.09,.706,l));
 if(mood==2.){
 float ink=clamp(smoothstep(.0,.95,l)*1.05,.0,1.);
 float red=smoothstep(.095,.36,c.r-max(c.g,c.b));
 float grain=hash(gl_FragCoord.xy*.27)*.65+hash(floor(gl_FragCoord.xy*.433))*.35;
 c=mix(mix(vec3(.009,.01,.018),vec3(1.,.943,.788),ink),vec3(.914,.009,.011)*(.34+c.r),red);
 c*=.918+.15*grain;
 }
 else if(mood==3.) c=mix(vec3(l),c,1.123)*vec3(1.,1.004,1.043);
 else if(mood==4.) c=mix(vec3(l),c,1.19)*vec3(.996,1.03,1.06);
 else if(mood==5.) c=mix(vec3(l),c,1.145);
 else c=mix(vec3(l),c,1.18);
 c+=vec3((hash(gl_FragCoord.xy+tick)-.5)*.016*sqrt(max(.01,l)));
 gl_FragColor=vec4(max(vec3(0.),c),1.);
 #include <colorspace_fragment>
}`
})))

function view(t, i, j) {
  const x = (t - 3.74) * 9
  train.position.x = x
  engine.tick(t, x)
  path(t, x)
  air.position.set(-5.91 + .832 * (t - 3), 9.11 + .622 * Math.sin(t * 1.082), -9.678 + .564 * t)
  air.rotation.y = 0
  air.rotation.z = .038 * Math.cos(t * 1.218)
  if (typeof aerostat === 'function') aerostat(t)
  person(t)
  const f = air.position
  const u = clamp((t - [0, 1.634, 3.201][i]) / [1.634, 1.567, 1.799][i])
  const k = .27 * u + .73 * s(u)
  track = action.motion(t,i,u,k)
  let c = V(),
    radius
  if (i === 0) {
    cam.near = .28;
    cam.far = 522
    camera(x - 1.977, 1.458 + .334 * k, .042, 10.681 - 4.726 * k, 1.155 - .797 * k, .055 - .183 * k, 37.61, (
      S === 2 ? .018 : .092) * Math.sin(t * 2.4))
    c.set(x - 1.66, 2, 0);
    radius = 10.71
  } else if (i === 1) {
    cam.near = .023;
    cam.far = 488
    camera(f.x + .068, f.y + 1.619, f.z + .459, 1.169 - .389 * k, -.58 + .805 * k, -.037 - .107 * k, 36,
      .013 * cos(t * 4))
    c.copy(f).add(V(.091, 1.534, .31));
    radius = 1.371
  } else {
    cam.near = .51;
    cam.far = 630
    camera(f.x + 1.652 + 1.976 * k, 15.386 - 8.331 * k, f.z + 2.75, 15.184 + 16.533 * (1 - (1 - u) ** 2), -
      .316 + .776 * k, .096 - .054 * k, 39, S === 2 ? 0 : .112 * cos(t * 1.51))
    c.set(x - 5, 0, 0);
    radius = 31
  }
  soft.intensity = i === 1 ? pick(.26, .092, .181, .31, .097) : .016
  scene.fog.density = pick(.0048, .0072, .0057, .0082, .0063) * (i === 2 ? .764 : 1)
  action.light(t,i,u)
  main.target.position.copy(c)
  let vec = V(...(i === 1 ? [-.682, .572, .73] : [-.682, .678, .57])).normalize().multiplyScalar(radius * 2.1)
  main.position.copy(c).add(vec)
  main.shadow.normalBias = radius * .00141
  Object.assign(main.shadow.camera, {
    near: .12,
    far: radius * 4.9,
    left: -radius,
    right: radius,
    bottom: -radius,
    top: radius
  });
  main.shadow.camera.updateProjectionMatrix()
  train.visible = bridge.visible = i !== 1
  air.visible = true
  skyTick(t, cam)
  landscape(t, cam, i)
  steam(t, x, cam, i)
  renderer.setRenderTarget(rt[j]);
  renderer.render(scene, cam)
  if (!j) uniforms.clip.value.set(cam.near, cam.far)
}
const {
  cos
} = Math

function render(t) {
  let i = t < 1.634 ? 0 : t < 3.201 ? 1 : 2,
    b = 0
  let mid = [1.634, 3.201].findIndex(z => Math.abs(t - z) < .076)
  if (mid !== -1) {
    i = mid;
    b = s(.5 + (t - [1.634, 3.201][i]) / .152)
  }
  view(t, i, 0)
  if (b > 0) view(t, i + 1, 1)
  uniforms.blend.value = b;
  uniforms.tick.value = Math.floor(t * 30)
  renderer.setRenderTarget(null);
  renderer.render(fx, ortho)
}
window.render = render
window.capture = (frame, lossless) => {
  render(frame / 30);
  if (renderer.getContext().isContextLost()) throw new Error('WebGL context lost');
  return out.toDataURL(lossless ? 'image/png' : 'image/jpeg', .984).split(',')[1];
}
render(+args.get('start') || 0)
window.ready = true
