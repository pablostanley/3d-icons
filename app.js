// The icons page. Everything it shows comes from data.json.
const $ = (s, at = document) => at.querySelector(s);
const el = (tag, props = {}, ...kids) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v == null) continue;
    if (k === 'class') e.className = v; else if (k === 'on') for (const n in v) e.addEventListener(n, v[n]); else if (k === 'data') Object.assign(e.dataset, v);
    else if (k in e && k !== 'list') e[k] = v; else e.setAttribute(k, v);
  }
  e.append(...kids.filter(x => x != null)); return e;
};
const svg = (d, cls = '') => { const n = 'http://www.w3.org/2000/svg', s = document.createElementNS(n, 'svg'), p = document.createElementNS(n, 'path'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true'); if (cls) s.setAttribute('class', cls); p.setAttribute('d', d); s.append(p); return s };
const ARROW = 'M12 4v10.500m-4.700-4.500 4.700 4.700 4.700-4.700M5.500 19.500h13';
const calm = matchMedia('(prefers-reduced-motion: reduce)'), mouse = matchMedia('(hover: hover) and (pointer: fine)');
const wait = ms => new Promise(r => setTimeout(r, ms)), frame = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
const EASE = 'cubic-bezier(.45,0,.15,1)';

// how each view faces: turn (right is +) and tilt, in degrees. It's what the turning motion follows
const FACE = { front: [0, 0], left: [-35, 16], right: [35, 16], 'iso-left': [-45, 35], 'iso-right': [45, 35] };
const face = v => FACE[v] || FACE.front;

// every icon has its own address: icon/heart/. Files are always found from the folder this script is in, on any page
const ROOT = new URL('.', import.meta.url).href, pageOf = id => `${ROOT}icon/${id}/`;
const iconAt = (u = location.href) => { const x = new URL(u, location.href), m = x.href.startsWith(ROOT + 'icon/') && /^([^/?#]+)\/?(index\.html)?$/.exec(x.href.slice(ROOT.length + 5).split(/[?#]/)[0]), id = decodeURIComponent(m ? m[1] : x.hash.slice(1)); return ids?.has(id) ? id : null }; // #heart still works too
const path = {
  thumb: (i, v) => `${ROOT}thumbs/${v}/${i}.webp`,
  png: (i, v, s) => `${ROOT}png/${v}/${s}/${i}.png`,
  anim: (i, v, f) => `${ROOT}anim/${v}/${i}.${f}`,
  model: (i, f) => `${ROOT}3d/${f}/${i}.${f}`,
};
const weight = b => b >= 1e9 ? (b / 1e9).toFixed(1).replace('.0', '') + ' GB' : b >= 9.95e5 ? (b / 1e6).toFixed(b < 9.95e6 ? 1 : 0).replace('.0', '') + ' MB' : Math.max(1, Math.round(b / 1e3)) + ' KB';
const says = i => `${i.title} 3D icon${i.look ? ': ' + i.look : ''}`; // for search engines and screen readers
const slug = t => t.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

let D, ids, view, size, wallToys = new Map();
const icon = id => D.icons[ids.get(id)];
const viewTitle = v => D.views.find(x => x.id === v)?.title || v;
const viewName = v => D.packs.find(p => p.title === viewTitle(v))?.id || slug(viewTitle(v)); // for file names, same as in the zips
const pngName = (id, v, s) => `${id}-${viewName(v)}-${s}.png`;

// ---------- pictures ----------
const ready = new Map(); // url -> a promise that the picture is loaded and decoded
const picture = url => { if (!ready.has(url)) { const i = new Image(); i.src = url; ready.set(url, i.decode().then(() => i, e => { ready.delete(url); throw e })) } return ready.get(url) };
const warmed = new Set(), warm = v => { if (warmed.has(v)) return; warmed.add(v); for (const i of D.icons) { const p = new Image(); p.fetchPriority = 'low'; p.src = path.thumb(i.id, v) } };

/** where the picture's weight is, in 0..1, and how much of the frame it fills */
function weigh(img, n = 512) {
  const x = el('canvas', { width: n, height: n }).getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0, n, n);
  const d = x.getImageData(0, 0, n, n).data; let sum = 0, cx = 0, cy = 0;
  for (let j = 0, k = 3; j < n; j++) for (let i = 0; i < n; i++, k += 4) if (d[k]) { sum += d[k]; cx += d[k] * (i + .5); cy += d[k] * (j + .5) }
  return sum ? { x: cx / sum / n, y: cy / sum / n, fill: sum / 255 / n / n } : null;
}
/** the transform that puts one picture exactly on top of another one of the same thing, when both fill the same square */
const match = (a, b) => { if (!a || !b) return 'none'; const s = Math.sqrt(b.fill / a.fill); return `translate(${(b.x - a.x * s) * 100}%, ${(b.y - a.y * s) * 100}%) scale(${s})` };

/** an animated picture, how long one round of it takes, and how to line it up with the still one */
const movies = new Map();
function movie(id, v) {
  const url = path.anim(id, v, 'webp');
  if (!movies.has(url)) movies.set(url, (async () => {
    const r = await fetch(url); if (!r.ok) throw new Error(url);
    const buf = await r.arrayBuffer(), d = new DataView(buf); let ms = 0;
    for (let p = 12; p + 8 <= buf.byteLength;) { const n = d.getUint32(p + 4, true); if (d.getUint32(p) === 0x414E4D46) ms += d.getUint8(p + 20) | d.getUint8(p + 21) << 8 | d.getUint8(p + 22) << 16; p += 8 + n + (n & 1) } // adds up the frames
    const blob = new Blob([buf], { type: 'image/webp' }), first = await createImageBitmap(blob);
    return { blob, ms: ms || 2200, fit: match(weigh(first), weigh(await picture(path.thumb(id, v)))) };
  })().catch(e => { movies.delete(url); throw e }));
  return movies.get(url);
}

// ---------- a toy: one icon that can turn, hop and play its animation ----------
const HOP = k => [
  { transform: 'none', easing: 'ease-in-out' },
  { offset: .17, transform: `scale(${1 + .05 * k},${1 - .07 * k})`, easing: 'cubic-bezier(.2,.6,.4,1)' },
  { offset: .46, transform: `translateY(${-10 * k}%) scale(${1 - .03 * k},${1 + .04 * k})`, easing: 'cubic-bezier(.6,0,.8,.4)' },
  { offset: .74, transform: `scale(${1 + .06 * k},${1 - .07 * k})`, easing: 'ease-in-out' },
  { offset: .88, transform: `translateY(${-1.5 * k}%) scale(${1 - .015 * k},${1 + .02 * k})`, easing: 'ease-in-out' },
  { transform: 'none' }];
class Toy {
  constructor(i, v, lazy, alt) {
    this.icon = i; this.alt = alt; this.view = this.want = v; this.img = this.pic(v, lazy);
    this.body = el('span', { class: 'body' }, this.img); this.el = el('span', { class: 'toy' }, this.body);
  }
  pic(v, lazy) { const p = new Image(); p.alt = this.alt || ''; p.draggable = false; p.width = p.height = 640; if (lazy) p.loading = 'lazy'; p.onerror = () => { p.onerror = null; setTimeout(() => p.src = p.src, 600) }; p.src = path.thumb(this.icon.id, v); return p } // one more try if the connection drops

  async turn(v, o = {}) {
    this.want = v; if (this.busy) return; this.busy = true;
    while (this.want !== this.view) {
      const to = this.want, next = this.pic(to);
      try { await next.decode().catch(() => wait(900).then(() => next.decode())) } catch { this.want = this.view; break }
      if (to !== this.want) continue;
      this.still(); await this.spin(to, next, o); o = { ...o, delay: 0 };
    }
    this.busy = false;
  }
  async spin(to, b, { delay = 0, hop = 1, time = 640 } = {}) {
    const a = this.img, [y0, x0] = face(this.view), [y1, x1] = face(to), dy = y1 - y0, dx = x1 - x0, rot = k => `rotateX(${-dx * k * 1.15}deg) rotateY(${dy * k * 1.15}deg)`;
    const soft = calm.matches, o = { duration: soft ? 180 : time, delay: soft ? 0 : delay, easing: 'cubic-bezier(.5,0,.3,1)', fill: 'both' }, t = (k, op, at) => ({ ...(soft ? {} : { transform: rot(k) }), opacity: op, ...(at == null ? {} : { offset: at }) });
    this.body.append(b);
    const A = a.animate([t(0, 1), t(.51, 1, .51), t(.58, 0, .58), t(1, 0)], o), B = b.animate([t(-1, 0), t(-.55, 0, .45), t(-.47, 1, .53), t(0, 1)], o);
    if (hop && !soft) this.body.animate(HOP(hop), { duration: time * 1.12, delay });
    await Promise.allSettled([A.finished, B.finished]);
    this.img = b; this.view = to; a.remove(); A.cancel(); B.cancel();
  }
  hop(k = 1) { if (!calm.matches && !this.busy && !this.body.getAnimations().length) this.body.animate(HOP(k), { duration: 700 }) }

  async play() { // keeps going round while it's wanted, and always ends where it began
    this.wanted = true; if (this.film || calm.matches) return;
    if (!D || !this.icon.anim?.[this.view]?.webp) return this.hop();
    const me = this.film = {}, v = this.view, gone = () => this.film !== me || this.busy || this.view !== v;
    try {
      await wait(80); if (!this.wanted) { if (this.film === me) this.film = null; return } // just passing by
      const m = await movie(this.icon.id, v); if (gone() || !this.wanted) { if (this.film === me) this.film = null; return }
      const p = new Image(); p.alt = ''; p.className = 'film'; p.style.transform = m.fit; me.url = p.src = URL.createObjectURL(m.blob); me.img = p; await p.decode();
      if (gone()) return;
      this.body.append(p); await frame(); if (gone()) return; this.img.style.visibility = 'hidden';
      const round = () => { me.timer = setTimeout(() => this.wanted ? round() : this.still(), me.told ? m.ms : m.ms - 280); me.told = 1 }; round();
    } catch { if (this.film === me) this.film = null }
  }
  rest() { this.wanted = false }
  still() { const f = this.film; this.film = null; if (!f) return; clearTimeout(f.timer); this.img.style.visibility = ''; frame().then(() => { f.img?.remove(); if (f.url) URL.revokeObjectURL(f.url) }) }
}

/** a bunch of toys that turn to look at the pointer */
function crowd(host, toys, home) {
  let at = null, due = 0, back = 0;
  const has = new Set(D.views.map(v => v.id)), pick = v => has.has(v) ? v : D.views[0].id;
  const toward = (r, x, y) => { const dx = (x - r.left - r.width / 2) / r.width, dy = (y - r.top - r.height / 2) / r.height, side = dx < 0 ? 'left' : 'right'; return pick(Math.abs(dx) < .62 ? 'front' : dy > Math.abs(dx) * .7 ? 'iso-' + side : side) };
  const look = () => { due = 0; if (!at) return; const [x, y] = at; for (const t of toys()) { const r = t.el.getBoundingClientRect(); if (!r.width || r.bottom < -80 || r.top > innerHeight + 80) continue; const v = toward(r, x, y); if (v !== t.want) t.turn(v, { hop: .35, time: 460, delay: Math.min(140, Math.hypot(r.left + r.width / 2 - x, r.top + r.height / 2 - y) * .12) }) } };
  host.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse' || calm.matches) return; clearTimeout(back); at = [e.clientX, e.clientY]; due ||= requestAnimationFrame(look) });
  host.addEventListener('pointerleave', () => { at = null; clearTimeout(back); back = setTimeout(() => { for (const t of toys()) t.turn(home(t), { hop: .35, time: 560, delay: Math.random() * 260 }) }, 900) });
  return { toward, get idle() { return !at } };
}

// ---------- a row of choices: one is on ----------
function chooser(host, { name, label, options, value, onpick, cls = '' }) {
  const pill = el('i', { class: 'pill' }), set = el('fieldset', { class: 'choose ' + cls }, el('legend', { class: 'sr', textContent: label }), pill), inputs = new Map();
  for (const o of options) {
    const input = el('input', { type: 'radio', name, value: o.value, checked: o.value === value, on: { change: () => { place(); onpick(o.value, input) } } }), box = el('label', {}, input, o.img, el('span', { textContent: o.text }));
    inputs.set(String(o.value), { input, box, img: o.img }); set.append(box);
  }
  const place = () => { const on = [...inputs.values()].find(i => i.input.checked && !i.box.hidden); set.classList.toggle('off', !on); if (on) { pill.style.width = on.box.offsetWidth + 'px'; pill.style.height = on.box.offsetHeight + 'px'; pill.style.transform = `translate(${on.box.offsetLeft}px,${on.box.offsetTop}px)` } if (!set.classList.contains('set') && set.offsetWidth) frame().then(() => set.classList.add('set')) };
  host.replaceChildren(set); new ResizeObserver(place).observe(set); document.fonts?.ready.then(place); place();
  return { set, inputs, place, pick(v) { for (const [k, i] of inputs) i.input.checked = k === String(v); place() } };
}
const angleOptions = (pic, px) => D.views.map(v => ({ value: v.id, text: v.title, img: el('img', { alt: '', width: px, height: px, src: pic(v.id), draggable: false }) }));

// ---------- first screen ----------
// what goes where on the big wall, so the colors are well spread. Anything not in here just goes at the end
const ORDER = 'document cloud download calendar event bookmark user trash star settings camera heart rocket bolt bag gift clock coffee chat meeting image shield success failure empty home mail send bulb play arcade bell search folder pencil card lock globe chart pin'.split(' ');
function poster() {
  const grid = $('#poster'), pitch = $('.pitch', grid), rank = i => (ORDER.indexOf(i.id) + 1 || 99), icons = [...D.icons].sort((a, b) => rank(a) - rank(b)); let toys = [], count = 0, seen = true;
  const centre = () => { const r = pitch.getBoundingClientRect(); return [r.left + Math.min(r.width, innerWidth) / 2, r.top + r.height / 2] };
  const group = crowd(grid, () => seen ? toys : [], t => group.toward(t.el.getBoundingClientRect(), ...centre()));
  const build = first => {
    const s = getComputedStyle(grid), n = +s.getPropertyValue('--tiles') || 34; if (n === count) return; count = n;
    for (const t of grid.querySelectorAll('.tile')) t.remove();
    toys = Array.from({ length: n }, (_, k) => {
      const i = icons[k % icons.length], t = new Toy(i, view), a = el('a', { class: 'tile', href: pageOf(i.id), tabIndex: -1, 'aria-hidden': 'true', data: { id: i.id } }, t.el);
      a.addEventListener('pointerenter', () => mouse.matches && t.play()); a.addEventListener('pointerleave', () => t.rest()); a.toy = t; return t;
    });
    grid.append(...toys.map(t => t.el.parentNode));
    const c = centre();
    for (const t of toys) { const r = t.el.getBoundingClientRect(), v = group.toward(r, ...c); t.view = t.want = v; t.img.src = path.thumb(t.icon.id, v);
      if (first && !calm.matches) { const d = Math.hypot(r.left + r.width / 2, r.top + r.height / 2); t.el.style.opacity = 0; Promise.race([t.img.decode().catch(() => {}), wait(1200)]).then(() => { t.el.style.opacity = ''; t.el.animate([{ opacity: 0, transform: 'translateY(-26%) scale(.92,1.05)', easing: 'cubic-bezier(.5,0,.8,.5)' }, { offset: .16, opacity: 1, transform: 'translateY(-24%) scale(.92,1.05)', easing: 'cubic-bezier(.5,0,.8,.5)' }, { offset: .52, opacity: 1, transform: 'scale(1.06,.93)', easing: 'ease-in-out' }, { offset: .76, transform: 'translateY(-2%) scale(.985,1.02)', easing: 'ease-in-out' }, { opacity: 1, transform: 'none' }], { duration: 620, delay: d * .34, fill: 'backwards' }) }) } }
  };
  build(true); addEventListener('resize', () => build());
  new IntersectionObserver(([e]) => seen = e.isIntersecting).observe(grid);
  let last = null; // now and then, one of them does something
  (async () => { for (await wait(1900); ; await wait(1150)) {
    if (!seen || document.hidden || calm.matches || $('#detail').open) { last?.rest(); continue }
    const inView = toys.filter(t => { const r = t.el.getBoundingClientRect(); return t !== last && r.left > -r.width * .4 && r.right < innerWidth + r.width * .4 && r.top > -r.height * .4 && r.bottom < innerHeight + r.height * .4 && !t.el.matches(':hover *') });
    last?.rest(); last = inView[Math.random() * inView.length | 0]; if (!last) continue;
    if (last.icon.anim?.[last.view]?.webp && Math.random() < .7) last.play();
    else if (group.idle && Math.random() < .45) { const t = last, v = D.views[Math.random() * D.views.length | 0].id; t.turn(v, { hop: .8 }).then(() => wait(1800)).then(() => group.idle && t.turn(group.toward(t.el.getBoundingClientRect(), ...centre()), { hop: .5 })) }
    else last.hop(.8);
  } })();
}

// ---------- the wall ----------
function wall() {
  const list = $('#wall'); list.replaceChildren(); // the plain list that was there is for whoever reads the page without running it
  const px = D.sizes.includes(512) ? 512 : D.sizes.at(-1), face = D.icons.find(i => i.id === 'camera') || D.icons[0];
  for (const i of D.icons) {
    const t = new Toy(i, view, true, says(i)), open = el('a', { class: 'open', href: pageOf(i.id), 'aria-label': `Open ${i.title}` }, t.el),
      get = el('a', { class: 'get', download: '', 'aria-label': `Download the ${i.title} PNG`, title: `PNG, ${px} px` }, svg(ARROW)), li = el('li', { class: 'tile', data: { id: i.id } }, open, el('div', { class: 'foot' }, el('span', { textContent: i.title }), get));
    const link = () => { get.href = path.png(i.id, view, px); get.download = pngName(i.id, view, px) }; link(); t.link = link;
    open.addEventListener('pointerenter', () => mouse.matches && t.play()); open.addEventListener('pointerleave', () => t.rest()); open.addEventListener('focus', () => open.matches(':focus-visible') && t.play()); open.addEventListener('blur', () => t.rest());
    t.li = li; t.words = `${i.title} ${i.tags || ''}`.toLowerCase(); wallToys.set(i.id, t); list.append(li);
  }
  const angles = chooser($('#wall-angles'), { name: 'wall-angle', label: 'Angle', cls: 'angles', value: view, options: angleOptions(v => path.png(face.id, v, D.sizes[0]), 32), onpick(v, input) {
    view = v; const r = input.parentNode.getBoundingClientRect(), x = r.left + r.width / 2, y = r.bottom;
    for (const t of wallToys.values()) { t.link(); const b = t.li.getBoundingClientRect(), shown = b.width && b.bottom > -b.height && b.top < innerHeight + b.height; // the turn runs across the wall, starting at the button you pressed
      if (shown) t.turn(v, { delay: Math.hypot(b.left + b.width / 2 - x, b.top + b.height / 2 - y) * .42, hop: 1 }); else { t.want = v; if (!t.busy) { t.still(); t.view = v; t.img.src = path.thumb(t.icon.id, v) } } }
  } });
  for (const [v, o] of angles.inputs) o.box.addEventListener('pointerenter', () => warm(v), { once: true });

  const mark = el('i'); $('#bar').before(mark); new IntersectionObserver(a => $('#bar').classList.toggle('stuck', !a.at(-1).isIntersecting), { root: document, rootMargin: '0px 0px 1000000px' }).observe(mark); // everything below counts as seen, so it also notices when the page jumps right past it

  // search
  const q = $('#q'), none = $('#none'), sad = new Toy(icon('search') || D.icons[0], view); $('#none-toy').append(sad.el);
  let was = '';
  const filter = () => {
    const text = q.value.trim().toLowerCase(), words = text.split(/\s+/).filter(Boolean), shown = t => words.every(w => t.words.split(' ').some(x => x.startsWith(w)) || (w.length > 2 && t.words.includes(w)));
    if (text === was) return; was = text;
    const top = list.getBoundingClientRect().top, under = $('#bar').offsetHeight || $('#wall-angles').offsetHeight; if (top < under) scrollBy({ top: top - under, behavior: 'instant' });
    const before = new Map(); for (const t of wallToys.values()) if (!t.li.hidden) before.set(t, t.li.getBoundingClientRect());
    let n = 0; for (const t of wallToys.values()) { t.li.hidden = !shown(t); n += !t.li.hidden }
    if (!calm.matches) for (const t of wallToys.values()) { if (t.li.hidden) continue; const a = before.get(t), b = t.li.getBoundingClientRect(); for (const x of t.li.getAnimations()) x.cancel();
      if (!a) t.li.animate([{ opacity: 0, transform: 'scale(.86)' }, { opacity: 1, transform: 'none' }], { duration: 320, easing: EASE }); else if (a.left !== b.left || a.top !== b.top) t.li.animate([{ transform: `translate(${a.left - b.left}px,${a.top - b.top}px)` }, { transform: 'none' }], { duration: 420, easing: EASE }) }
    list.classList.toggle('some', !!text); none.hidden = n > 0; if (!n) { $('#none-text').textContent = `Nothing for “${q.value.trim()}”... maybe try another word?`; sad.hop() }
    $('#found').textContent = text ? n === 1 ? '1 icon' : `${n} icons` : '';
  };
  q.addEventListener('input', filter);
  q.addEventListener('keydown', e => { if (e.key === 'Escape' && q.value) { e.preventDefault(); q.value = ''; filter() } });
  $('#none-reset').addEventListener('click', () => { q.value = ''; filter(); q.focus(soft()) });
  addEventListener('keydown', e => { if (e.key === '/' && !e.metaKey && !e.ctrlKey && !$('#detail').open && document.activeElement !== q) { e.preventDefault(); q.focus(soft()); if (q.getBoundingClientRect().top > innerHeight * .5) $('#icons').scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' }) } });
}

// ---------- packs ----------
const GUMROAD = 'https://pablostanley.gumroad.com/l/puffy-3d-icons'; // gumroad.js opens these links in a dialog on the page
function packs() {
  const grid = $('#pack-grid'); grid.replaceChildren();
  const all = D.icons, taste3 = { 'all-png': ['camera'], animated: ['bulb', 'clock', 'gift'] }, at = k => all[(k * 11 + 3) % all.length];
  const link = (p, props, ...kids) => p.bytes ? el('a', { href: ROOT + p.file, download: '', ...props }, ...kids) : el('div', { ...props, class: props.class + ' soon' }, ...kids);
  const meta = p => [p.files ? `${p.files.toLocaleString('en')} files` : '', p.bytes ? weight(p.bytes) : ''].filter(Boolean).join(', ') || 'Not ready yet';
  D.packs.forEach((p, k) => {
    if (k === 0) {
      const toys = all.map(i => new Toy(i, D.views.some(v => v.id === 'left') ? 'left' : view, true)), heap = el('div', { class: 'heap', 'aria-hidden': 'true' }, ...toys.map(t => t.el));
      const box = el('article', { class: 'tile pack-all' }, el('div', { class: 'pack-text' }, el('h3', { textContent: p.title }), el('p', { textContent: p.files ? `${p.files.toLocaleString('en')} files in one zip` : 'One zip' }), p.bytes ? el('a', { class: 'btn', href: GUMROAD }, el('span', { textContent: 'Download' }), el('small', { textContent: weight(p.bytes) })) : el('p', { class: 'quiet', textContent: 'Not ready yet' })), heap);
      grid.append(box); crowd(box, () => toys, () => D.views.some(v => v.id === 'left') ? 'left' : view); return;
    }
    const v = D.views.find(x => x.title === p.title)?.id, three = [0, 1, 2].map(n => icon(taste3[p.id]?.[n]) || at(k * 3 + n)), toys = [];
    const pic = (i, w, cls) => { const t = new Toy(i, w, true); toys.push(t); if (cls) t.el.classList.add(cls); return t.el };
    const taste = p.id === 'all-png' ? el('div', { class: 'taste sizes' }, ...D.sizes.slice(-5).map(() => pic(three[0], view)))
      : el('div', { class: 'taste' + (p.id === '3d' ? ' clay' : '') }, ...three.map(i => pic(i, v || view)));
    taste.setAttribute('aria-hidden', 'true');
    const a = link(p, { class: 'tile pack' }, taste, el('span', { class: 'pack-name' }, el('b', { textContent: p.title }), el('small', { textContent: meta(p) })), p.bytes ? svg(ARROW, 'arrow') : null);
    a.addEventListener('pointerenter', () => toys.forEach((t, n) => setTimeout(() => p.id === 'animated' ? t.play() : t.hop(.7), n * 90))); a.addEventListener('pointerleave', () => toys.forEach(t => t.rest()));
    grid.append(a);
    if (p.id === 'animated') new IntersectionObserver(([e], o) => { clearInterval(o.beat); if (e.isIntersecting) { let n = 0; o.beat = setInterval(() => document.hidden || toys[n++ % toys.length].hop(.9), 620) } }).observe(a);
  });
  const e = D.packs[0], b = $('#get-all'); if (e?.bytes) { b.href = GUMROAD; $('small', b).textContent = weight(e.bytes); b.hidden = false } else { $('.pitch-do').classList.add('only-link'); $('.pitch-do .link').textContent = 'See the packs' }
}

// ---------- one icon, up close ----------
const FORMATS = { webp: ['WebP', 'Best for sites'], gif: ['GIF', 'Works anywhere'], webm: ['WebM', 'Video, not Safari'] /* Safari plays it with a black background */, glb: ['GLB', 'Websites'], blend: ['Blender', 'Change anything'], fbx: ['FBX', 'Other 3D apps'], usdz: ['USDZ', 'iPhone and iPad'], stl: ['STL', '3D printing'] };
const format = f => FORMATS[f] || [f.toUpperCase(), ''];
let viewer, lib, cur = null, angle, mine = false, angles, sizes, from = null, pushed = false, loading = 0;
let keys = false; for (const [n, v] of [['keydown', true], ['pointerdown', false]]) addEventListener(n, () => keys = v, true);
const soft = () => ({ preventScroll: true, focusVisible: keys }); // the blue ring is only for people who use the keyboard
const box = () => $('#detail');
const current = () => icon(cur);

function detail() {
  const d = box(), own = 2048;
  angles = chooser($('#angles'), { name: 'angle', label: 'Camera angle', cls: 'angles', value: view, options: angleOptions(v => path.png(D.icons[0].id, v, D.sizes[Math.min(1, D.sizes.length - 1)]), 48), onpick: v => setAngle(v) });
  for (const [v, o] of angles.inputs) o.input.addEventListener('click', () => { if (mine || angle !== v) setAngle(v) }); // also brings it back after you spin it
  d.addEventListener('click', e => { if (e.detail && e.target.matches('input')) d.focus(soft()) }); // so the arrow keys go back to moving between icons
  sizes = chooser($('#sizes'), { name: 'size', label: 'PNG size in pixels', cls: 'nums', value: size, options: [...D.sizes, own].map(s => ({ value: s, text: String(s) })), onpick: s => { size = s; refresh() } });
  const side = $('#side'), more = () => side.classList.toggle('more', side.scrollHeight - side.scrollTop - side.clientHeight > 6); side.addEventListener('scroll', more, { passive: true }); const ro = new ResizeObserver(more); ro.observe(side); for (const c of side.children) ro.observe(c); // a fade over the list while there's more below
  sizes.own = own; sizes.inputs.get(String(own)).box.classList.add('own');
  d.addEventListener('cancel', e => { e.preventDefault(); leave() });
  d.addEventListener('close', () => { if (cur) leave() }); // when the browser closed it by itself
  $('#close').onclick = leave; $('#prev').onclick = () => step(-1); $('#next').onclick = () => step(1);
  d.addEventListener('keydown', e => { if (e.target.matches('input[type=radio]') || e.metaKey || e.ctrlKey || e.altKey) return; if (e.key === 'ArrowLeft') step(-1); if (e.key === 'ArrowRight') step(1) });
  $('#playing').onclick = () => { viewer.play(!viewer.playing); playState() };
  $('#get-png').addEventListener('click', async e => {
    if (!mine) return; e.preventDefault(); const b = e.currentTarget; if (b.classList.contains('busy')) return; b.classList.add('busy');
    try { save(await viewer.shot(size), `${cur}-my-angle-${size}.png`) } catch (x) { console.error(x); $('#png-note').textContent = 'That one didn\'t work... try a smaller size?' } b.classList.remove('busy');
  });
  $('#get-zip').addEventListener('click', zip);
  addEventListener('popstate', sync); // back and forward
  addEventListener('click', e => { const a = e.target.closest?.('.tile a[href], a.tile[href]'), id = a && !a.download && iconAt(a.href); if (!id || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; e.preventDefault(); from = a.closest('.tile'); pushed = true; history.pushState(null, '', pageOf(id)); sync() });
}
const save = (blob, name) => { const u = URL.createObjectURL(blob), a = el('a', { href: u, download: name }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 60e3) };

function refresh() { // the links follow the icon, the angle and the size
  const i = current(); if (!i) return;
  const own = sizes.inputs.get(String(sizes.own)); own.box.hidden = !mine; own.input.disabled = !mine; if (!mine && size === sizes.own) size = D.sizes.at(-1); sizes.pick(size);
  const p = $('#get-png'); p.href = path.png(i.id, angle, size); p.download = pngName(i.id, angle, size); $('small', p).textContent = `${size} px`;
  $('#own-angle').textContent = mine ? 'Your own' : ''; $('#png-angle').textContent = mine ? 'Your angle' : viewTitle(angle); const note = $('#png-note'); note.hidden = !mine; note.textContent = 'Made in your browser, from your angle.';
  angles.set.classList.toggle('mine', mine); if (mine) { for (const o of angles.inputs.values()) o.input.checked = false; angles.place() } else angles.pick(angle);
  const row = (f, href, name, bytes) => { const [t, who] = format(f); return el('li', {}, el('a', { href, download: name }, el('b', { textContent: t }), el('span', { textContent: who }), el('small', { textContent: weight(bytes) }), svg(ARROW))) };
  const an = Object.entries(i.anim?.[angle] || {}).filter(x => x[1]); $('#anim-part').hidden = !an.length; $('#anim-angle').textContent = viewTitle(angle);
  $('#anim-files').replaceChildren(...an.map(([f, b]) => row(f, path.anim(i.id, angle, f), `${i.id}-${viewName(angle)}.${f}`, b)));
}
function fill(i) {
  $('#d-name').textContent = i.title; $('#canvas').setAttribute('aria-label', `${i.title} in 3D. Drag to spin it`);
  for (const [v, o] of angles.inputs) o.img.src = path.png(i.id, v, D.sizes[Math.min(1, D.sizes.length - 1)]);
  const files = Object.entries(i.files || {}).filter(x => x[1]); $('#model-part').hidden = !files.length;
  $('#model-files').replaceChildren(...files.map(([f, b]) => { const [t, who] = format(f); return el('li', {}, el('a', { href: path.model(i.id, f), download: '' }, el('b', { textContent: t }), el('span', { textContent: who }), el('small', { textContent: weight(b) }), svg(ARROW))) }));
  zipState(); refresh(); $('#still').alt = says(i); document.title = `${i.title} 3D icon: ${D.tail}`;
}
function setAngle(v) {
  angle = v; mine = false; if (viewer && box().classList.contains('live')) viewer.view(v); else still(v); refresh();
}
const still = v => { const s = $('#still'), u = path.thumb(cur, v); picture(u).catch(() => {}).then(() => { if (cur && angle === v && u === path.thumb(cur, v)) s.src = u }) };
const playState = () => { const b = $('#playing'); b.classList.toggle('on', viewer.playing); b.setAttribute('aria-label', viewer.playing ? 'Pause the animation' : 'Play the animation') };

const hint = text => { $('#hint').textContent = text; box().classList.toggle('waiting', text !== DRAG) }, DRAG = 'Drag it to spin';
async function live() { // the picture stays until the 3D model is ready, then the model takes over in the exact same spot
  const me = ++loading, id = cur, d = box(), url = path.model(id, 'glb'), c = $('#canvas'), old = () => me !== loading; d.classList.remove('live', 'waiting');
  const slow = setTimeout(() => old() || hint('Loading the 3D one...'), 900);
  try {
    const early = viewer?.has(url) ? null : fetch(url); early?.catch(() => {}); // the model and the viewer come at the same time
    lib ??= import('./lib/viewer.js?v=9b00d3d2'); const { Viewer } = await lib; await d.opening; if (old()) return;
    if (!viewer) viewer = new Viewer(c, { surface: $('#stage'), onturn: v => { if (v === null && d.classList.contains('live')) { d.classList.add('spun'); /* no need to explain it again */ if (!mine) { mine = true; refresh() } } } });
    viewer.get(url, early); viewer.start(); if (!await viewer.load(url) || old()) return;
    const still = weigh(await picture(path.thumb(id, angle)), 640); if (old()) return;
    const w = c.clientWidth, h = c.clientHeight, q = $('#still').offsetWidth; viewer.view(angle, true); viewer.t = -1.1;
    viewer.cover(still && !calm.matches ? { x: (still.x * q + (w - q) / 2) / w, y: (still.y * q + (h - q) / 2) / h, fill: still.fill * q * q / w / h } : null);
    clearTimeout(slow); hint(DRAG); d.classList.add('live'); $('#playing').hidden = !viewer.len; playState();
    await wait(240); if (old()) return; viewer.settle();
    await wait(700); if (!old() && !navigator.connection?.saveData) for (const by of [1, -1]) { const n = D.icons[(ids.get(id) + by + D.icons.length) % D.icons.length].id; viewer.get(path.model(n, 'glb')).catch(() => {}); picture(path.thumb(n, angle)).catch(() => {}) } // the ones next to it, ready for the arrows
  } catch (e) { console.error(e); if (!old()) { hint('The 3D one didn\'t load, but the files are fine.'); $('#playing').hidden = true } } // the pictures and the downloads still work
  finally { clearTimeout(slow) }
}

// opening, closing and moving between icons all follow the address: #rocket
function sync() { const id = iconAt(); if (id) { if (!location.href.startsWith(pageOf(id))) history.replaceState(null, '', pageOf(id)); if (id !== cur) cur ? change(id, 1) : open(id) } else if (cur) close() }
function leave() { if (pushed) { pushed = false; history.back() } else { history.replaceState(null, '', ROOT); sync() } }
function step(by) { const n = (ids.get(cur) + by + D.icons.length) % D.icons.length, id = D.icons[n].id; history.replaceState(null, '', pageOf(id)); change(id, by) }

/** grows one thing into another, where the browser can */
function morph(do_, marks, name) {
  const set = list => { for (const [e, n] of list) if (e) e.style.viewTransitionName = n }, clear = list => { for (const [e] of list) if (e) e.style.viewTransitionName = '' };
  if (!document.startViewTransition || calm.matches || document.hidden) { do_(); return Promise.resolve() }
  set(marks.before); const root = document.documentElement; root.classList.add('morphing', ...(name ? [name] : []));
  const vt = document.startViewTransition(async () => { await do_(); clear(marks.before); set(marks.after()) });
  return vt.finished.catch(() => {}).then(() => { clear(marks.after()); root.classList.remove('morphing', 'closing') });
}
function open(id) {
  const d = box(), tile = from?.dataset.id === id ? from : null, toy = tile?.toy || (tile && wallToys.get(id)); toy?.still(); from = tile;
  calmStage(); cur = id; angle = toy ? toy.view : view; mine = false; const s = $('#still'); s.src = path.thumb(id, angle); d.classList.remove('live'); fill(icon(id));
  d.opening = morph(async () => { await s.decode().catch(() => {}); d.removeAttribute('open'); /* an icon's own page comes with it open */ d.showModal(); d.scrollTop = $('#side').scrollTop = 0; $('#close').focus(soft()); angles.place(); sizes.place() }, { before: [[tile, 'sheet'], [toy?.el, 'toy']], after: () => [[$('#stage'), 'sheet'], [s, 'toy'], [$('#side'), 'side']] });
  live();
}
function close() {
  const d = box(), id = cur, live = d.classList.contains('live'); loading++; viewer?.stop();
  let tile = from?.dataset.id === id && from.isConnected ? from : wallToys.get(id)?.li; if (tile?.hidden) tile = null;
  const toy = tile?.toy || wallToys.get(id), pic = live ? $('#canvas') : $('#still'); cur = null;
  if (live) { // where the icon will be in its tile, so both pictures stay together on the way there
    const { z, x, y } = viewer.over, w = pic.clientWidth, h = pic.clientHeight, m = Math.min(w, h), k = z * m / $('#still').offsetWidth, set = (n, v) => document.documentElement.style.setProperty(n, v);
    set('--k', k); set('--x0', `${-x / z * 50}%`); set('--y0', `${y / z * 50}%`); set('--x1', `${x / z * k * w / m * 50}%`); set('--y1', `${-y / z * k * h / m * 50}%`);
  }
  const home = (tile?.querySelector('.open') || wallToys.get(id)?.li.querySelector('.open'));
  morph(() => { d.close(); home?.focus(soft()); d.classList.remove('live'); const r = tile?.getBoundingClientRect(); if (r && (r.bottom < 60 || r.top > innerHeight - 60)) tile.scrollIntoView({ block: 'center', behavior: 'instant' }) }, { before: [[$('#stage'), 'sheet'], [pic, 'toy'], [$('#side'), 'side']], after: () => tile ? [[tile, 'sheet'], [toy.el, 'toy']] : [] }, live && 'closing').then(() => toy?.hop(.6));
  document.title = D.title;
}
const calmStage = () => { const s = $('#view3d'); for (const a of s.getAnimations()) a.cancel(); s.offsetWidth; s.classList.remove('cut') };
async function change(id, by) {
  const d = box(), s = $('#still'), stage = $('#view3d'), move = !calm.matches, me = ++loading; cur = id; mine = false; fill(icon(id)); $('#side').scrollTop = 0;
  const url = path.thumb(id, angle), got = picture(url).catch(() => {});
  if (move) await stage.animate([{ transform: 'none', opacity: 1 }, { transform: `translateX(${-by * 48}px)`, opacity: 0 }], { duration: 170, easing: 'cubic-bezier(.5,0,.9,.6)', fill: 'forwards' }).finished;
  await got; if (me !== loading) return;
  stage.classList.add('cut'); d.classList.remove('live', 'waiting'); s.src = url; await s.decode().catch(() => {}); if (me !== loading) return;
  calmStage(); // no fading here, or the last one would show through
  if (move) stage.animate([{ transform: `translateX(${by * 48}px)`, opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 360, easing: 'cubic-bezier(.2,.4,.1,1)' });
  live();
}

// ---------- everything of one icon, zipped right here ----------
let zipping = null;
function zipState(pct) {
  const b = $('#get-zip'), mineToo = zipping === cur; b.classList.toggle('busy', mineToo); b.disabled = !!zipping && !mineToo; b.style.setProperty('--done', mineToo ? pct ?? b.pct ?? 0 : 0); if (pct != null) b.pct = pct;
  $('span', b).textContent = mineToo ? 'Packing it' : 'Download all of it'; $('small', b).textContent = mineToo ? `${Math.round((pct ?? b.pct ?? 0) * 100)}%` : 'one zip';
}
async function zip() {
  if (zipping) return; const i = current(), id = zipping = i.id, b = $('#get-zip'), say = $('#zip-status'), list = [];
  for (const v of D.views) for (const s of D.sizes) list.push({ from: path.png(id, v.id, s), to: `${id}/png/${viewName(v.id)}/${id}-${s}.png`, weight: s * s * .25 + 2e3 });
  for (const v of D.views) for (const [f, n] of Object.entries(i.anim?.[v.id] || {})) if (n) list.push({ from: path.anim(id, v.id, f), to: `${id}/animated/${viewName(v.id)}/${id}.${f}`, weight: n });
  for (const [f, n] of Object.entries(i.files || {})) if (n) list.push({ from: path.model(id, f), to: `${id}/3d/${id}.${f}`, weight: n });
  list.push({ from: ROOT + 'LICENSE.txt', to: `${id}/LICENSE.txt`, weight: 1e3 });
  const total = list.reduce((n, f) => n + f.weight, 0); let done = 0, missed = 0; b.pct = 0; zipState(0); say.textContent = 'Packing it';
  try {
    const { Zip, ZipPassThrough, ZipDeflate } = await import('./lib/fflate.js'), parts = []; let ended;
    const over = new Promise((yes, no) => ended = [yes, no]), z = new Zip((err, chunk, last) => { if (err) return ended[1](err); parts.push(chunk); if (last) ended[0]() });
    const get = async f => { try { const r = await fetch(f.from); if (!r.ok) throw 0; return new Uint8Array(await r.arrayBuffer()) } catch { missed++; return null } };
    const ahead = []; let k = 0; const more = () => { while (ahead.length < 6 && k < list.length) { const f = list[k++]; ahead.push([f, get(f)]) } };
    for (more(); ahead.length; more()) { const [f, job] = ahead.shift(), bytes = await job;
      if (bytes) { const e = /\.(stl|glb)$/.test(f.to) ? new ZipDeflate(f.to, { level: 3 }) : new ZipPassThrough(f.to); z.add(e); e.push(bytes, true) }
      done += f.weight; zipState(Math.min(1, done / total)); if (zipping !== cur) b.pct = done / total }
    if (missed >= list.length - 1) throw new Error('nothing came through');
    z.end(); await over; save(new Blob(parts, { type: 'application/zip' }), `${id}-all.zip`); await wait(500); zipping = null; zipState(); say.textContent = 'The zip is ready';
  } catch (e) { console.error(e); zipping = null; zipState(); $('span', b).textContent = 'That didn\'t work... try again?'; say.textContent = 'That didn\'t work' }
}

// ---------- go ----------
try {
  const r = await fetch(ROOT + 'data.json'); if (!r.ok) throw new Error('data.json ' + r.status); D = await r.json();
  ids = new Map(D.icons.map((i, k) => [i.id, k])); view = D.views.find(v => v.id === 'right')?.id || D.views[0].id; size = D.sizes.includes(512) ? 512 : D.sizes.at(-1);
  const number = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'];
  $('#lead').textContent = `Free PNGs, animations and 3D files, from ${number[D.views.length] || D.views.length} angles.`;
  packs(); poster(); wall(); detail(); sync();
  if (/^#(packs|icons)$/.test(location.hash) && performance.getEntriesByType('navigation')[0]?.type !== 'reload') $(location.hash).scrollIntoView({ behavior: 'instant' }); // the browser jumped there before the icons were in
  const idle = window.requestIdleCallback || (f => setTimeout(f, 800)), later = () => idle(() => D.views.forEach((v, k) => setTimeout(warm, 400 * k, v.id))); // so a turn never has to wait
  document.readyState === 'complete' ? later() : addEventListener('load', later);
} catch (e) { console.error(e); $('#oops').hidden = false; for (const s of ['#bar', '#packs', '#icons-title', '.pitch-do', 'footer']) $(s).hidden = true }
