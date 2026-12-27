// Small experiments for the notes, kept apart from the page so that they can be tested.
import { Memory } from './memory.js';

/** How long everybody waits together when all are there at the start. The first one is waited for by all others. */
export const waiting = (needs) => needs.reduce((sum, n, i) => sum + n * (needs.length - 1 - i), 0);

/** Opens and closes random programs. All rules get the same ones. Returns the share that each rule had to refuse. */
export function trial({ rounds = 200, steps = 120, size = 64, largest = 16, seed = 7 } = {}) {
  let s = seed; const random = () => (s = (s * 48271) % 2147483647) / 2147483647;
  const refused = { first: 0, next: 0, best: 0, buddy: 0 }, rules = Object.keys(refused); let asked = 0;
  for (let r = 0; r < rounds; r++) {
    const memories = rules.map((rule) => new Memory(size, rule)); let open = [];
    for (let i = 0; i < steps; i++) {
      if (random() < open.length / 11) { // the more are open, the sooner one is closed
        const [id] = open.splice(Math.floor(random() * open.length), 1);
        memories.forEach((m) => m.free(id));
      } else {
        const need = 1 + Math.floor(random() * largest); asked++; open.push(i);
        memories.forEach((m) => { if (m.allocate(i, need) < 0) refused[m.rule]++; });
      }
    }
  }
  return { asked, refused: Object.fromEntries(rules.map((k) => [k, refused[k] / asked])) };
}
