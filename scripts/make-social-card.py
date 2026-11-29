#!/usr/bin/env python3
"""Compose the social-sharing card (assets/img/social-card.png) from the logo files.

The card re-uses the inverse lockup on its own graphite ground (#16202B) so the brand
sheet and the share image stay in step. 1200x630 is what Open Graph / Twitter large
cards want.

The lockup is positioned by its *ink* box, measured from the SVG itself, so the artwork
can be re-cut (the monogram was enlarged to span the full text stack, which widened the
canvas from 560 to 680) without hand-tuning the card layout again.

    python scripts/make-social-card.py [output.png]

Requires ImageMagick with an SVG renderer (rsvg).
"""

import os
import re
import subprocess
import sys
import tempfile

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, "assets", "img", "social-card.png")

W, H = 1200, 630
GROUND = "#16202b"
FRAME = "#2b3a4b"
RED = "#e14b5a"
MUTED = "#9aa7b4"

INK_TARGET_W = 520        # visible lockup width on the card, px
RULE_GAP = 44             # ink bottom -> red rule
RULE_TO_TEXT = 58         # rule -> contact line baseline

src = open(os.path.join(root, "logo-inverse.svg"), encoding="utf-8").read()

vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', src)
if not vb:
    sys.exit("could not read viewBox from logo-inverse.svg")
vb_w, vb_h = float(vb.group(1)), float(vb.group(2))

# inner markup of the lockup: no <svg> wrapper, no <title>, no opaque ground rect
inner = re.sub(r"^\s*<svg[^>]*>", "", src, flags=re.S)
inner = re.sub(r"</svg>\s*$", "", inner, flags=re.S)
inner = re.sub(r"\s*<title>.*?</title>", "", inner, flags=re.S)
inner = re.sub(r'\s*<rect width="[\d.]+" height="[\d.]+" fill="#16202B"/>\s*', "\n", inner, flags=re.I)

tmpdir = tempfile.mkdtemp()
noground = os.path.join(tmpdir, "lockup.svg")
with open(noground, "w", encoding="utf-8") as fh:
    fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vb_w:g} {vb_h:g}" '
             f'width="{vb_w * 3:g}" height="{vb_h * 3:g}">{inner}</svg>')

# Ink box: the %@ escape reports the bounding box of non-background pixels as
# WxH+X+Y. Measured on an alpha-extracted render (so the faint inspection-point
# dots count as ink) at 3x, then converted back to viewBox units.
bbox = subprocess.run(
    ["magick", "-background", "none", noground, "-alpha", "extract",
     "-fuzz", "5%", "-format", "%@", "info:"],
    check=True, capture_output=True, text=True,
).stdout.strip()
m = re.match(r"(\d+)x(\d+)\+(-?\d+)\+(-?\d+)", bbox)
if not m:
    sys.exit(f"could not measure the lockup ink box (got {bbox!r})")
scale_in = vb_w / (vb_w * 3)               # render is 3x viewBox units
ink_w, ink_h = int(m.group(1)) * scale_in, int(m.group(2)) * scale_in
ink_x, ink_y = int(m.group(3)) * scale_in, int(m.group(4)) * scale_in

# centre the whole composition (lockup + rule + contact line) as one block
scale = INK_TARGET_W / ink_w
ink_h_px = ink_h * scale
block_h = ink_h_px + RULE_GAP + RULE_TO_TEXT
tx = (W - INK_TARGET_W) / 2 - ink_x * scale
ty = (H - block_h) / 2 - ink_y * scale

ink_left = (ink_x + tx / scale) * scale            # == (W - INK_TARGET_W) / 2
ink_bottom = (ink_y + ty / scale) * scale + ink_h * scale
rule_y = ink_bottom + RULE_GAP

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="{GROUND}"/>
  <rect x="24" y="24" width="{W - 48}" height="{H - 48}" fill="none" stroke="{FRAME}" stroke-width="1"/>
  <g transform="translate({tx:.2f} {ty:.2f}) scale({scale:.4f})">{inner}</g>
  <rect x="{ink_left:.1f}" y="{rule_y:.1f}" width="{INK_TARGET_W}" height="3" fill="{RED}"/>
  <text x="{W / 2}" y="{rule_y + RULE_TO_TEXT:.1f}" text-anchor="middle"
        font-family="'Helvetica Neue', Helvetica, Arial, sans-serif" font-size="24"
        letter-spacing="3" fill="{MUTED}">SYMMETRICMACHINING.CA &#183; 604-576-2876</text>
</svg>
"""

card = os.path.join(tmpdir, "card.svg")
with open(card, "w", encoding="utf-8") as fh:
    fh.write(svg)

subprocess.run(["magick", "-background", "none", card, out], check=True)
print(f"wrote {out}  (lockup ink {ink_w:.1f}x{ink_h:.1f} units in a {vb_w:g}x{vb_h:g} canvas, "
      f"placed at {scale:.3f}x)")
