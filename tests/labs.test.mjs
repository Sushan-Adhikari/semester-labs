import test from 'node:test';
import assert from 'node:assert/strict';
import { schedule } from '../web/bank.js';
import { Memory } from '../web/memory.js';
import { fft, circles, joints, resample, distance } from '../web/fourier.js';

let seed = 7;
const random = (n) => { seed = (seed * 48271) % 2147483647; return seed % n; };
const people = (...needs) => needs.map((n, i) => ({ id: i, arrives: 0, needs: n }));

test('scheduling: examples worked out by hand', () => {
  assert.equal(schedule(people(24, 3, 3), { rule: 'fcfs' }).wait, 17);                       // 0, 24, 27
  assert.equal(schedule(people(6, 8, 7, 3), { rule: 'sjf' }).wait, 7);                       // 3, 16, 9, 0
  assert.equal(schedule(people(24, 3, 3), { rule: 'rr', quantum: 4 }).wait, 17 / 3);         // 6, 4, 7
});

test('scheduling: 600 random banks keep the rules', () => {
  for (let i = 0; i < 200; i++) {
    const c = Array.from({ length: 1 + random(7) }, (_, id) => ({ id, arrives: random(12), needs: 1 + random(9) }));
    const tellers = 1 + random(3), quantum = 1 + random(4);
    for (const rule of ['fcfs', 'sjf', 'rr']) {
      const { visits, people: p } = schedule(c, { rule, tellers, quantum });
      for (const x of c) {
        const own = visits.filter((v) => v.id === x.id);
        assert.equal(own.reduce((s, v) => s + v.to - v.from, 0), x.needs);
        assert.ok(own.every((v) => v.from >= x.arrives));
        assert.ok(rule === 'rr' ? own.every((v) => v.to - v.from <= quantum) : own.length === 1);
      }
      for (const a of visits) for (const b of visits) if (a !== b && a.from < b.to && b.from < a.to) assert.ok(a.teller !== b.teller && a.id !== b.id);
      // no teller is idle while somebody waits
      for (let t = 0; t < 80; t++) {
        const busy = visits.filter((v) => v.from <= t && t < v.to).length;
        const here = c.filter((x) => x.arrives <= t && visits.some((v) => v.id === x.id && v.to > t)).length;
        assert.equal(busy, Math.min(tellers, here));
      }
      assert.ok(p.every((x) => x.wait >= x.response && x.response >= 0));
    }
  }
});

test('scheduling: with one teller and everybody there at the start, shortest first waits least', () => {
  for (let i = 0; i < 200; i++) {
    const c = people(...Array.from({ length: 6 }, () => 1 + random(9)));
    const wait = (rule) => schedule(c, { rule }).wait;
    assert.ok(wait('sjf') <= wait('fcfs') && wait('sjf') <= wait('rr'));
  }
});

test('memory: the cases the 2024 program got wrong', () => {
  assert.equal(new Memory(64, 'buddy').allocate(1, 8), 0);
  const next = new Memory(64, 'next');
  next.allocate(1, 16); next.allocate(2, 16); next.free(1);
  assert.equal(next.allocate(3, 8), 32);
  const best = new Memory(64, 'best');
  for (const id of [1, 2, 3]) best.allocate(id, 8);
  best.free(2);
  assert.equal(best.allocate(4, 8), 8);
});

test('memory: a buddy block is halved, and joined again', () => {
  const m = new Memory(64, 'buddy');
  assert.deepEqual([m.allocate(1, 5), m.allocate(2, 16), m.allocate(3, 8)], [0, 16, 8]);
  assert.equal(m.allocate(4, 33), -1);
  [1, 2, 3].forEach((id) => m.free(id));
  assert.equal(m.allocate(5, 64), 0);
});

test('memory: 8,000 random steps, compared with trying every place', () => {
  for (const rule of ['first', 'next', 'best', 'buddy']) {
    const m = new Memory(64, rule); let id = 0;
    for (let i = 0; i < 2000; i++) {
      if (m.blocks.length && random(5) < 2) { m.free(m.blocks[random(m.blocks.length)].id); continue; }
      const cells = Array(64).fill(0);
      m.blocks.forEach((b) => cells.fill(1, b.start, b.start + b.size));
      const need = 1 + random(20), size = rule === 'buddy' ? 2 ** Math.ceil(Math.log2(need)) : need;
      const places = [];
      for (let s = 0; s + size <= 64; s += rule === 'buddy' ? size : 1) if (cells.slice(s, s + size).every((c) => !c)) places.push(s);
      const got = m.allocate(++id, need);
      if (!places.length) assert.equal(got, -1); else assert.ok(places.includes(got), rule);
      if (rule === 'first' && places.length) assert.equal(got, places[0]);
      const total = m.blocks.reduce((s, b) => s + b.size, 0) + m.holes().reduce((s, h) => s + h.size, 0);
      assert.equal(total, 64);
    }
  }
});

test('memory: each rule is sometimes the only one with room for the last program', () => {
  const only = { first: [11, 5, 12, 14, 5, 'C', 'D', 10, 11, 16], next: [5, 16, 11, 10, 8, 'D', 'A', 6, 7, 10],
    best: [8, 10, 15, 16, 8, 'B', 'D', 9, 5, 13], buddy: [14, 16, 15, 7, 4, 'C', 'A', 5, 4, 16] };
  for (const [winner, steps] of Object.entries(only)) for (const rule of Object.keys(only)) {
    const m = new Memory(64, rule); let n = 0, start;
    for (const s of steps) if (typeof s === 'string') m.free(s); else start = m.allocate('ABCDEFGH'[n++], s);
    assert.equal(start >= 0, rule === winner, `${winner}'s example with ${rule}`);
  }
});

const line = Array.from({ length: 64 }, () => [random(200) - 100, random(200) - 100]);

test('Fourier: the fast way gives the same as the definition', () => {
  fft(line).forEach(([x, y], k) => {
    let a = 0, b = 0;
    line.forEach(([p, q], t) => { const w = (-2 * Math.PI * k * t) / 64; a += p * Math.cos(w) - q * Math.sin(w); b += p * Math.sin(w) + q * Math.cos(w); });
    assert.ok(Math.hypot(a - x, b - y) < 1e-8);
  });
  assert.throws(() => fft(line.slice(0, 6)));
});

test('Fourier: all circles give the line back, and each one brings it closer', () => {
  const list = circles(line);
  line.forEach(([x, y], k) => { const [a, b] = joints(list, k / 64).at(-1); assert.ok(Math.hypot(a - x, b - y) < 1e-9); });
  let before = Infinity;
  for (let n = 1; n <= 64; n++) { const d = distance(line, list.slice(0, n)); assert.ok(d <= before + 1e-9); before = d; }
});

test('Fourier: a circle needs one circle, and points are spread evenly', () => {
  const round = Array.from({ length: 128 }, (_, k) => [5 + 3 * Math.cos((2 * Math.PI * k) / 128), 3 * Math.sin((2 * Math.PI * k) / 128)]);
  assert.ok(distance(round, circles(round).slice(0, 2)) < 1e-9);
  assert.deepEqual(resample([[0, 0], [4, 0], [4, 4], [0, 4]], 8), [[0, 0], [2, 0], [4, 0], [4, 2], [4, 4], [2, 4], [0, 4], [0, 2]]);
});
