<img src="web/logo.svg" width="56" alt="">

# Semester labs

Three small labs to play with. Each one gives the same input to different rules, so you can see what the rule changes.

**[Open it](https://sushan-adhikari.github.io/semester-labs/)**

![A bank queue served in three ways, four strips of memory, and a mountain drawn by turning circles](screenshot.png)

- **Bank queue**: change when customers come and how long they need. See who waits with first come first served, shortest job first, and taking turns. This is how a processor chooses between programs.
- **Memory**: open programs of different sizes, and press one to close it. First fit, next fit, best fit and the buddy system place the same programs, and end up with different holes.
- **Fourier circles**: draw one line. Turning circles draw it again, and the slider sets how many.

## Where it comes from

The first two labs began as my operating systems work at Kathmandu University, in May and June 2024. The original programs are in [`legacy/`](legacy/), with my algorithms and computer graphics labs from the 6th semester. I rebuilt the two for the web in December 2026, and the Fourier lab was new then.

Going through the 2024 programs I found four mistakes. `tests/test_original.py` runs the old code and shows them:

| Program | Mistake |
|---|---|
| Buddy system | Refuses the first program, because address 0 was taken for "no place" |
| Next fit | Forgets where it was, so it is the same as first fit |
| Best fit | Counts all free cells after a place, not the size of the hole |
| Round robin | Never records who was served, so it cannot print the averages |

## What you can find out

- Shortest job first gives the least waiting when everybody is there at the start and there is one teller. Taking turns usually waits longer, but everybody is seen sooner.
- No way of placing programs always wins. For each of the four there is an order of programs in which only that one finds room for the last. The example on the page is one where only best fit does.
- Smooth lines need few circles. Corners need many, because each circle alone is smooth.

## How it works

| | |
|---|---|
| `web/bank.js` | Goes through time minute by minute. New customers join the queue before those whose turn is over |
| `web/memory.js` | Keeps the blocks in order. A buddy block of size *s* starts at a multiple of *s*, so no tree is needed |
| `web/fourier.js` | Puts 512 points along the line and finds the circles with a fast Fourier transform |

## Run it and test it

There is nothing to install or build.

```sh
git clone https://github.com/Sushan-Adhikari/semester-labs.git
cd semester-labs
make serve    # http://localhost:8031
make test     # Node 20 or newer, and Python 3
```

The tests compare the bank with examples worked out by hand and check 600 random ones. They compare 8,000 random memory steps with trying every place, and the transform with its definition.

## Limits

Real systems also pay for switching between programs, do not know how long a program will need, and use pages for most memory. These labs leave that out.

[MIT](LICENSE)
