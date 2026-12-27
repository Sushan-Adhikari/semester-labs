import { schedule } from './bank.js';
import { Memory } from './memory.js';
import { trial, waiting } from './trials.js';

const $ = (id) => document.getElementById(id);

/* four customers in a row, whose neighbours can be swapped */
const NEEDS = { A: 9, B: 3, C: 6, D: 2 }; let row = ['A', 'B', 'C', 'D'];
function drawQueue(note = '') {
  const q = $('queue'); q.replaceChildren();
  row.forEach((name, i) => {
    if (i) { const b = document.createElement('button'); b.textContent = '⇄'; b.ariaLabel = `Swap ${row[i - 1]} and ${name}`; b.onclick = () => swap(i); q.append(b); }
    const d = document.createElement('div'); d.textContent = `${name} ${NEEDS[name]}`; d.style.cssText = `flex:${NEEDS[name] + 2} 1 0;--c:var(--c${'ABCD'.indexOf(name)})`; q.append(d);
  });
  const t = row.map((n) => NEEDS[n]), best = waiting([...t].sort((a, b) => a - b)), W = waiting(t);
  $('sum').textContent = `3 × ${t[0]} + 2 × ${t[1]} + 1 × ${t[2]} = ${W} minutes of waiting. ${note}${W === best ? ' No swap can make this smaller.' : ''}`;
}
function swap(i) {
  const [a, b] = [row[i - 1], row[i]], d = NEEDS[b] - NEEDS[a]; [row[i - 1], row[i]] = [b, a];
  drawQueue(`That is ${Math.abs(d)} ${d > 0 ? 'more' : 'less'} than before.`); $('queue').querySelectorAll('button')[i - 1].focus();
}
drawQueue();

/* the length of a turn */
const customers = [[0, 9], [1, 3], [2, 6], [4, 2]].map(([arrives, needs], id) => ({ id, arrives, needs }));
const runs = Array.from({ length: 9 }, (_, i) => schedule(customers, { rule: 'rr', quantum: i + 1 }));
const X = (i) => 50 + i * 45, top = 12, Y = (v) => 225 - (v / top) * 205, line = (key) => runs.map((r, i) => `${i ? 'L' : 'M'}${X(i)} ${Y(r[key]).toFixed(1)}`).join('');
$('turns').innerHTML = [0, 4, 8, 12].map((v) => `<path class="grid" d="M50 ${Y(v)}H410"/><text x="28" y="${Y(v) + 5}">${v}</text>`).join('') + runs.map((_, i) => `<text x="${X(i)}" y="246">${i + 1}</text>`).join('')
  + `<text class="soft" x="230" y="266">minutes per turn</text><path class="wait" d="${line('wait')}"/><path class="seen" d="${line('response')}"/><text class="left" x="300" y="${Y(runs[7].wait) - 14}">waiting</text><text class="left" x="250" y="${Y(runs[4].response) + 32}">first seen</text>`;

/* the same holes for every rule */
const TAKEN = [['A', 0, 5], ['B', 15, 9], ['C', 32, 8], ['D', 49, 6]], NAMES = { first: 'First fit', next: 'Next fit', best: 'Best fit', buddy: 'Buddy' };
const CELLS = [[5, 10], [24, 8], [40, 9], [55, 9]]; // the holes: start and size
$('holes').innerHTML = TAKEN.map(([, at, size]) => `<div class="taken" style="left:${at / 0.64}%;width:${size / 0.64}%"></div>`).join('') + `<div class="mark" style="left:${32 / 0.64}%" title="The last program was placed before here"></div>`;
function place() {
  const need = +$('need').value; $('need').parentElement.querySelector('output').value = `${need} cells`;
  const spots = Object.keys(NAMES).slice(0, 3).map((rule) => {
    const m = new Memory(64, rule); m.blocks = TAKEN.map(([id, start, size]) => ({ id, start, size, need: size })); m.last = 32;
    return { rule, at: m.allocate('N', need) };
  }), refused = spots.every((s) => s.at < 0);
  $('flags').innerHTML = refused ? '' : spots.map(({ rule, at }, i) => `<span style="left:${at / 0.64}%;top:0;height:${28 + i * 32}px">${NAMES[rule]}</span>`).join('');
  const free = CELLS.reduce((s, h) => s + h[1], 0);
  $('holes-say').textContent = refused ? `${free} cells are free, but no hole has ${need} in a row. Nobody finds a place.` : 'First fit takes the first hole. Next fit goes on from the dashed line, where the last program was placed. Best fit looks for the tightest hole.';

  const size = 2 ** Math.ceil(Math.log2(need)), rows = Math.log2(64 / size); let svg = '';
  for (let r = 0; r <= rows; r++) { const s = 64 / 2 ** r, w = 440 / 2 ** r, y = r * (230 / 7); for (let k = 0; k < (r ? 2 : 1); k++) svg += `<rect class="${k ? '' : r === rows ? 'got' : 'cut'}" x="${k * w}" y="${y}" width="${w}" height="31"/>${w > 24 ? `<text x="${k * w + w / 2}" y="${y + 21}">${s}</text>` : ''}`; }
  $('tree').innerHTML = svg; $('tree').setAttribute('viewBox', `0 0 440 ${(rows + 1) * (230 / 7)}`);
  $('tree-say').textContent = `${need} ${need === 1 ? 'cell needs' : 'cells need'} a block of ${size}, after ${rows} ${rows === 1 ? 'cut' : 'cuts'}. ${size - need ? `${size - need} ${size - need === 1 ? 'cell is' : 'cells are'} lost inside.` : 'Nothing is lost.'}`;
}
$('need').oninput = place; place();

/* random days */
let seed = 7;
function days() {
  const { asked, refused } = trial({ seed }), most = 0.3;
  $('refused').innerHTML = Object.entries(refused).map(([rule, p]) => `<dt>${NAMES[rule]}</dt><dd><i class="${rule}" style="width:${(p / most) * 80}%"></i>${(p * 100).toFixed(1)}%</dd>`).join('');
  $('asked').textContent = `Refused, of ${asked.toLocaleString('en-GB')} programs`;
}
$('again').onclick = () => { seed += 1 + Math.floor(Math.random() * 1e6); days(); }; days();
