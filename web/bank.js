// A bank with a few tellers: the picture our 2024 programs used for CPU scheduling.
// Time moves in whole minutes. customers: [{ id, arrives, needs }]
export function schedule(customers, { rule, tellers = 1, quantum = 2 }) {
  const left = new Map(customers.map((c) => [c.id, c.needs]));
  const arriving = [...customers].sort((a, b) => a.arrives - b.arrives); // stable: ties keep their order
  const queue = [], desks = Array(tellers).fill(null), visits = [];
  let time = 0;
  while (arriving.length || queue.length || desks.some(Boolean)) {
    while (arriving.length && arriving[0].arrives <= time) queue.push(arriving.shift());
    desks.forEach((visit, i) => {            // who is done, and whose turn is over
      if (!visit || visit.to > time) return;
      desks[i] = null;
      if (left.get(visit.customer.id) > 0) queue.push(visit.customer); // behind those who just came
    });
    desks.forEach((visit, i) => {
      if (visit || !queue.length) return;
      let next = 0;
      if (rule === 'sjf') queue.forEach((c, j) => { if (c.needs < queue[next].needs) next = j; });
      const [customer] = queue.splice(next, 1);
      const length = rule === 'rr' ? Math.min(quantum, left.get(customer.id)) : left.get(customer.id);
      left.set(customer.id, left.get(customer.id) - length);
      desks[i] = { customer, teller: i, from: time, to: time + length };
      visits.push(desks[i]);
    });
    time++;
  }
  const people = customers.map((c) => {
    const own = visits.filter((v) => v.customer.id === c.id);
    const start = Math.min(...own.map((v) => v.from)), end = Math.max(...own.map((v) => v.to));
    return { id: c.id, response: start - c.arrives, wait: end - c.arrives - c.needs, total: end - c.arrives };
  });
  const mean = (key) => people.reduce((sum, p) => sum + p[key], 0) / (people.length || 1);
  return {
    visits: visits.map(({ customer, ...v }) => ({ id: customer.id, ...v })),
    people, end: Math.max(0, ...visits.map((v) => v.to)),
    response: mean('response'), wait: mean('wait'), total: mean('total'),
  };
}
