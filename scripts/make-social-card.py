#!/usr/bin/env python3
"""Compose the social-sharing card (assets/img/social-card.png) from the logo files.

The card re-uses the inverse lockup on its own graphite ground (#16202B) and the
logo's inspection-point dot texture, so the brand sheet and the share image stay
in step. 1200x630 is what Open Graph / Twitter large cards want.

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
DOTS = "#4a5a6b"
CELL = 36                      # one grid cell == the clear-space unit
DOT_R = 2.4
RED = "#e14b5a"
MUTED = "#9aa7b4"
FRAME = "#2b3a4b"

src = open(os.path.join(root, "logo-inverse.svg"), encoding="utf-8").read()

# inner markup of the lockup, without the <svg> wrapper, <title> or ground rect
inner = re.sub(r"^\s*<svg[^>]*>", "", src, flags=re.S)
inner = re.sub(r"</svg>\s*$", "", inner, flags=re.S)
inner = re.sub(r"\s*<title>.*?</title>", "", inner, flags=re.S)
inner = re.sub(r'\s*<rect width="560" height="200" fill="#16202B"/>\s*', "\n", inner, flags=re.I)

# scale the 560x200 lockup to 440 wide and centre it
scale = 440 / 560
lx = (W - 440) / 2
ly = (H - 200 * scale) / 2 - 26

# No card-wide dot field: the mark carries the texture, and a second grid of dots
# would clash with it (and moiré at these scales). A hairline frame keeps the
# crop interesting without competing.

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="{GROUND}"/>
  <rect x="24" y="24" width="{W - 48}" height="{H - 48}" fill="none" stroke="{FRAME}" stroke-width="1"/>
  <g transform="translate({lx:.1f} {ly:.1f}) scale({scale:.4f})">{inner}</g>
  <rect x="{lx:.0f}" y="{ly + 200 * scale + 46:.0f}" width="440" height="3" fill="{RED}"/>
  <text x="{W / 2}" y="{ly + 200 * scale + 104:.0f}" text-anchor="middle"
        font-family="'Helvetica Neue', Helvetica, Arial, sans-serif" font-size="24"
        letter-spacing="3" fill="{MUTED}">SYMMETRICMACHINING.CA &#183; 604-576-2876</text>
</svg>
"""

with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as fh:
    fh.write(svg)
    tmp = fh.name

try:
    subprocess.run(
        ["magick", "-background", "none", tmp, out],
        check=True,
    )
    print("wrote", out)
finally:
    os.unlink(tmp)
