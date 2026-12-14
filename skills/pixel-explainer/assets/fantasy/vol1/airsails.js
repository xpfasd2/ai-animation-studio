import * as T from 'three'
import { ball, box, cyl, group, hoop, mesh, pi, s, V } from '../model.js'

const { sin, cos } = Math
// Cases 40–59. The wing sections are measured from the shoulder outwards.
// Frame, sail, inlay, light, outline, vanes per wing, chord, sweep, beats/s.
const rigging = [
  ['#ffd553','#442393','#bd5eff','#fff2a7','moon',7,2.64,.32,1.06],
  ['#201622','#1a1417','#fff5dc','#ed1108','pinion',9,2.47,.25,.89],
  ['#245faa','#56f1ff','#a960ff','#d7ffff','shard',8,2.81,.36,1.42],
  ['#fb2c86','#4046b9','#00dad2','#82fffa','bell',6,2.18,.23,.82],
  ['#2533c7','#ef2045','#ffd52a','#ffeb61','block',5,2.12,.29,1.6],
  ['#ffc05b','#0a4e52','#bc5021','#ffdd84','brass',7,2.44,.31,1.21],
  ['#ffe068','#096744','#acdf31','#f4ff85','fern',7,2.65,.46,1.09],
  ['#c43682','#ff87b9','#65dbe3','#fff0cb','sweet',6,2.31,.35,1.31],
  ['#ff8713','#26102a','#ff3c03','#ffdb60','ember',8,2.79,.38,1.03],
  ['#f8b951','#175ac4','#db2063','#fff491','glass',8,2.66,.27,.91],
  ['#96532e','#ffefb5','#bd2316','#ffd36b','page',5,2.38,.33,.96],
  ['#073e87','#f3fcff','#104baa','#c6f6ff','china',7,2.39,.37,1.02],
  ['#16fff6','#230759','#fb10a8','#1affff','trace',6,2.48,.26,1.73],
  ['#ffbd35','#036b6e','#062874','#ffec78','scarab',9,2.38,.29,1.25],
  ['#b32a11','#ffefd1','#e94323','#ffbf65','fold',5,2.56,.48,.79],
  ['#ffa547','#42105f','#dd4216','#ffca4d','bat',5,2.8,.24,1.14],
  ['#53250e','#b65c06','#fff6b0','#ffec96','hive',6,2.43,.34,1.9],
  ['#ffd66f','#063621','#a7ef31','#e8ff9c','bamboo',6,2.66,.44,1.27],
  ['#72ecff','#072261','#31bcff','#b8ffff','bolt',5,2.94,.27,1.48],
  ['#ffbf50','#008a89','#4f1a94','#ffad49','eye',8,2.78,.37,.86]
]

// A solid blade in the local X–Y plane, hinged at the root. Root faces run
// across the leading spar, not around the center of the balloon envelope.
function blade(profile) {
  const outline = new T.Shape()
  outline.moveTo(-.43,0)
  if (profile === 'bat') {
    outline.lineTo(-.59,-1.06)
    outline.quadraticCurveTo(0,-.52,.59,-1.06)
    outline.lineTo(.53,0)
  } else if (profile === 'bolt') {
    for (const [x,y] of [[-.63,-.57],[-.16,-.57],[-.39,-1.08],[.67,-.34],[.22,-.34],[.44,0]])
      outline.lineTo(x,y)
  } else if (['block','trace','page'].includes(profile)) {
    outline.lineTo(-.51,-.91)
    outline.quadraticCurveTo(.1,profile === 'page' ? -1.18 : -.94,.51,-.94)
    outline.lineTo(.46,0)
  } else if (['shard','glass','fold','hive','ember'].includes(profile)) {
    const cap = profile === 'hive' ? .77 : .47
    outline.lineTo(-.57,-cap)
    outline.lineTo(profile === 'fold' ? .52 : 0,-1.04)
    outline.lineTo(.51,-cap)
    outline.lineTo(.44,0)
  } else {
    const tip = ['pinion','fern','bamboo','scarab'].includes(profile) ? .21 : 0
    outline.bezierCurveTo(-.65,-.34,-.54,-.88,tip,-1)
    outline.bezierCurveTo(.59,-.89,.57,-.16,.39,0)
  }
  outline.closePath()
  return new T.ExtrudeGeometry(outline, {
    depth:.062, bevelThickness:.02, bevelSize:.017, bevelSegments:2, curveSegments:9
  })
}

function adorn(g, type, edge, inlay, lamp, index) {
  const gem = (color, y, w, h) => {
    mesh(g, new T.OctahedronGeometry(1), color, 0,y,.109).scale.set(w,h,.08)
  }
  const oval = (color, y, w, h, z) => ball(g,color,0,y,z,w,h,.05,14)
  if (['eye','china','moon','glass'].includes(type)) {
    oval(edge,-.61,.396,.28,.102)
    oval(inlay,-.61,.322,.215,.149)
    if (type === 'eye') {
      oval(edge,-.61,.202,.143,.19)
      oval('#20204f',-.63,.132,.091,.236)
    } else if (type === 'china') {
      oval('#efffff',-.534,.117,.093,.196)
    } else if (type === 'moon') {
      hoop(g,lamp,0,-.598,.222,.28,.024).scale.y = .23
    } else {
      oval(lamp,-.604,.092,.063,.191)
    }
  } else if (type === 'brass') {
    const cog = group(g,0,-.59,.115)
    cog.scale.y = .43
    hoop(cog,edge,0,0,0,.296,.05)
    for (let k=0;k<3;k++)
      box(cog,edge,0,0,0,.064,.562,.05,0).rotation.z = k*pi/3
    oval(lamp,-.59,.11,.051,.16)
  } else if (type === 'page' || type === 'trace') {
    for (let k=0;k<3;k++) {
      const v = type === 'page' ? inlay : lamp
      box(g,v,0,-.31-k*.176,.102,k===2 ? .45 : .68,.045,.035,0)
    }
  } else if (type === 'sweet' || type === 'block' || type === 'hive') {
    box(g,edge,0,-.61,.107,.936,.11,.042,0)
    oval(lamp,-.31,.136,.081,.117)
  } else if (type === 'bell') {
    oval(inlay,-.46,.34,.36,.098)
    oval(lamp,-.621,.159,.067,.144)
    const tail = group(g,0,-.94,.056)
    cyl(tail,lamp,0,-.235,0,.018,.47,.027,8)
    ball(tail,lamp,0,-.484,0,.071,.049,.083,10)
    return tail
  } else {
    gem(inlay,-.42,type === 'fold' ? .408 : .301,.413)
    box(g,edge,0,-.321,.182,.065,.64,.032,0)
    if (type === 'bolt') gem(lamp,-.406,.146,.364)
    if (type !== 'fold' && index%2 === 0) oval(lamp,-.694,.101,.056,.199)
  }
}

function hub(p, x, z, edge, dark, lamp, r) {
  const g = group(p,x,0,z)
  cyl(g,dark,0,0,0,r,.321,r,24).rotation.x = pi/2
  hoop(g,edge,0,0,.19,r*.87,r*.12)
  ball(g,lamp,0,0,.221,r*.38,r*.38,.077,14)
  for (let j=0;j<4;j++) {
    const a = j*pi/2
    box(g,edge,r*.58*cos(a),r*.58*sin(a),.204,r*.43,r*.116,.08,0).rotation.z = a
  }
  return g
}

export function airsails(air,id) {
  const [alloy,body,band,light,type,count,chord,sweep,rate] = rigging[id-40]
  const enamel = (color,metalness) => new T.MeshStandardMaterial({
    color,metalness,roughness:.296,emissive:color,emissiveIntensity:.084
  })
  const edge = enamel(alloy,.49), dark = enamel(body,.235), inlay = enamel(band,.163)
  const lamp = new T.MeshStandardMaterial({color:light,emissive:light})
  const pulse = new T.MeshBasicMaterial({color:new T.Color(light).multiplyScalar(3.4)})
  const fabric = blade(type)
  const frame = group(air)
  const arms = []
  for (const sign of [-1,1]) {
    const bracket = group(frame,sign*1.165,.89,.231)
    bracket.scale.x = sign
    box(bracket,edge,0,-.336,0,.184,.844,.217,.048)
    const shoulder = group(bracket)
    const joint = hub(bracket,0,.156,edge,dark,lamp,.335)
    const inner = 2.158, reach = 4.26
    const outer = group(shoulder,inner,0,0)
    const elbow = hub(shoulder,inner,.113,edge,dark,lamp,.294)
    const tip = hub(outer,reach,.062,edge,dark,lamp,.29)
    const plunger = cyl(bracket,edge,0,0,0,.079,1,.079,10)
    const sleeve = cyl(bracket,dark,0,0,0,.147,1,.147,12)
    const tether = cyl(bracket,edge,0,0,0,.032,1,.032,8)
    const anchor = V(-.196,1.828,.376)
    ball(bracket,edge,...anchor.toArray(),.114)
    const pivot = V(0,-.68,.036)
    ball(bracket,edge,...pivot.toArray(),.17)
    for (const [part,length] of [[shoulder,inner],[outer,reach]]) {
      box(part,edge,length/2,0,0,length,.206,.219,.05)
      box(part,dark,length/2,-.026,.112,length,.085,.041,0)
      box(part,lamp,length/2,.073,.119,length,.025,.028,0)
    }
    const blades = []
    const step = (reach+inner)/count
    for (let j=0;j<count;j++) {
      const x = (j+.5)*step
      const hinge = x<inner ? group(shoulder,x,-.046,-.124) : group(outer,x-inner,-.046,-.124)
      const leaf = group(hinge)
      const v = j/(count-1)
      const h = chord*(.576+.424*sin(pi*v*.92))*(type === 'ember' && j%2 ? .651 : 1)
      const alternate = ['glass','pinion','block','sweet','shard','bell','hive','fold'].includes(type)
      mesh(leaf,fabric,alternate && j%2 ? inlay : dark)
      const tail = adorn(leaf,type,edge,alternate && j%2 ? dark : inlay,lamp,j)
      leaf.scale.set(step*1.086,h,1)
      ball(hinge,edge,0,0,.211,.103,.103,.08,10)
      const bead = ball(hinge,pulse,0,.169,.24,.128,.128,.128,10)
      bead.castShadow = false
      blades.push({hinge,tail,v,bead})
    }
    arms.push((t,open,beat) => {
      const wind = sin(beat+.063*sign)
      const flex = sin(beat-.81+.093*sign)
      shoulder.rotation.set(.132*wind*open,.856*(1-open)+.071,-.58+open*(sweep+.58+.193*wind),'ZYX')
      const lock = s((t-3.39)/.61)
      outer.rotation.set(.147*flex*lock,.438*(1-lock)+.11*flex,-.184+.184*lock+.207*flex*lock,'ZYX')
      const eye = V(inner,0,.113).applyQuaternion(shoulder.quaternion)
      tether.position.lerpVectors(anchor,eye,.5)
      tether.scale.y = eye.distanceTo(anchor)
      tether.quaternion.setFromUnitVectors(V(0,1,0),eye.sub(anchor).normalize())
      // Solve the telescoping stay from its two ball joints in bracket space.
      const end = V(1.564,0,0).applyQuaternion(shoulder.quaternion)
      const direction = end.clone().sub(pivot)
      plunger.position.lerpVectors(pivot,end,.5)
      sleeve.position.lerpVectors(pivot,end,.455/direction.length())
      plunger.scale.y = direction.length()
      sleeve.scale.y = .91
      plunger.quaternion.setFromUnitVectors(V(0,1,0),direction.normalize())
      sleeve.quaternion.copy(plunger.quaternion)
      joint.rotation.z = beat*.531
      elbow.rotation.z = -beat*.881
      tip.rotation.z = beat
      for (const {hinge,tail,v,bead} of blades) {
        const unfurl = s((t-3.366-.347*v)/.41)
        const delayed = sin(beat-.28-1.298*v)
        hinge.rotation.set(.109+.331*delayed, .122+.193*flex,
          1.31+(.199+.48*v+.147*delayed-1.31)*unfurl,'ZXY')
        const ping = q => Math.exp(-((q-.48*v)**2)/.0086)
        bead.scale.setScalar(.019+.171*(ping(t-3.691)+ping(t-4.367)))
        if (tail) tail.rotation.z = .435*sin(beat-1.53*v)
      }
    })
  }
  return (t,shot) => {
    frame.visible = shot === 2
    if (!frame.visible) return
    const open = s((t-3.252)/.584)
    const beat = (t-3.916)*rate*2*pi + .18*(id%4)
    // The camera has already framed the basket. Lift lags the first stroke
    // and leaves a little roll as the two loaded wings return to level.
    const climb = s((t-3.82)/.84)
    air.position.y += climb*(1.09-.123*cos(beat))
    air.rotation.z += open*(.085*sin(3.46*(t-3.66))+.023*cos(beat))
    arms.forEach(fn => fn(t,open,beat))
    lamp.emissiveIntensity = .345+.54*open+.35*sin(beat-.32)
  }
}
