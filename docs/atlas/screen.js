'use strict';
const $ = s => document.querySelector(s);
const each = (s,fn) => document.querySelectorAll(s).forEach(fn);
const labels = {
  heading:['流动画册','Moving Pictures'], jump:['选片','Browse'],
  recipe:['换主题','New topic'], subject:['新主题与动作','New subject and action'],
  example:['例：纸飞机掠过雨后的操场','A paper plane glides over a wet playground'],
  tip:['切换影片可对比画风。输入只更新提示词。','Switch films to compare styles. Only the prompt changes.'],
  polish:['精修','Polish'],slow:['半速循环','Loop ½×'],point:['定位到','Seek to'],
  subtitle:['33 种画风 · 34 部短片 · 每部 6 秒','33 styles · 34 short films · 6 seconds each'],
  art:['画面','Keyframe'], motion:['动作','Motion'], prompt:['完整提示词','Full prompt'],
  prev:['上一部','Previous film'],next:['下一部','Next film'], playAll:['连播','Play all'],
  copy:['复制提示词','Copy prompt'], reset:['重置','Reset'], done:['已复制','Copied'],
  select:['已选中，请复制','Selected for copying'],all:['全部','All'],
  first:['第一辑','Vol. 1'],second:['第二辑','Vol. 2'], query:['搜编号、画风、材质或动作','ID, style, material or motion'],
  empty:['没有匹配的作品，试试其他关键词。','No matches. Try another search.'],
  bundle:['全部提示词','Prompt books'],credit:['画风索引参考','Style index inspired by'],
  edit:['可编辑提示词','Editable prompt']
};
const params=new URLSearchParams(location.search);
let lang=params.get('lang')==='en'?'en':'zh';
let film=collection.find(o=>o.id===params.get('id'))||collection[0];
const initialMode=params.get('mode');
let mode=['art','action','polish','recipe'].includes(initialMode)?initialMode:'full',filter='',visible=collection;
const j=()=>lang==='en'?1:0, tr=k=>labels[k][j()];
const player=$('video'), drafts=new Map();
const subjects={zh:'',en:''};
const draftKey=()=>[film.id,lang,mode,mode==='recipe'?subjects[lang].trim():''].join('-');
let timer, frameRequest, loopShot=false, downloadURL;
function stopShot(){
  loopShot=false;
  cancelAnimationFrame(frameRequest);
  player.playbackRate=1;
  player.loop=!$('#cycle').checked;
  $('#slow').setAttribute('aria-pressed','false');
}
function shotTime(i){
  return film.frames[i]/24;
}
function jump(i){
  stopShot();
  player.pause();
  player.currentTime=shotTime(i);
  each('[data-point]',b=>b.setAttribute('aria-pressed',Number(b.dataset.point)===i));
}
function watchShot(){
  if(!loopShot) return;
  if(player.currentTime>=shotTime(2)+1/24 || player.currentTime<shotTime(0)-.05)
    player.currentTime=shotTime(0);
  frameRequest=requestAnimationFrame(watchShot);
}
$('#slow').onclick=()=>{
  if(loopShot){stopShot();player.pause();return;}
  $('#cycle').checked=false;
  locationBar();
  loopShot=true;
  player.loop=true;
  player.playbackRate=.5;
  player.currentTime=shotTime(0);
  $('#slow').setAttribute('aria-pressed','true');
  player.play().catch(stopShot);
  watchShot();
};
each('[data-point]',b=>b.onclick=()=>jump(Number(b.dataset.point)));
player.addEventListener('play',()=>each('[data-point]',b=>b.setAttribute('aria-pressed','false')));
function updateDownload(){
  if(downloadURL) URL.revokeObjectURL(downloadURL);
  const link=$('#note');
  link.download=film.id+'-'+lang+'-'+mode+'.txt';
  downloadURL=URL.createObjectURL(new Blob([$('#text').value+'\n'],{type:'text/plain;charset=utf-8'}));
  link.href=downloadURL;
}
function promptText(){
  if(mode==='recipe'){
    const slot=film.slot[j()];
    return film.recipeText[j()].replace(slot,()=>subjects[lang].trim()||slot);
  }
  if(mode==='polish') return film.polishText[j()];
  const art=film.art[j()];
  const ratio=art.includes('16:9')?'':j()?'Landscape 16:9. ':'16:9 横构图。';
  const lines=[film.style[j()]+' · '+film.title[j()]];
  if(mode!=='action') lines.push(ratio+art);
  if(mode!=='art') lines.push((j()?'6 seconds, 24 fps. ':'6 秒，24 fps。')+film.action[j()]);
  lines.push(film.avoid[j()]);
  return lines.join('\n\n');
}
function updateText(){
  clearTimeout(timer);
  $('#copy').textContent=tr('copy');
  $('#text').value=drafts.get(draftKey())??promptText();
  $('#text').scrollTop=0;
  $('#marks').hidden=mode!=='polish';
  $('#transfer').hidden=mode!=='recipe';
  each('[data-point]',b=>{
    b.textContent=shotTime(Number(b.dataset.point)).toFixed(2)+'s';
    b.setAttribute('aria-label',tr('point')+' '+b.textContent);
    b.setAttribute('aria-pressed','false');
  });
  updateDownload();
  each('[data-mode]',b=>b.setAttribute('aria-pressed',b.dataset.mode===mode));
}
function locationBar(){
  const url=new URL(location.href);
  url.searchParams.set('id',film.id);
  url.searchParams.set('lang',lang);
  if(mode==='full') url.searchParams.delete('mode'); else url.searchParams.set('mode',mode);
  if($('#cycle').checked) url.searchParams.set('auto','1'); else url.searchParams.delete('auto');
  url.hash='';
  history.replaceState(null,'',url);
}
function select(row,play=false,scroll=false){
  stopShot();
  film=row;
  const file=lang+'/'+row.id;
  player.poster=row.id+'.jpg';
  player.src=file+'.mp4';
  player.loop=!$('#cycle').checked;
  $('#style').textContent=row.id.toUpperCase()+'   /   '+row.style[j()];
  $('#film').textContent=row.title[j()];
  document.title=row.title[j()]+' · '+tr('heading');
  player.setAttribute('aria-label',row.title[j()]);
  $('#position').textContent=String(collection.indexOf(row)+1).padStart(2,'0')+' / '+collection.length;
  $('#file').href=file+'.mp4';
  each('.card',b=>b.setAttribute('aria-current',b.dataset.id===row.id));
  updateText();
  locationBar();
  if(play) player.play().catch(()=>{ /* Native play button remains available. */ });
  if(scroll) $('#screen').scrollIntoView({block:'start'});
}
function advance(direction,scroll=false){
  const list=visible.length?visible:collection;
  const index=list.indexOf(film);
  select(list[index<0?0:(index+direction+list.length)%list.length],true,scroll);
}
function cards(){
  const query=$('#query').value.trim().toLowerCase();
  visible=collection.filter(row=>row.id.startsWith(filter)&&
    [row.id,row.aliases,...row.title,...row.style,...row.art,...row.action,...row.recipe].join(' ').toLowerCase().includes(query));
  each('[data-v]',b=>b.setAttribute('aria-pressed',b.dataset.v===filter));
  $('#counter').textContent=visible.length+' / '+collection.length;
  $('#empty').hidden=!!visible.length;
  $('#cards').replaceChildren(...visible.map(row=>{
    const b=document.createElement('button');
    b.className='card';
    b.dataset.id=row.id;
    b.setAttribute('aria-current',row===film);
    b.innerHTML='<span class="art"><img alt="" loading="lazy"></span><span class="caption"><span class="number"></span></span><small></small>';
    const poster=b.querySelector('img');
    poster.src=row.id+'.jpg';
    if(!matchMedia('(prefers-reduced-motion:reduce)').matches){
      b.onmouseenter=()=>{poster.src=row.id+'.webp';};
      b.onmouseleave=()=>{poster.src=row.id+'.jpg';};
    }
    b.querySelector('.number').textContent=row.id.toUpperCase();
    b.querySelector('.caption').append(row.title[j()]);
    b.querySelector('small').textContent=row.style[j()];
    b.onclick=()=>select(row,true,true);
    return b;
  }));
}
function translate(){
  document.documentElement.lang=j()?'en':'zh-CN';
  each('[data-i]',el=>{el.textContent=tr(el.dataset.i);});
  each('[data-lang]',b=>b.setAttribute('aria-pressed',lang===b.dataset.lang));
  for(const k of ['prev','next']) $('#'+k).setAttribute('aria-label',tr(k));
  $('#topic').placeholder=tr('example');
  $('#topic').value=subjects[lang];
  $('#query').placeholder=tr('query');
  $('#query').setAttribute('aria-label',tr('query'));
  $('#text').setAttribute('aria-label',tr('edit'));
  $('#home').href='../index.html?lang='+lang;
  cards();
}
each('[data-v]',b=>b.onclick=()=>{filter=b.dataset.v;cards();});
each('[data-lang]',b=>b.onclick=()=>{
  if(lang===b.dataset.lang) return;
  lang=b.dataset.lang;
  translate();
  select(film,!player.paused);
});
each('[data-mode]',b=>b.onclick=()=>{
  stopShot();
  mode=b.dataset.mode;updateText();locationBar();
  if(mode==='polish') jump(1);
});
$('#topic').oninput=e=>{subjects[lang]=e.target.value;updateText();};
$('#query').oninput=cards;
$('#prev').onclick=()=>advance(-1);
$('#next').onclick=()=>advance(1);
$('#cycle').checked=params.get('auto')==='1';
$('#cycle').onchange=()=>{
  stopShot();
  player.loop=!$('#cycle').checked;
  locationBar();
  if(!player.loop) player.play().catch(()=>{});
};
player.onended=()=>{if($('#cycle').checked)advance(1);};
$('#text').oninput=()=>{drafts.set(draftKey(),$('#text').value);updateDownload();};
$('#reset').onclick=()=>{drafts.delete(draftKey());updateText();};
$('#copy').onclick=async()=>{
  const el=$('#text');
  let ok=false;
  try {await navigator.clipboard.writeText(el.value);ok=true;}
  catch {
    el.focus();
    el.select();
    try {ok=document.execCommand('copy');}catch{}
  }
  $('#copy').textContent=tr(ok?'done':'select');
  clearTimeout(timer);
  timer=setTimeout(()=>{$('#copy').textContent=tr('copy');},1800);
};
translate();
select(film,params.has('id')||$('#cycle').checked);
