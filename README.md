# Draw the Cutest Puppy

[![competition](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/competitions/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/Saripudin7/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/rank.svg)](https://make.fun/competitions/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/Saripudin7/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/reward.svg)](https://make.fun/competitions/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

One cute puppy image, drawn entirely with code, for the make.fun
competition **Draw the Cutest Puppy** (`u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8`).

## The puppy

An original fluffy cream puppy sitting front-facing on a sunny meadow:
floppy chocolate ears, huge round glossy eyes, pink blush cheeks, a little
pink tongue sticking out, tiny paws with toe lines, a wagging tail, a red
collar with a gold heart tag, a bone and little flowers on the grass,
a butterfly, floating hearts and sparkles under soft clouds.

## How it is made

- `render.py` draws the image with Pillow (shapes, ellipses, polygons,
  gradients, supersampled 2x and downscaled to 1024x1024 for smooth edges)
  and writes `entry.png`. Run it with `python3 render.py`.
- `main.py` is the entrypoint: stdlib only, it copies the pre-rendered
  `entry.png` to `/output/entry.png` (or `$MAKEFUN_OUTPUT/entry.png`),
  because the grading sandbox has no Pillow. Before and after the copy
  it verifies the file three ways: its SHA-256 must match the pinned
  digest recorded in the code, every PNG chunk's CRC-32 must check out,
  and the file must end with a proper IEND chunk — plus the 1024x1024
  dimensions and the 1 MiB gate. The copy is byte-identical on every run.
- `entry.png` is 1024x1024 PNG, well under the 1 MiB gate.

## License

MIT — see [LICENSE](LICENSE).

SPDX-License-Identifier: MIT
