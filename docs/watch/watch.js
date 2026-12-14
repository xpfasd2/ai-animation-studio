'use strict'

const $ = selector => document.querySelector(selector)
const video = $('#video')
const queue = $('#list')
const input = $('#find')
const sound = $('#sound')
const params = new URLSearchParams(location.search)
let language = params.get('lang') === 'zh' ? 'zh' : 'en'
let film = FILMS.find(f => f.id === params.get('id')) || FILMS[0]
let auto = params.get('auto') !== '0'
let revision = 0
let waitingAt = 0

const labels = {
  prev: ['Previous film', '上一支'],
  next: ['Next', '下一支'],
  auto: ['Auto-next', '自动连播'],
  prompt: ['View prompt', '查看提示词'],
  prompts: ['All prompts', '系列提示词'],
  download: ['Save MP4', '下载 MP4'],
  playlist: ['Playlist', '播放列表'],
  search: ['Title or number', '搜索片名或编号'],
  empty: ['No matches', '没有匹配的影片'],
  sound: ['Turn on sound', '开启声音'],
  retry: ['Retry playback', '重新加载'],
  fantasy: ['Fantasy Express', '幻境列车'],
  night: ['Moonbound', '奔月计划'],
  soda: ['Science', '趣味科普']
}
const tr = key => labels[key][language === 'zh' ? 1 : 0]
const series = f => f.id === 'R2' ? 'night' : +f.id >= 40 ? 'fantasy' : +f.id >= 31 ? 'night' : 'soda'
const source = f => f[language + 'Path']
const cover = f => source(f).replace(f.id === 'R1' ? 'reel.mp4' : '.mp4', f.id === 'R1' ? '00.jpg' : '.jpg')
const link = f => '?id=' + f.id + '&lang=' + language + '&auto=' + Number(auto)
const time = seconds => Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2, '0')

function updateUrl() {
  // A local file viewer can forbid rewriting the address. Playback still works.
  try { history.replaceState(null, '', link(film)) } catch {}
}
function updateLanguage() {
  document.documentElement.lang = language === 'zh' ? 'zh-CN' : 'en'
  for (const el of document.querySelectorAll('[data-i]')) el.textContent = tr(el.dataset.i)
  for (const btn of document.querySelectorAll('[data-lang]')) {
    btn.setAttribute('aria-pressed', btn.dataset.lang === language)
  }
  $('#prev').setAttribute('aria-label', tr('prev'))
  sound.setAttribute('aria-label', tr('sound'))
  sound.title = tr('sound')
  $('#prev').title = tr('prev') + ' (←)'
  $('#next').title = tr('next') + ' (→)'
  queue.setAttribute('aria-label', tr('playlist'))
  input.placeholder = tr('search')
  input.setAttribute('aria-label', tr('search'))
}

// Keep one video element so volume, mute, full-screen and inline playback
// survive advancing through the queue and changing the language.
async function start(token) {
  try {
    await video.play()
  } catch (err) {
    if (token !== revision || err.name !== 'NotAllowedError' || video.muted) return
    // Browsers commonly allow silent playback on arrival from a README link.
    video.muted = true
    sound.hidden = false
    try { await video.play() } catch {
      // Data-saving modes can block even muted starts. Keep native play available.
      if (token === revision) {
        video.muted = false
        sound.hidden = true
      }
    }
  }
}

function updateQueue() {
  const position = FILMS.indexOf(film) + 1
  for (const row of queue.children) {
    row.setAttribute('aria-current', row.dataset.id === film.id)
  }
  const selected = queue.querySelector('[aria-current=true]')
  const filtering = Boolean(input.value.trim())
  const total = filtering ? queue.querySelectorAll('a:not([hidden])').length : position
  $('#count').textContent = total + ' / ' + FILMS.length
  $('#jump span').textContent = position + '/' + FILMS.length
  $('#jump').setAttribute('aria-label', tr('playlist') + ' ' + position + '/' + FILMS.length)
  $('#empty').hidden = total !== 0
  if (selected && !filtering && queue.scrollHeight > queue.clientHeight) {
    const top = selected.getBoundingClientRect().top - queue.getBoundingClientRect().top
    if (top < 0 || top + selected.offsetHeight > queue.clientHeight) {
      queue.scrollTop += top - 4
    }
  }
}

function load(next, position = 0, playing = true) {
  const token = ++revision
  film = next
  const group = series(film)
  const reel = film.id === 'R1' || film.id === 'R2'
  const folder = group === 'soda' ? '' : group + '/'
  document.title = film[language] + ' · AI Animation Studio'
  $('h1').textContent = film[language]
  $('#id').textContent = '#' + film.id
  $('#gallery span').textContent = tr(group)
  $('#gallery').href = '../' + folder + 'index.html?lang=' + language
  $('#prompt span').textContent = tr(reel ? 'prompts' : 'prompt')
  $('#prompt').href = '../prompts/index.html?lang=' + language + (reel ? '&series=' + group : '&id=' + film.id)
  $('#download').href = source(film)
  $('#download').download = film.id + '-' + language + '.mp4'
  $('#retry').hidden = true
  $('#glow').style.backgroundImage = 'url("' + cover(film) + '")'
  updateUrl()
  updateQueue()

  video.pause()
  video.poster = cover(film)
  video.setAttribute('aria-label', film[language])
  waitingAt = position
  video.onloadedmetadata = () => {
    if (token !== revision) return
    if (position) video.currentTime = Math.min(position, video.duration - .05)
    waitingAt = 0
  }
  video.src = source(film)
  video.load()
  if (playing) start(token)
}

function step(direction) {
  const index = (FILMS.indexOf(film) + direction + FILMS.length) % FILMS.length
  load(FILMS[index])
}
function filter() {
  const word = input.value.trim().toLowerCase().replace(/^#/, '')
  for (const row of queue.children) row.hidden = !row.dataset.index.includes(word)
  updateQueue()
}

function buildList() {
  const rows = FILMS.map(f => {
    const row = document.createElement('a')
    row.href = link(f)
    row.dataset.id = f.id
    row.dataset.index = [f.id, f.en, f.zh, ...labels[series(f)]].join(' ').toLowerCase()
    const image = new Image()
    image.alt = ''
    image.loading = 'lazy'
    image.src = cover(f)
    const title = document.createElement('b')
    title.textContent = f[language]
    const sub = document.createElement('small')
    sub.textContent = '#' + f.id + ' · ' + tr(series(f))
    title.append(sub)
    const length = document.createElement('time')
    length.textContent = time(f.seconds)
    row.append(image, title, length)
    row.onclick = e => {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return
      e.preventDefault()
      input.value = ''
      for (const item of queue.children) item.hidden = false
      load(f)
      if (window.matchMedia('(max-width: 700px)').matches) window.scrollTo(0, 0)
    }
    return row
  })
  queue.replaceChildren(...rows)
  filter()
}

for (const btn of document.querySelectorAll('[data-lang]')) {
  btn.onclick = () => {
    if (language === btn.dataset.lang) return
    language = btn.dataset.lang
    const position = waitingAt || video.currentTime
    const playing = !video.paused
    updateLanguage()
    buildList()
    load(film, position, playing)
  }
}
function toggleAuto() {
  auto = !auto
  $('#auto').setAttribute('aria-checked', auto)
  Array.from(queue.children).forEach((row, i) => { row.href = link(FILMS[i]) })
  updateUrl()
}
function unmute() {
  if (!video.volume) video.volume = 1
  video.muted = false
  if (video.paused) start(revision)
}
video.onvolumechange = () => { if (!video.muted) sound.hidden = true }
video.onended = () => { if (auto) step(1) }
video.onerror = () => {
  if (!video.error) return
  sound.hidden = true
  $('#retry').hidden = false
}
$('#retry').onclick = () => load(film)
sound.onclick = unmute
$('#prev').onclick = () => step(-1)
$('#next').onclick = () => step(1)
$('#auto').onclick = toggleAuto
$('#jump').onclick = () => {
  input.value = ''
  filter()
  $('section').scrollIntoView()
}
input.oninput = filter
window.addEventListener('keydown', e => {
  if (e.altKey || e.ctrlKey || e.metaKey || e.target === input || e.target === video) return
  if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
    e.preventDefault()
    step(e.key === 'ArrowLeft' ? -1 : 1)
  } else if (e.key === '/') {
    e.preventDefault()
    input.focus()
  } else if (e.key === 'm' || e.key === 'M') {
    video.muted = !video.muted
  } else if (e.code === 'Space' && !e.target.closest('a, button')) {
    e.preventDefault()
    if (video.paused) start(revision)
    else video.pause()
  }
})

$('#auto').setAttribute('aria-checked', auto)
updateLanguage()
buildList()
load(film)
