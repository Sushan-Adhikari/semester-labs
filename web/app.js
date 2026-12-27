import { schedule } from './bank.js';
import { Memory } from './memory.js';
import { circles, joints, resample, distance } from './fourier.js';

const $ = (id) => document.getElementById(id);
const make = (tag, props = {}, ...children) => {
  const { style, ...rest } = props, e = Object.assign(document.createElement(tag), rest);
  for (const [k, v] of Object.entries(style ?? {})) e.style.setProperty(k, v);
  e.append(...children);
  return e;
};
const letter = (i) => String.fromCharCode(65 + (i % 26)) + (i > 25 ? Math.floor(i / 26) : '');
const show = (input) => { input.parentElement.querySelector('output').value = input.value; };
document.querySelectorAll('label input').forEach((i) => { show(i); i.addEventListener('input', () => show(i)); });

// ---------- Bank ----------
const RULES = { fcfs: 'First come, first served', sjf: 'Shortest job first', rr: 'Taking turns (round robin)' };
let customers = [[0, 9], [1, 3], [2, 6], [4, 2]].map(([arrives, needs], id) => ({ id, arrives, needs }));

function listPeople() {
  $('people').replaceChildren(...customers.map((c) => {
    const field = (key, min, max, what) => {
      const input = make('input', { type: 'number', min, max, value: c[key], ariaLabel: `${what} of ${letter(c.id)} in minutes` });
      input.addEventListener('input', () => { if (input.value !== '' && input.checkValidity()) { c[key] = Math.round(+input.value); runBanks(); } });
      input.addEventListener('change', () => { input.value = c[key]; });
      return make('td', {}, input);
    };
    const remove = make('button', { textContent: 'Remove', ariaLabel: `Remove ${letter(c.id)}`, disabled: customers.length === 1 });
    remove.onclick = () => { customers = customers.filter((x) => x !== c); listPeople(); $('add-person').focus(); };
    return make('tr', {}, make('td', {}, make('span', { className: 'chip', textContent: letter(c.id), style: { '--c': `var(--c${c.id})` } })),
      field('arrives', 0, 30, 'Arrival'), field('needs', 1, 20, 'Time needed'), make('td', {}, remove));
  }));
  $('add-person').disabled = customers.length === 6;
  runBanks();
}

function runBanks() {
  const tellers = +$('tellers').value, quantum = +$('quantum').value;
  const runs = Object.keys(RULES).map((rule) => ({ rule, ...schedule(customers, { rule, tellers, quantum }) }));
  const end = Math.max(...runs.map((r) => r.end)), least = Math.min(...runs.map((r) => r.wait));
  const step = [1, 2, 5, 10, 20].find((s) => end / s <= 14);
  $('banks').replaceChildren(...runs.map((r) => make('div', { className: 'result' },
    make('h3', { textContent: RULES[r.rule] }),
    make('p', { className: 'numbers' }, 'Waiting ', make('b', { textContent: `${r.wait.toFixed(1)} min` }),
      ` on average${r.wait === least ? ', the least here' : ''}. First seen after ${r.response.toFixed(1)}, finished after ${r.total.toFixed(1)}.`),
    ...Array.from({ length: tellers }, (_, t) => make('div', { className: 'desk' }, ...r.visits.filter((v) => v.teller === t).map((v) =>
      make('div', { className: 'visit', textContent: letter(v.id), title: `${letter(v.id)} with teller ${t + 1}, minute ${v.from} to ${v.to}`,
        style: { left: `${(100 * v.from) / end}%`, width: `${(100 * (v.to - v.from)) / end}%`, '--c': `var(--c${v.id})` } })))),
    make('div', { className: 'hours', ariaHidden: 'true' }, ...Array.from({ length: Math.floor(end / step) + 1 }, (_, i) =>
      make('span', { textContent: i * step, style: { left: `${(100 * i * step) / end}%` } }))))));
}
$('add-person').onclick = () => {
  const id = [0, 1, 2, 3, 4, 5].find((i) => !customers.some((c) => c.id === i));
  customers = [...customers, { id, arrives: 0, needs: 5 }].sort((a, b) => a.id - b.id); listPeople();
};
$('new-day').onclick = () => {
  let at = 0;
  customers = Array.from({ length: 5 }, (_, id) => ({ id, arrives: id ? (at += Math.floor(Math.random() * 4)) : 0, needs: 1 + Math.floor(Math.random() * 9) }));
  listPeople();
};
$('tellers').addEventListener('input', runBanks); $('quantum').addEventListener('input', runBanks);
listPeople();

// ---------- Memory ----------
const PLACES = { first: ['First fit', 'the first hole that is large enough'], next: ['Next fit', 'goes on from the last place'],
  best: ['Best fit', 'the smallest hole that is large enough'], buddy: ['Buddy system', 'halves blocks, sizes 1, 2, 4, 8 and so on'] };
const EXAMPLE = [8, 10, 15, 16, 8, 'B', 'D', 9, 5, 13];
let strips, programs;

function reset() { strips = Object.keys(PLACES).map((rule) => ({ rule, memory: new Memory(64, rule), refused: null })); programs = 0; }
function open(size) {
  const name = letter(programs++);
  for (const s of strips) s.refused = s.memory.allocate(name, size) < 0 ? { name, size, free: 64 - s.memory.used } : null;
  const no = strips.filter((s) => s.refused).map((s) => (s.rule === 'buddy' ? 'the ' : '') + PLACES[s.rule][0].toLowerCase());
  $('said').textContent = no.length ? `${name} needs ${size}. No room with ${new Intl.ListFormat('en', { type: 'disjunction' }).format(no)}.` : `${name} needs ${size} and fits everywhere.`;
}
function close(name) { strips.forEach((s) => { s.memory.free(name); s.refused = null; }); $('said').textContent = `${name} is closed.`; }

function drawStrips() {
  $('strips').replaceChildren(...strips.map(({ rule, memory: m, refused }) => {
    const largest = Math.max(0, ...m.holes().map((h) => h.size)), [name, how] = PLACES[rule];
    const strip = make('div', { className: 'strip' }, ...m.blocks.map((b) => {
      const button = make('button', { className: 'program', textContent: b.id, title: `Close ${b.id}, ${b.need} cells from ${b.start}`, ariaLabel: `Close ${b.id} in ${name}, ${b.need} cells from ${b.start}`,
        style: { left: `${(100 * b.start) / 64}%`, width: `${(100 * b.size) / 64}%` } });
      if (b.size > b.need) button.append(make('i', { style: { width: `${100 * (1 - b.need / b.size)}%` } }));
      button.dataset.name = b.id;
      return button;
    }));
    const line = make('p', { className: 'numbers' }, `${64 - m.used} cells free, the largest hole has ${largest}.${m.wasted ? ` ${m.wasted} lost inside blocks.` : ''} `);
    if (refused) line.append(make('span', { className: 'no', textContent: `No room for ${refused.name}, ${refused.size} cells.` }));
    return make('div', { className: 'result' }, make('h3', {}, `${name}: ${how}`), line, strip);
  }));
}
const mark = (name) => document.querySelectorAll('.program').forEach((p) => p.classList.toggle('same', p.dataset.name === name));
$('strips').addEventListener('pointerover', (e) => mark(e.target.closest('.program')?.dataset.name));
$('strips').addEventListener('pointerleave', () => mark());
$('strips').addEventListener('focusin', (e) => mark(e.target.dataset.name));
$('strips').addEventListener('click', (e) => { const p = e.target.closest('.program'); if (p) { close(p.dataset.name); drawStrips(); $('add-program').focus({ preventScroll: true }); } });
$('add-program').onclick = () => { open(+$('size').value); drawStrips(); };
$('clear').onclick = () => { reset(); $('said').textContent = 'Memory is empty.'; drawStrips(); };
$('example').onclick = () => { reset(); for (const step of EXAMPLE) typeof step === 'number' ? open(step) : close(step); drawStrips(); };
$('example').click();

// ---------- Fourier ----------
const N = 512, turn = (n, f) => Array.from({ length: n }, (_, i) => f((2 * Math.PI * i) / n, i));
const SHAPES = { // about 2 wide, y down
  Heart: turn(200, (a) => [Math.sin(a) ** 3, -(13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)) / 16]),
  Mountains: [[-1.3, .5], [-.95, -.05], [-.8, .08], [-.45, -.5], [-.3, -.3], [-.2, -.38], [.15, -.85], [.4, -.4], [.5, -.48], [.8, 0], [.95, -.12], [1.3, .5]],
  Star: turn(10, (a, i) => [(i % 2 ? .42 : 1) * Math.sin(a), -(i % 2 ? .42 : 1) * Math.cos(a)]),
  Square: [[-.8, -.8], [.8, -.8], [.8, .8], [-.8, .8]],
};
const board = $('board'), pen = board.getContext('2d');
const still = matchMedia('(prefers-reduced-motion: reduce)');
let points, list, trail, drawing = null, time = 0, playing = !still.matches, last = 0, width = 0, height = 0, visible = true;

// the slider goes up slowly at first: 1 to 512 circles
const amount = () => Math.round(N ** ((+$('count').value - 1) / 99));
function use(line) { points = resample(line, N); list = circles(points); time = 0; choose(); }
function choose() {
  const some = list.slice(0, amount() + 1); // and the centre
  trail = Array.from({ length: N }, (_, k) => joints(some, k / N).at(-1));
  $('count').parentElement.querySelector('output').value = amount() > N - 1 ? N - 1 : amount();
  const off = distance(points, some) * Math.min(width, height) / 2.6;
  $('far').textContent = off < .05 ? 'The drawing is the same as the line.' : `The drawing is about ${off < 10 ? off.toFixed(1) : Math.round(off)} pixels away from the line.`;
  if (!playing) paint();
}
const scale = () => Math.min(width, height) / 2.6;
const path = (line, colour, thick, closed) => {
  pen.beginPath(); line.forEach(([x, y]) => pen.lineTo(x, y)); if (closed) pen.closePath();
  pen.strokeStyle = colour; pen.lineWidth = thick / scale(); pen.stroke();
};
function paint() {
  const s = scale(), dpr = devicePixelRatio;
  pen.setTransform(1, 0, 0, 1, 0, 0); pen.clearRect(0, 0, board.width, board.height);
  pen.setTransform(s * dpr, 0, 0, s * dpr, board.width / 2, board.height / 2); pen.lineJoin = pen.lineCap = 'round';
  if (drawing) return path(drawing, '#fff', 3);
  path(points, '#5d78b8', 1.5, true);
  const some = list.slice(0, amount() + 1), arms = joints(some, time), until = Math.round(time * N);
  if (playing) { path(trail, 'rgb(255 194 51 / .28)', 3, true); path(trail.slice(0, until + 1), '#ffc233', 3); } else path(trail, '#ffc233', 3, true);
  some.slice(1).forEach(({ radius }, i) => {
    if (radius * s < 1.5) return;
    pen.beginPath(); pen.arc(...arms[i], radius, 0, 7); pen.strokeStyle = 'rgb(190 208 250 / .5)'; pen.lineWidth = 1 / s; pen.stroke();
  });
  path(arms, '#fff', 1.6);
  pen.beginPath(); pen.arc(...arms.at(-1), 5 / s, 0, 7); pen.fillStyle = '#fff'; pen.fill();
}
function tick(now) {
  if (playing && visible && points) { if (!drawing) time = (time + Math.min(now - last, 60) / 12000) % 1; paint(); }
  last = now; requestAnimationFrame(tick);
}
const spot = (e) => { const r = board.getBoundingClientRect(); return [(e.clientX - r.left - width / 2) / scale(), (e.clientY - r.top - height / 2) / scale()]; };
board.addEventListener('pointerdown', (e) => { board.setPointerCapture(e.pointerId); drawing = [spot(e)]; paint(); });
board.addEventListener('pointermove', (e) => { if (drawing) { drawing.push(spot(e)); paint(); } });
const finish = () => {
  if (!drawing) return;
  const line = drawing; drawing = null;
  const length = line.reduce((d, p, i) => d + (i ? Math.hypot(p[0] - line[i - 1][0], p[1] - line[i - 1][1]) : 0), 0);
  if (length > .2) use(line); else paint(); // a tap is not a drawing
};
board.addEventListener('pointerup', finish); board.addEventListener('pointercancel', finish);
$('shapes').append(...Object.keys(SHAPES).map((name) => make('button', { textContent: name, onclick: () => use(SHAPES[name]) })));
$('count').addEventListener('input', choose);
const label = () => { $('play').textContent = playing ? 'Pause' : 'Play'; };
$('play').onclick = () => { playing = !playing; label(); paint(); };
new ResizeObserver(() => {
  width = board.clientWidth; height = board.clientHeight;
  board.width = width * devicePixelRatio; board.height = height * devicePixelRatio;
  if (points) choose(); else use(SHAPES.Mountains);
  paint();
}).observe(board);
new IntersectionObserver(([e]) => { visible = e.isIntersecting; }).observe(board);
label(); requestAnimationFrame(tick);
