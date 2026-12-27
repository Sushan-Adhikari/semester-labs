import { schedule } from './bank.js';
import { Memory } from './memory.js';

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
