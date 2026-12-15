'use strict';
const copy = {
  en: {
    atlas: 'Moving Pictures · 33',
    fantasy: 'Fantasy 3D · 20',
    moonbound: 'Moonbound · 9',
    studio: 'Prompt Studio',
    screening: 'Frame review · 97 films',
    filmPrompt: 'Prompt ↗',
    more: 'More experiments',
    moon: 'A banana in the sky?',
    shadow: 'Which way will the shadow go?',
    astro: 'Moon phases in pixel art',
    optics: 'A light experiment in isometric style',
    gallery: 'Gallery',
    how: 'How to use',
    get: 'Get the skill',
    series: 'SCIENCE IN MOTION   /   VOL. 01–03',
    can: 'One can.',
    worlds: '31 worlds.',
    desc: 'Why do cold soda cans sweat? Watch the same 30-second story unfold in 31 animation styles, in English and Mandarin.',
    reel: 'Watch the reel',
    pair: 'Compare',
    heading: 'Science styles',
    sets: ['All', '01–10', '11–20', '21–30'],
    credit: 'Procedural animation and music · Synthetic voices by Kokoro · MIT',
    up: 'Back to top ↑',
    solo: 'Single view',
    watch: 'Style preview',
    compare: 'Side by side',
    download: 'Download',
    voice: 'Sound',
    muted: 'Muted',
    two: 'Inside the skill folder, install the dependencies with Python 3.12.',
    one: 'Unzip the download into your Codex skills directory. The folder should look like this.',
    three: 'Open a new Codex session and try this prompt.',
    prompt: '$pixel-explainer Animate the cold can in style 21, Shadow Play. Stagger the puppet joints and tassels. Show drops merging outside the can. Check the close-up at phone width and render both languages with the bundled voices.',
    make: 'Make your own film',
    error: 'Could not load this clip. Check that the media folders are next to index.html.',
    previous: 'Previous',
    next: 'Next',
    close: 'Close',
    pause: 'Pause or play',
    seek: 'Playhead',
    style: 'Style',
    reelName: 'Showreel'
  },
  zh: {
    atlas: '流动画册 · 33 部',
    fantasy: '魔幻 3D · 20 部',
    moonbound: '奔月计划 · 9 部',
    studio: '提示词工坊',
    screening: '逐帧放映厅 · 97 部',
    filmPrompt: '提示词 ↗',
    more: '换个问题试试',
    moon: '月亮怎么像香蕉？',
    shadow: '影子会往哪边走？',
    astro: '像素天文台里的月相变化',
    optics: '等距工厂里的光影实验',
    gallery: '作品库',
    how: '使用方法',
    get: '下载 Skill',
    series: '动画科普   /   第一至三辑',
    can: '一罐汽水，',
    worlds: '31 个世界。',
    desc: '冰汽水为什么会冒汗？同一段 30 秒的解说，用 31 种画风演绎。每支都有中英文版。',
    reel: '播放混剪',
    pair: '双屏对比',
    heading: '科普画风图鉴',
    sets: ['全部', '01–10', '11–20', '21–30'],
    credit: '程序绘图与配乐 · Kokoro 合成旁白 · MIT',
    up: '回到顶部 ↑',
    solo: '单屏播放',
    watch: '正片预览',
    compare: '双屏对比',
    download: '下载',
    voice: '声音',
    muted: '静音',
    two: '进入 Skill 文件夹，使用 Python 3.12 安装依赖。',
    one: '下载 ZIP，解压到 Codex 技能目录。检查文件是否位于这个路径。',
    three: '打开新的 Codex 会话，试试这条提示词。',
    prompt: '$pixel-explainer 用 21 号灯影奇谈制作冰汽水科普片。让皮影关节先动，流苏随后摆回，近景看清罐外的小水珠如何汇合。按手机宽度检查字幕，用内置旁白导出中英文两版。',
    make: '做自己的科普片',
    error: '无法加载影片，请检查语言文件夹与 index.html 是否保存在同一目录。',
    previous: '上一支',
    next: '下一支',
    close: '关闭',
    pause: '暂停或播放',
    seek: '播放位置',
    style: '画风',
    reelName: '全辑混剪'
  }
};
const $ = s => document.querySelector(s),
  all = s => Array.from(document.querySelectorAll(s));
const params = new URLSearchParams(location.search);
let lang = ['zh', 'en'].includes(params.get('lang')) ? params.get('lang') : (navigator.language.startsWith('zh') ? 'zh' : 'en');
const t = k => copy[lang][k],
  player = $('#player'),
  vids = all('#player video'),
  sr = $('#seek'),
  slots = all('.slot'),
  picks = all('.picker select');
let group = 0,
  ids = [21, 30],
  dual = false,
  sound = 0,
  playing = false,
  clock = 0,
  rev = 0,
  loading = false,
  lastAdjust = 0;
const key = n => n === -1 ? 'reel' : films[n].id;
const src = (n, ext) => lang + '/' + key(n) + '.' + ext;
const label = n => n === -1 ? t('reelName') : key(n) + '  ' + films[n][lang];
const promptUrl = id => 'prompts/index.html?lang=' + lang + (id ? '&id=' + id : '');

function render() {
  document.documentElement.lang = lang;
  if ($('#atlas')) $('#atlas').href = 'atlas/index.html?lang=' + lang;
  if ($('#fantasy')) $('#fantasy').href = 'fantasy/index.html?lang=' + lang;
  if ($('#moonbound')) $('#moonbound').href = 'night/index.html?lang=' + lang;
  $('#prompts').href = promptUrl();
  $('#screening').href = 'screening.html?lang=' + lang;
  document.title = 'AI Animation Studio · ' + t('can') + ' ' + t('worlds');
  all('[data-t]').forEach(el => el.textContent = t(el.dataset.t));
  all('[data-lang]').forEach(el => el.setAttribute('aria-pressed', el.dataset.lang === lang));
  for (const [sel, name] of Object.entries({
      '#get': 'get',
      '#exit': 'close',
      '#closeHelp': 'close',
      '#pause': 'pause',
      '#prev': 'previous',
      '#next': 'next',
      '#seek': 'seek'
    })) $(sel).setAttribute('aria-label', t(name));
  $('#stack').replaceChildren(...[29, 21, 0, 19, 30].map((n, i) => {
    const btn = document.createElement('button');
    btn.className = 'poster';
    btn.style.setProperty('--k', i - 2);
    btn.style.setProperty('--a', Math.abs(i - 2));
    btn.innerHTML = '<img alt="' + label(n) + '" src="' + src(n, 'jpg') + '">';
    btn.onclick = () => openFilm(n);
    return btn
  }));
  $('#closeStory').setAttribute('aria-label', t('close'));
  $('#mini').replaceChildren(...['moon', 'shadow'].map((item, i) => {
    const b = document.createElement('button');
    b.innerHTML = '<img src="' + lang + '/' + item + '.jpg" loading="lazy" alt=""><span><em>' + t(i ? 'optics' : 'astro') + '</em><b>' + t(item) + '</b><small>▶ &nbsp; ' + (i ? '0:10' : '0:09') + '</small></span>';
    b.onclick = () => {
      example.showModal();
      story(item, 0)
    };
    return b
  }));
  grid();
}

function grid() {
  $('#tabs').replaceChildren(...t('sets').map((v, i) => {
    const b = document.createElement('button');
    b.textContent = v;
    b.setAttribute('aria-pressed', i === group);
    b.onclick = () => {
      group = i;
      grid();
      $('#tabs button[aria-pressed=true]').focus({
        preventScroll: true
      })
    };
    return b
  }));
  let display = group ? films.slice(group * 10 - 9, group * 10 + 1) : films;
  $('#count').textContent = display.length;
  $('#list').replaceChildren(...display.map(row => {
    let n = Number(row.id),
      b = document.createElement('button');
    b.className = 'tile';
    b.innerHTML = '<img loading="lazy" decoding="async" alt="" src="' + src(n, 'jpg') + '"><i></i><div><span>' + row.id + '</span>' + row[lang] + '</div>';
    b.onclick = () => openFilm(n);
    return b
  }));
}
const active = () => vids.slice(0, dual ? 2 : 1);

function audio() {
  vids.forEach((el, i) => el.muted = i !== sound);
  $('#mute').textContent = sound < 0 ? t('muted') : (dual ? t('voice') + ' ' + (sound ? 'B' : 'A') : t('voice'))
}

function paint() {
  $('#pause').textContent = playing ? '❚❚' : '▶';
  $('#time').textContent = '0:' + String(Math.floor(clock)).padStart(2, '0');
  sr.value = clock
}

function setTime(value) {
  clock = Math.max(0, Math.min(30, value));
  for (const v of active())
    if (v.readyState > 0) v.currentTime = clock;
  paint()
}

function start() {
  if (playing && !loading) {
    const token = rev;
    Promise.all(active().map(v => v.play())).catch(() => {
      if (token === rev) {
        playing = false;
        active().forEach(v => v.pause());
        paint()
      }
    })
  } else active().forEach(v => v.pause());
  paint()
}

function change() {
  const token = ++rev;
  loading = true;
  vids.forEach(v => v.pause());
  $('#status').hidden = true;
  player.classList.toggle('double', dual);
  slots[1].hidden = !dual;
  $('#badge').textContent = dual ? t('compare') : ids[0] === -1 ? t('reelName') : t('watch');
  $('#toggle').textContent = dual ? t('solo') : t('pair');
  $('#srt').href = lang + '/captions.srt';
  $('#srt').download = 'soda-' + lang + '.srt';
  if (!dual && sound === 1) sound = 0;
  if (!dual) {
    vids[1].removeAttribute('src');
    vids[1].removeAttribute('poster');
    vids[1].load()
  }
  audio();
  active().forEach((v, j) => {
    const n = ids[j],
      p = picks[j],
      link = slots[j].querySelector('a[download]'),
      prompt = slots[j].querySelector('.film-prompt');
    p.replaceChildren(...[...(dual ? [] : [-1]), ...films.map((_, i) => i)].map(i => new Option(label(i), i)));
    p.value = n;
    p.setAttribute('aria-label', t('style') + ' ' + (j ? 'B' : 'A'));
    link.href = src(n, 'mp4');
    link.download = 'pixel-explainer-' + key(n) + '-' + lang + '.mp4';
    prompt.href = promptUrl(n < 0 ? '' : key(n));
    prompt.textContent = n < 0 ? t('studio') + ' ↗' : t('filmPrompt');
    prompt.setAttribute('aria-label', t('studio') + ' · ' + label(n));
    v.setAttribute('aria-label', label(n));
    v.poster = src(n < 0 ? 0 : n, 'jpg');
    v.src = link.href;
    v.load();
  });
  paint();
  const ready = () => {
    if (token !== rev || !player.open) return;
    if (active().some(v => v.error)) {
      loading = playing = false;
      $('#status').textContent = t('error');
      $('#status').hidden = false;
      paint();
      return
    }
    if (active().every(v => v.readyState >= 1)) {
      setTime(clock >= 29.98 ? 0 : clock);
      loading = false;
      start();
    } else setTimeout(ready, 40)
  };
  ready()
}

function openFilm(n, pair = false) {
  ids = [n, n === 30 ? 21 : 30];
  clock = 0;
  dual = pair;
  playing = true;
  sound = 0;
  player.showModal();
  change()
}

function toggle() {
  if (clock >= 29.9) setTime(0);
  playing = !playing;
  start()
}

function select(j, n) {
  if (dual && n === ids[1 - j]) ids.reverse();
  else ids[j] = n;
  change()
}

function cycle(delta) {
  select(0, (ids[0] + delta + 31 + (ids[0] === -1 && delta === -1 ? 1 : 0)) % 31)
}

function tick() {
  if (player.open && playing && !loading && !vids[0].seeking) {
    clock = vids[0].currentTime;
    if (vids[0].ended || clock >= 29.99) {
      playing = false;
      clock = 30;
      start()
    } else if (dual && !vids[1].seeking && Math.abs(vids[1].currentTime - clock) > .14 && performance.now() - lastAdjust > 750) {
      vids[1].currentTime = clock;
      lastAdjust = performance.now()
    }
    paint()
  }
  requestAnimationFrame(tick)
}
all('[data-lang]').forEach(b => b.onclick = () => {
  if (lang === b.dataset.lang) return;
  lang = b.dataset.lang;
  render();
  if (player.open) change();
  if (example.open) story(example.dataset.id, extra.currentTime);
  if (location.protocol.startsWith('http')) {
    let url = new URL(location.href);
    url.searchParams.set('lang', lang);
    history.replaceState({}, '', url)
  }
});
$('#reel').onclick = () => openFilm(-1);
$('#compare').onclick = () => openFilm(21, true);
$('#help').onclick = () => $('#instructions').showModal();
$('#closeHelp').onclick = () => $('#instructions').close();
$('#exit').onclick = () => player.close();
player.onclose = () => {
  rev++;
  playing = loading = false;
  vids.forEach(v => {
    v.pause();
    v.removeAttribute('src');
    v.removeAttribute('poster');
    v.load()
  })
};
all('dialog').forEach(b => b.addEventListener('click', e => {
  if (e.target === b) {
    let r = b.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) b.close()
  }
}));
$('#toggle').onclick = () => {
  if (ids[0] === -1) ids[0] = 21;
  if (ids[0] === ids[1]) ids[1] = ids[0] === 30 ? 21 : 30;
  dual = !dual;
  change()
};
picks.forEach((p, j) => p.onchange = () => select(j, Number(p.value)));
$('#prev').onclick = () => cycle(-1);
$('#next').onclick = () => cycle(1);
vids.forEach(v => v.onclick = toggle);
$('#pause').onclick = toggle;
$('#mute').onclick = () => {
  sound = sound < 0 ? 0 : dual && sound === 0 ? 1 : -1;
  audio()
};
sr.oninput = () => setTime(Number(sr.value));
player.onkeydown = e => {
  if (e.code === 'Space' && e.target.tagName !== 'SELECT' && !e.repeat) {
    e.preventDefault();
    toggle()
  }
};
const example = $('#example'),
  extra = $('#example video');

function story(id, at) {
  example.dataset.id = id;
  $('#subject').textContent = t(id === 'moon' ? 'astro' : 'optics');
  extra.src = lang + '/' + id + '.mp4';
  extra.poster = lang + '/' + id + '.jpg';
  extra.currentTime = at;
  extra.play().catch(() => {});
  $('#save .film-prompt').href = promptUrl(id);
  all('#save a[download]').forEach((link, k) => {
    link.href = lang + '/' + id + (k ? '.srt' : '.mp4')
  })
}
$('#closeStory').onclick = () => example.close();
example.onclose = () => {
  extra.pause();
  extra.removeAttribute('src');
  extra.load()
};
render();
tick();
