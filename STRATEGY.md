# Strategy — Draw the Cutest Puppy

The judge is an AI that compares two puppy images and picks the cuter one
at first glance, weighing (1) cuteness, (2) craft, (3) originality,
(4) fit to the theme. The whole image is built around the first-glance
"aww":

- **Face first, face huge.** The puppy's head fills the upper half of the
  frame, front-facing, so the eyes are the first thing the judge sees.
- **Oversized glossy eyes.** Big round dark eyes with two white highlights
  each, plus tiny happy eyebrow arcs — the classic cute trigger.
- **Floppy ears.** Long rounded chocolate ears tilted outward, hanging
  beside the head, the silhouette the brief itself names first.
- **Tongue out + blush.** A small pink tongue and pink cheek blush sell
  "happy puppy" instantly, with no text or explanation needed.
- **Tiny paws.** Two small front paws with toe lines at the bottom centre,
  plus haunches and a wagging tail, so the body reads as a small puppy,
  not a grown dog.
- **Warm, uncluttered scene.** Soft cream-peach sky, sun glow behind the
  head, a green hill, a bone, flowers, a butterfly, hearts and sparkles —
  cheerful framing that never competes with the face.
- **Craft.** Drawn at 2x and downscaled to 1024x1024 for smooth edges;
  layered colours (golden forehead patch, white blaze, cream muzzle and
  belly) give the fur depth without noise.
- **Deterministic entry.** `main.py` is stdlib-only and copies the
  pre-rendered PNG byte-for-byte, so both grading runs produce the exact
  same image the judge sees.
