import {dispatch} from '../vol1/voyage.js'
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
import {
  palette
} from './palette.js'
const sw = palette(S),
  skyTone = [sw.high, sw.low, sw.light],
  fogColor = sw.fog
scene.fog = new T.FogExp2(fogColor, .008)
const sun = V(-.373, .228, -.878).normalize()

function environment() {
  const map = new Float32Array(512 * 256 * 4)
  const high = new T.Color(skyTone[0]),
    low = new T.Color(skyTone[1]),
    base = new T.Color('#544438'),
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
  scene.environmentIntensity = pick(.474, .613, .412, .48, .626, .387, .626, .428, .446, .558)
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
const main = dir(sw.key, pick(2.91, 2.87, 2.44, 3.15, 2.71, 2.34, 2.84, 2.31, 2.89, 2.96), -1, 2, 1)
main.castShadow = true;
main.shadow.mapSize.set(2048, 2048);
main.shadow.bias = -.00019
const rim = dir(sw.rim, pick(4.81, 2.93, 6.86, 4.846, 3.61, 5.54, 4.72, 4.88, 5.89, 4.81), -.67, .61, -.96)
const fill = dir(pick('#80d5db', '#9dc0fc', '#ff1884', '#4ab2ff', '#ff9d8d', '#745dff', '#ffe9b4', '#31afba',
  '#45bcff', '#88effe'), 1.085, 1, .47, .27)
scene.add(new T.HemisphereLight(sw.key, sw.low, .571))
const terrain = group(scene),
  bridge = group(scene),
  train = group(scene),
  air = group(scene),
  envelope = group(air)
const skyTick = sky(scene, S, skyTone, sun)
const landscape = land(terrain, S)
const rail = viaduct(bridge, S)
const engine = locomotive(train, S)
const aerostat = balloon(envelope, S)
const person = pilot(air, S)
let steam = plumes(scene, S, engine.chimney)
const soft = new T.PointLight(sw.light, .01, .92)
soft.position.set(-.48, 1.49, .809);
air.add(soft)
const action = dispatch(49 + S, scene, train, air, rim, fill, soft)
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
    value: pick(1.068, .948, 1.159, 1.061, .996, 1.075, .95, 1.116, 1.086, 1.067)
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
 vec3 lo=textureLod(a,q,1.24).rgb;
 c+=.135*(c-lo);
 c*=1.-.049*ao;
 vec3 glow=textureLod(a,q,4.2).rgb*.68+textureLod(a,q,6.1).rgb*.32;
 c+=max(vec3(0.),glow-.316)*(mood==2.||mood==5.?.127:.316);
 if(blend>0.)c=mix(c,texture2D(b,q).rgb,blend);
 vec2 d=2.*q-1.;
 c*=1.-.274*smoothstep(.17,1.96,dot(d,d));
 c=pow(grade(c),vec3(.454545));
 vec3 luma=vec3(.235,.664,.101);
 float l=dot(c,luma);
 float grain=(hash(floor(q*vec2(1080.,1920.)))-.5);
 if(mood==2.){
  // Glazed porcelain and cobalt strokes.
  float blue=smoothstep(.033,.273,c.b-c.r);
  float cobalt=smoothstep(.0,.45,c.b-c.g);
  vec3 accent=mix(vec3(.04,.141,.47),vec3(.314,.751,.982),smoothstep(.23,.78,l));
  c=mix(c,mix(vec3(l)*vec3(1.08,1.068,1.02),accent,blue),.47);
  c*=1.+.04*cobalt;
 }else if(mood==5.){
  vec2 px=vec2(.00143,.00081);
  float edge=smoothstep(.009,.083,max(abs(at(q+px)-z),abs(at(q-px)-z))/z);
  float value=floor(l*8.+.57)/8.;
  c=mix(vec3(l),c,1.12)*vec3(1.065,1.,.943)+.38*(value-l)+.057*grain;
  c=mix(c,vec3(.36,.072,.03),.344*edge*(1.-blend));
 }else if(mood==3.){
  c=mix(vec3(l),c,1.13);c.b+=.068;
  c*=1.-.059*cos(q.y*1987.);
 }else if(mood==9.){
  c=mix(vec3(l),c,1.145)*mix(vec3(.773,.889,1.11),vec3(.962,1.017,1.084),l);
 }else if(mood==4.||mood==1.){
  c=mix(vec3(l),c,1.101)*mix(vec3(.76,.97,1.19),vec3(1.09,1.02,.911),smoothstep(.1,.73,l));
  c+=grain*.029;
 }else if(mood==10.){
  c=mix(vec3(l),c,1.173)*vec3(1.05,1.,1.019);
 }else{
  c=mix(vec3(l),c,1.096);
  if(mood==6.)c*=vec3(1.063,.99,1.065);
  else if(mood==8.) c*=vec3(.95,1.083,1.04);
  else c*=vec3(1.043,1.014,.934);
 }
 c=pow(clamp(c,0.,1.),vec3(2.2));
 gl_FragColor=vec4(max(vec3(0.),c),1.);
 #include <colorspace_fragment>
}`
})))

function view(t, i, j) {
  const x = (t - 3.74) * 9
  train.position.x = x
  engine.tick(t, x)
  if (typeof rail === 'function') rail(t, x)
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
    camera(x - 1.83, 1.482 + .452 * k, .011, 10.164 - 3.929 * k, 1.169 - .759 * k, -.081 + .179 * k, 37.34,
      .076 * cos(t * 2.3 + S))
    c.set(x - 1.66, 2, 0);
    radius = 10.71
  } else if (i === 1) {
    cam.near = .023;
    cam.far = 488
    camera(f.x + .046, f.y + 1.653, f.z + .449, 1.129 - .338 * k, -.534 + .687 * k, -.086 - .042 * k, 36,
      .021 * cos(t * 3.87))
    c.copy(f).add(V(.091, 1.534, .31));
    radius = 1.371
  } else {
    cam.near = .51;
    cam.far = 630
    camera(f.x + 1.252 + 2.179 * k, 15.62 - 8.41 * k, f.z + 2.75, 16.37 + 15.96 * (1 - (1 - u) ** 2), -.292 +
      .677 * k, .129 - .079 * k, 39, .071 * cos(t * 2.27 + S))
    c.set(x - 5, 0, 0);
    radius = 31
  }
  soft.intensity = i === 1 ? pick(.268, .157, .233, .322, .121, .162, .164, .237, .229, .214) : .016
  scene.fog.density = pick(.0068, .0055, .0077, .0064, .0065, .0079, .0068, .0085, .0086, .0069) * (i === 2 ?
    .681 : 1)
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
