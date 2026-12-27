// Places blocks in a row of memory cells.
export class Memory {
  constructor(size, rule) { this.size = size; this.rule = rule; this.blocks = []; this.last = 0; }

  holes() {
    const holes = []; let at = 0;
    for (const b of this.blocks) { if (b.start > at) holes.push({ start: at, size: b.start - at }); at = b.start + b.size; }
    if (at < this.size) holes.push({ start: at, size: this.size - at });
    return holes;
  }

  // The start of the new block, or -1 if there is no place.
  allocate(id, need) {
    const size = this.rule === 'buddy' ? 2 ** Math.ceil(Math.log2(need)) : need;
    const start = this[this.rule](size);
    if (start < 0) return -1;
    this.blocks.push({ id, start, size, need });
    this.blocks.sort((a, b) => a.start - b.start);
    this.last = start + size;
    return start;
  }

  free(id) { this.blocks = this.blocks.filter((b) => b.id !== id); }

  first(size) { return this.holes().find((h) => h.size >= size)?.start ?? -1; }

  best(size) {
    const fits = this.holes().filter((h) => h.size >= size);
    return fits.length ? fits.reduce((a, b) => (b.size < a.size ? b : a)).start : -1;
  }

  next(size) { // go on after the last block, and start again at 0 if nothing fits there
    for (const h of this.holes()) {
      const start = Math.max(h.start, this.last);
      if (h.start + h.size - start >= size) return start;
    }
    return this.first(size);
  }

  // A buddy block of size s starts at a multiple of s. Halving a free block, or joining two free
  // halves, is then the same as asking which aligned places are free. Take the smallest free block.
  buddy(size) {
    if (size > this.size) return -1;
    let best = null;
    for (let at = 0; at < this.size;) {
      const block = this.blocks.find((b) => b.start === at);
      if (block) { at += block.size; continue; }
      let free = this.size; // the largest aligned block from here that holds nothing
      while (at % free || this.blocks.some((b) => b.start < at + free && b.start + b.size > at)) free /= 2;
      if (free >= size && (!best || free < best.free)) best = { at, free };
      at += free;
    }
    return best ? best.at : -1;
  }

  get used() { return this.blocks.reduce((sum, b) => sum + b.size, 0); }
  get wasted() { return this.blocks.reduce((sum, b) => sum + b.size - b.need, 0); }
}
