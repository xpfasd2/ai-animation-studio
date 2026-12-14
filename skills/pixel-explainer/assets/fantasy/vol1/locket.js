import * as T from 'three'
import { group, mesh, box, ball, cyl, hoop, pi, s } from '../model.js'

// Ground enamel, metallic thread, inset stone, clasp silhouette, repeat count,
// opening angle and cant of the seam. Styles deliberately share the mechanics.
const faces = [
  ['#1b1042','#ffc860','#9f6bff','orbit',  6, 2.80,  .29],
  ['#151221','#ffc989','#f31f09','flower', 5, 2.67, -.28],
  ['#342375','#adfaff','#62fbff','ice',    6, 2.86,  .50],
  ['#132650','#ffbdce','#0ffaea','pearl',  4, 2.58, -.13],
  ['#402591','#fff05b','#ff1026','tile',   4, 2.78,  .78],
  ['#063433','#ffbb50','#e79622','cog',   10, 2.76, -.32],
  ['#092b1d','#f9e066','#c5ff49','leaf',   3, 2.97,  .35],
  ['#9c1d55','#fff9dd','#ff87d0','sweet',  5, 2.57,  .12],
  ['#260a12','#ff910f','#ff3000','flame',  7, 2.64, -.57],
  ['#19114f','#ffce69','#2aa7ff','glass',  8, 2.85,  .40],
  ['#39181b','#fcbb3d','#e24825','book',   4, 2.79,  .00],
  ['#072b83','#fffaed','#2171ed','flower', 6, 2.73, -.24],
  ['#061243','#2afffc','#ff39be','tile',   8, 2.80, -.78],
  ['#064141','#ffce65','#08ebc3','sun',    9, 2.93,  .34],
  ['#7e170d','#ffd67e','#fff8ee','fold',   3, 2.62,  .53],
  ['#25163e','#ffb35b','#b291ff','pearl',  6, 2.64, -.14],
  ['#511d10','#ffdc67','#ff9c12','comb',   6, 2.62,  .53],
  ['#092619','#f8e7a3','#47db5a','leaf',   4, 2.88, -.25],
  ['#07173b','#abe6ff','#269bff','ice',    5, 2.66, -.48],
  ['#072341','#ffe476','#01cdaa','eye',    5, 2.88,  .16],
]

function embroidery(body, thread, stone, count, cant) {
  // The cloth takes its motion and UVs from the pilot. Keep the highlights in
  // the weave even while a gust rolls up the trailing edge.
  const ribbon = body.children.find(o => o.geometry?.parameters?.widthSegments === 30 &&
    o.geometry.parameters.heightSegments === 4)
  if (!ribbon) return () => {}
  const plain = ribbon.material
  const canvas = document.createElement('canvas')
  canvas.width = 1024
  canvas.height = 128
  const g = canvas.getContext('2d')
  g.strokeStyle = thread
  g.lineWidth = 4
  g.fillStyle = stone
  for (const y of [9,119]) {
    g.fillStyle = thread
    g.fillRect(0, y - 2, 1024, 4)
    for (let i = 0; i < 64; i++) g.fillRect(i*16, 64+(y-64)*.81, 8, 2)
  }
  const step = 1024 / (6 + count % 4)
  for (let i = 0; i < 1024; i += step) {
    g.save()
    g.translate(i + .5 * step, 64)
    g.scale(step / 124, 1)
    g.beginPath()
    g.moveTo(-62,0)
    g.bezierCurveTo(-25,-5,-16,-34,0,-34)
    g.bezierCurveTo(16,-34,25,-5,62,0)
    g.bezierCurveTo(25,5,16,34,0,34)
    g.bezierCurveTo(-16,34,-25,5,-62,0)
    g.stroke()
    g.rotate(cant)
    g.fillStyle = stone
    g.beginPath()
    for(let j = 0; j < count*2; j++) {
      const a = pi*j/count, r = j%2 ? 11 : 24
      g.lineTo(r*Math.cos(a), r*Math.sin(a))
    }
    g.closePath()
    g.fill()
    g.stroke()
    g.restore()
  }
  const woven = new T.CanvasTexture(canvas)
  woven.colorSpace = T.SRGBColorSpace
  woven.anisotropy = 4
  const cloth = plain.clone()
  const wave = { value: 0 }
  cloth.onBeforeCompile = shader => {
    shader.uniforms.badgeThread = { value: woven }
    shader.uniforms.gust = wave
    shader.fragmentShader = 'uniform sampler2D badgeThread; uniform float gust; varying vec2 seam;\n' +
      shader.fragmentShader.replace('#include <emissivemap_fragment>', `
        #include <emissivemap_fragment>
        vec4 yarn = texture2D(badgeThread, seam);
        diffuseColor.rgb = mix(diffuseColor.rgb, yarn.rgb, yarn.a * .88);
        float crest = 1.-smoothstep(0., .18, abs(gust-seam.x));
        totalEmissiveRadiance += yarn.a * yarn.rgb * (.24+2.4*crest);
      `)
    shader.vertexShader = 'varying vec2 seam;\n' +
      shader.vertexShader.replace('#include <uv_vertex>', '#include <uv_vertex>\nseam=uv;')
  }
  return (active,t) => {
    ribbon.material = active ? cloth : plain
    wave.value = (t - 2.35) * 1.51
  }
}

export function locket(body, id, miniature) {
  const [base, thread, stone, cut, count, swing, cant] = faces[id - 40]
  const weave = embroidery(body, thread, stone, count, cant)
  const root = group(body,-.146,.315,.202)
  root.rotation.set(-.12, -.37, cant, 'YXZ')
  const metal = new T.MeshStandardMaterial({color:thread, roughness:.24, metalness:.58,
    emissive:thread, emissiveIntensity:.22})
  const dark = new T.MeshStandardMaterial({color:base, roughness:.27, metalness:.33})
  const jewel = new T.MeshStandardMaterial({color:stone, roughness:.16, metalness:.34,
    emissive:stone, emissiveIntensity:.29})
  const gold = new T.MeshBasicMaterial({color:thread})
  const badge = miniature(root,id)
  const piston = cyl(root, metal, 0, 0, .018, .004, .012, .004, 12)
  piston.rotation.x = pi/2
  cyl(root,metal,0,0,0,.055,.023,.054).rotation.x = pi/2
  cyl(root,dark,0,0,.012,.05,.008).rotation.x = pi/2
  hoop(root,metal,0,0,.016,.049,.0034)
  const bezel = group(root,0,0,.019)
  for (let k = 0; k < count*2; k++) {
    const post = group(bezel)
    post.rotation.z = k*pi/count
    ball(post,k%2 ? metal : jewel,0,.044,0,.0021,.0043,.0022,10)
  }
  // Two real half-discs. Each hinge is tangent to the casing. Counter-spin
  // the dial inside the case as a torsion spring opens the two doors.
  const hinges = []
  for (const side of [-1,1]) {
    const hinge = group(root,.051*side,0,.032)
    const lid = group(hinge,-.051*side,0,0)
    const a = side > 0 ? 0 : pi
    const half = (mat,r,depth,z) => {
      const plate = mesh(lid,new T.CylinderGeometry(r,r,depth,32,1,false,a,pi),mat,0,0,z)
      plate.rotation.x = pi/2
    }
    half(metal,.052,.008,0)
    for(const sign of [-1,1]) {
      const face = group(lid, .024*side,0,.006*sign)
      half(dark,.048,.003,.005*sign)
      mesh(lid,new T.TorusGeometry(.042,.0014,6,24,pi),metal,0,0,.006*sign)
        .rotation.z = -side*pi/2
      box(lid,metal,.003*side,0,.007*sign,.002,.09,.002,0)
      const oval = (mat,x,y,w,h,z=.002) => ball(face,mat,x,y,z*sign,w,h,.003,16)
      const facet = (v,w,h) => {
        const gem = mesh(face,new T.OctahedronGeometry(),v,0,0,.002*sign)
        gem.scale.set(w,h,.005)
        return gem
      }
      if (['tile','cog','book','comb'].includes(cut)) {
        const n = {tile:4, cog:10, book:4, comb:6}[cut]
        cyl(face,jewel,0,0,.003*sign,.015,.004,.015,n).rotation.x = pi/2
        for (let k=0;k<n;k++) {
          const p=group(face)
          p.rotation.z = k*2*pi/n
          box(p,metal,0,.017,.004*sign,.005,cut==='cog' ? .009 : .005,.003,0)
        }
        if (cut==='book') for (let i=-1;i<=1;i++) box(face,metal,0,i*.007,.006*sign,.017,.002,.002,0)
      } else if (['ice','glass','fold','flame','sun'].includes(cut)) {
        facet(jewel,.016,.032).rotation.z = cut==='flame' ? .22*side : 0
        if (cut==='ice'||cut==='glass'||cut==='sun') facet(metal,.017,.006)
        for(const k of [-1,1]) oval(gold,0,k*.026,.002,.003,.004)
      } else if (cut==='flower') {
        for(let i=0;i<count;i++) {
          const r = 2*pi*i/count
          oval(jewel,.009*Math.cos(r),.013*Math.sin(r),.0057,.009).rotation.z = r - pi/2
        }
      } else {
        oval(jewel,0,0,.012,cut==='leaf' ? .029 : .018)
        if (cut==='orbit') hoop(face,metal,0,0,.005*sign,.018,.0019).scale.y=.45
        if (cut==='eye') oval(dark,0,0,.007,.011,.006)
        for (const k of [-1,1]) oval(metal,0,k*.024,.0036,.006,.004)
      }
      oval(gold,0,0,.003,.003,.007)
    }
    cyl(hinge,metal,0,0,0,.004,.043)
    for (const k of [-1,1]) ball(hinge,metal,0,.021*k,0,.005)
    hinges.push([hinge,side])
  }
  return t => {
    root.visible = t >= 49/30 && t <= 95/30
    weave(root.visible,t)
    if (!root.visible) return
    const unlock = 2.17 + .028*cant
    const turn = s((t-unlock)/.44)
    const settle = Math.max(t-unlock-.44,0)
    const open = turn + .055*Math.sin(27*settle)*Math.exp(-7*settle)
    for (const [hinge,side] of hinges) hinge.rotation.y = side * swing * open
    bezel.rotation.z = -1.42*open
    // Push the miniature up on a short spindle only after the doors clear it.
    const rise = s((t-unlock-.18)/.29)
    badge.root.visible = turn > .002
    badge.root.position.z = .021 + rise*.016
    badge.root.scale.set(.036,.036,.005 + rise*.016)
    piston.position.z = (.016 + badge.root.position.z)/2
    piston.scale.y = (badge.root.position.z - .016)/.012
    badge.tick(t)
    badge.root.rotation.z -= cant
    jewel.emissiveIntensity = .18 + .76*Math.sin(pi*turn)
  }
}
