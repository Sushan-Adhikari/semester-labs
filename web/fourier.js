// Any closed line is a sum of circles that turn at whole-number speeds.
// Points are pairs [x, y], read as the complex number x + iy.
export function fft(points) {
  const n = points.length;
  if (n === 1) return [points[0].slice()];
  if (n % 2) throw new Error('The number of points must be a power of two');
  const even = fft(points.filter((_, i) => i % 2 === 0)), odd = fft(points.filter((_, i) => i % 2));
  const out = Array(n);
  for (let k = 0; k < n / 2; k++) {
    const c = Math.cos((-2 * Math.PI * k) / n), s = Math.sin((-2 * Math.PI * k) / n);
    const x = odd[k][0] * c - odd[k][1] * s, y = odd[k][0] * s + odd[k][1] * c;
    out[k] = [even[k][0] + x, even[k][1] + y];
    out[k + n / 2] = [even[k][0] - x, even[k][1] - y];
  }
  return out;
}

// The circles, largest first. Speed 0 is the centre and always comes first.
export function circles(points) {
  const n = points.length;
  return fft(points)
    .map(([x, y], k) => ({ speed: k < n / 2 ? k : k - n, radius: Math.hypot(x, y) / n, angle: Math.atan2(y, x) }))
    .sort((a, b) => (b.speed === 0) - (a.speed === 0) || b.radius - a.radius);
}

// Where the arms end at a time between 0 and 1. The last joint is the pen.
export function joints(list, time) {
  let x = 0, y = 0;
  return list.map(({ speed, radius, angle }) => {
    const a = angle + 2 * Math.PI * speed * time;
    x += radius * Math.cos(a); y += radius * Math.sin(a);
    return [x, y];
  });
}

// n points at equal steps along a closed line.
export function resample(line, n) {
  const closed = [...line, line[0]], along = [0];
  for (let i = 1; i < closed.length; i++) along.push(along[i - 1] + Math.hypot(closed[i][0] - closed[i - 1][0], closed[i][1] - closed[i - 1][1]));
  const length = along.at(-1); let i = 1;
  return Array.from({ length: n }, (_, k) => {
    const want = (length * k) / n;
    while (i < along.length - 1 && along[i] < want) i++;
    const f = (want - along[i - 1]) / (along[i] - along[i - 1] || 1);
    return [0, 1].map((d) => closed[i - 1][d] + f * (closed[i][d] - closed[i - 1][d]));
  });
}

// How far the drawing with these circles is from the line: root mean square distance.
export function distance(points, list) {
  const sum = points.reduce((s, [x, y], k) => {
    const [a, b] = joints(list, k / points.length).at(-1);
    return s + (a - x) ** 2 + (b - y) ** 2;
  }, 0);
  return Math.sqrt(sum / points.length);
}
