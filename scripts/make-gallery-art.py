#!/usr/bin/env python3
"""Regenerate the placeholder gallery drawings in assets/work/.

Each sheet is a deterministic technical drawing: blueprint grid, part geometry,
hatched sections, centre lines, dimension chains, callouts, notes and a title
block. Palette follows the site tokens in css/styles.css (signal red accent).

    python scripts/make-gallery-art.py

The gallery itself does not depend on these files - point a work card's <img>
and data-full at a photograph and the drawing is simply unused.
"""
import math, os, textwrap

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "work")
os.makedirs(OUT, exist_ok=True)

BG1, BG2 = "#141A22", "#0A0D12"
GRID, GRID_M = "#1E2732", "#2B3745"
FRAME = "#3A4757"
PART = "#DCE4EE"
PART_DIM = "#93A3B8"
BRAND = "#E14B5A"      # dimension lines and title-block stripe (matches --brand-bright)
STEEL_DIM = "#8CA0B3"
CYAN = "#6FD3E8"
MONO = "'JetBrains Mono','IBM Plex Mono',ui-monospace,monospace"
COND = "'Barlow Condensed','Arial Narrow',sans-serif"

W, H = 1600, 1100
M = 56
TITLE_BOT = 845          # nothing below this except notes / title block
NOTES_X = M + 22
TB_W, TB_H = 560, 182


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def defs():
    return f"""<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0.55" y2="1">
 <stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG2}"/>
</linearGradient>
<pattern id="fine" width="20" height="20" patternUnits="userSpaceOnUse">
 <path d="M20 0H0V20" fill="none" stroke="{GRID}" stroke-width="0.6"/>
</pattern>
<pattern id="coarse" width="100" height="100" patternUnits="userSpaceOnUse">
 <rect width="100" height="100" fill="url(#fine)"/>
 <path d="M100 0H0V100" fill="none" stroke="{GRID_M}" stroke-width="0.9"/>
</pattern>
<pattern id="hatch" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
 <line x1="0" y1="0" x2="0" y2="12" stroke="{PART_DIM}" stroke-width="1" opacity="0.5"/>
</pattern>
<marker id="arw" markerWidth="12" markerHeight="12" refX="10" refY="4" orient="auto">
 <path d="M0 0 L10 4 L0 8 z" fill="{BRAND}"/>
</marker>
<marker id="arwS" markerWidth="12" markerHeight="12" refX="0" refY="4" orient="auto">
 <path d="M10 0 L0 4 L10 8 z" fill="{BRAND}"/>
</marker>
</defs>"""


def head(title, num):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{MONO}">
{defs()}
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#coarse)" opacity="0.7"/>
<rect x="{M}" y="{M}" width="{W-2*M}" height="{H-2*M}" fill="none" stroke="{FRAME}" stroke-width="2"/>
<rect x="{M+10}" y="{M+10}" width="{W-2*M-20}" height="{H-2*M-20}" fill="none" stroke="{FRAME}" stroke-width="0.7" opacity="0.55"/>
<text x="{M+18}" y="{M-18}" fill="{PART_DIM}" font-size="17" letter-spacing="3">WORKING DRAWING &#8212; REF {num}</text>
<text x="{W-M-18}" y="{M-18}" fill="{BRAND}" font-size="17" letter-spacing="4" text-anchor="end">SYMMETRIC MACHINING LTD. &#8212; LANGLEY BC</text>
<text x="{M+22}" y="{M+54}" fill="{PART}" font-family="{COND}" font-size="44" font-weight="600" letter-spacing="2">{esc(title.upper())}</text>
<line x1="{M+22}" y1="{M+72}" x2="{M+230}" y2="{M+72}" stroke="{BRAND}" stroke-width="3"/>"""


def titleblock(num, material, qty, scale="2:1"):
    x, y = W - M - 10, H - M - 10
    rows = [("MATERIAL", material), ("QTY / RUN", qty), ("SCALE", scale),
            ("TOL \u00b1 0.05 mm  |  Ra 1.6", ""), ("DWG No. / REV", f"{num} \u00b7 REV C")]
    s = (f'<g><rect x="{x-TB_W}" y="{y-TB_H}" width="{TB_W}" height="{TB_H}" fill="{BG2}" '
         f'fill-opacity="0.92" stroke="{FRAME}" stroke-width="1.5"/>')
    for i, (k, v) in enumerate(rows):
        ry = y - TB_H + 27 + i * 31
        s += f'<line x1="{x-TB_W}" y1="{ry-21}" x2="{x}" y2="{ry-21}" stroke="{FRAME}" stroke-width="0.6" opacity="0.7"/>'
        s += f'<text x="{x-TB_W+18}" y="{ry}" fill="{PART_DIM}" font-size="15" letter-spacing="1.5">{esc(k)}</text>'
        if v:
            s += f'<text x="{x-18}" y="{ry}" fill="{PART}" font-size="16" text-anchor="end">{esc(v)}</text>'
    s += f'<rect x="{x-TB_W}" y="{y-TB_H}" width="6" height="{TB_H}" fill="{BRAND}"/>'
    s += (f'<text x="{x-TB_W-22}" y="{y-8}" fill="{FRAME}" font-size="14" letter-spacing="2" '
          f'text-anchor="end">PLACEHOLDER RENDER \u2014 NOT FOR MANUFACTURE</text>')
    return s + "</g>"


def notes(lines, bottom=1000, wrap=32):
    out = []
    for l in lines:
        first = l.strip().startswith(("1.", "2.", "3.", "4.", "5."))
        pre = "" if first else "    "
        for j, chunk in enumerate(textwrap.wrap(l.strip(), wrap)):
            out.append(chunk if first or j else pre + chunk)
    lh, pad = 23, 16
    w = 330
    h = len(out) * lh + pad * 2
    y = bottom - h
    s = f'<g><rect x="{NOTES_X}" y="{y}" width="{w}" height="{h}" fill="{BG2}" fill-opacity="0.9" stroke="{FRAME}" stroke-width="1"/>'
    s += f'<rect x="{NOTES_X}" y="{y}" width="4" height="{h}" fill="{BRAND}"/>'
    for i, l in enumerate(out):
        fill = PART if i == 0 else PART_DIM
        s += f'<text x="{NOTES_X+18}" y="{y+pad+16+i*lh}" fill="{fill}" font-size="15">{esc(l)}</text>'
    return s + "</g>"


def dimh(x1, x2, y, label):
    return (f'<g stroke="{BRAND}" stroke-width="1.2" fill="none">'
            f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" marker-start="url(#arwS)" marker-end="url(#arw)"/>'
            f'<line x1="{x1}" y1="{y-9}" x2="{x1}" y2="{y+9}"/><line x1="{x2}" y1="{y-9}" x2="{x2}" y2="{y+9}"/></g>'
            f'<text x="{(x1+x2)/2}" y="{y-12}" fill="{BRAND}" font-size="17" text-anchor="middle">{esc(label)}</text>')


def dimv(y1, y2, x, label):
    return (f'<g stroke="{BRAND}" stroke-width="1.2" fill="none">'
            f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" marker-start="url(#arwS)" marker-end="url(#arw)"/>'
            f'<line x1="{x-9}" y1="{y1}" x2="{x+9}" y2="{y1}"/><line x1="{x-9}" y1="{y2}" x2="{x+9}" y2="{y2}"/></g>'
            f'<text x="{x-14}" y="{(y1+y2)/2}" fill="{BRAND}" font-size="17" text-anchor="middle" '
            f'transform="rotate(-90 {x-14} {(y1+y2)/2})">{esc(label)}</text>')


def ext_v(x1, x2, y):
    return f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{BRAND}" stroke-width="0.7" opacity="0.55"/>'


def ext_h(y1, y2, x):
    return f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{BRAND}" stroke-width="0.7" opacity="0.55"/>'


def center_h(y, x1, x2):
    return f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{BRAND}" stroke-width="1" stroke-dasharray="22 6 4 6" opacity="0.75"/>'


def center_v(x, y1, y2):
    return f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{BRAND}" stroke-width="1" stroke-dasharray="22 6 4 6" opacity="0.75"/>'


def callout(px, py, tx, ty, label, anchor="start"):
    d = 1 if anchor == "start" else -1
    line_end = tx + d * (len(label) * 10 + 16)
    text_x = tx + 8 * d
    return (f'<g><line x1="{px}" y1="{py}" x2="{tx}" y2="{ty}" stroke="{CYAN}" stroke-width="1"/>'
            f'<circle cx="{px}" cy="{py}" r="4" fill="{CYAN}"/>'
            f'<line x1="{tx}" y1="{ty}" x2="{line_end}" y2="{ty}" stroke="{CYAN}" stroke-width="1"/>'
            f'<text x="{text_x}" y="{ty-9}" fill="{CYAN}" font-size="16" text-anchor="{anchor}">{esc(label)}</text></g>')


def gear_path(cx, cy, teeth, r_out, r_root):
    pts = []
    step = 2 * math.pi / teeth
    for i in range(teeth):
        a0 = i * step
        for a, r in [(a0, r_root), (a0 + step * .16, r_out), (a0 + step * .42, r_out), (a0 + step * .58, r_root)]:
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"


def write(name, body):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(body + "\n</svg>\n")
    print("wrote", name)


# ============ 1. helicopter ring gear ============
cx, cy, R = 800, 425, 340
s = head("Helicopter Ring Gear", "SM-1042")
s += f'<path d="{gear_path(cx, cy, 52, R, R-42)}" fill="{BG2}" stroke="{PART}" stroke-width="2.2"/>'
s += f'<circle cx="{cx}" cy="{cy}" r="{R-80}" fill="url(#hatch)" stroke="{PART}" stroke-width="1.2"/>'
s += f'<circle cx="{cx}" cy="{cy}" r="205" fill="{BG1}" stroke="{PART}" stroke-width="2.2"/>'
for i in range(12):
    a = i * 2 * math.pi / 12
    s += f'<circle cx="{cx+233*math.cos(a):.1f}" cy="{cy+233*math.sin(a):.1f}" r="16" fill="{BG1}" stroke="{PART}" stroke-width="1.6"/>'
s += f'<circle cx="{cx}" cy="{cy}" r="233" fill="none" stroke="{BRAND}" stroke-width="0.9" stroke-dasharray="9 6" opacity="0.8"/>'
s += center_h(cy, cx - R - 60, cx + R + 40) + center_v(cx, cy - R - 50, cy + R + 40)
s += dimh(cx - R, cx + R, 840, "\u00d8 462.00")
s += dimh(cx - (R - 42), cx + (R - 42), 795, "ROOT \u00d8 408.00")
s += dimv(cy - 205, cy + 205, 545, "\u00d8 288 H7")
s += ext_v(545, cx - 205, cy - 205) + ext_v(545, cx - 205, cy + 205)
s += callout(cx + 240, cy - 240, cx + 300, 205, "52T MODULE 6, 20\u00b0 PA")
s += callout(cx + 233, cy, cx + 420, cy + 250, "12 \u00d7 \u00d8 34 H7 EQ SP")
s += notes(["NOTES:", "1. CARBURIZE AMS 2759, CORE 30-36 HRC.", "2. GEAR GRIND AGMA Q10 AFTER HT.", "3. DEBUR ALL EDGES 0.4 MAX."])
s += titleblock("SM-1042", "SAE 4140 PH & T", "42 pcs")
write("ring-gear.svg", s)

# ============ 2. forestry head carrier flange ============
cx, cy, R = 760, 470, 300
s = head("Forestry Head Carrier Flange", "SM-2210")
s += f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{BG2}" stroke="{PART}" stroke-width="2.4"/>'
s += f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#hatch)" opacity="0.45"/>'
s += f'<circle cx="{cx}" cy="{cy}" r="135" fill="{BG1}" stroke="{PART}" stroke-width="2.4"/>'
for i in range(8):
    a = math.radians(22.5 + i * 45)
    bx, by = cx + 222 * math.cos(a), cy + 222 * math.sin(a)
    s += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="24" fill="{BG1}" stroke="{PART}" stroke-width="1.8"/>'
    s += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="36" fill="none" stroke="{BRAND}" stroke-width="0.8" stroke-dasharray="6 5" opacity="0.65"/>'
s += f'<circle cx="{cx}" cy="{cy}" r="222" fill="none" stroke="{BRAND}" stroke-width="0.9" stroke-dasharray="10 6" opacity="0.8"/>'
s += center_h(cy, cx - R - 50, cx + R + 50) + center_v(cx, cy - R - 50, cy + R + 50)
s += dimh(cx - R, cx + R, 812, "\u00d8 396.00")
s += dimv(cy - 135, cy + 135, 590, "\u00d8 180 H7")
s += ext_v(590, cx - 135, cy - 135) + ext_v(590, cx - 135, cy + 135)
# section a-a
bx, by, bw, bh = 1180, 330, 150, 300
s += f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="url(#hatch)" stroke="{PART}" stroke-width="2"/>'
s += f'<rect x="{bx}" y="{by+108}" width="{bw}" height="86" fill="{BG1}" stroke="{PART}" stroke-width="1.8"/>'
s += center_h(by + bh / 2, bx - 60, bx + bw + 60)
s += dimv(by, by + bh, bx - 42, "300.00")
s += ext_h(by, by + bh, bx + bw)
s += dimh(bx, bx + bw, by - 26, "95")
s += callout(cx + 95, cy - 95, cx + 250, 215, "\u00d8 180 \u22120.03/\u22120.05")
s += callout(cx + 222, cy - 60, cx + 330, cy + 260, "8 \u00d7 \u00d8 48 THRU")
s += notes(["NOTES:", "1. STRESS RELIEVE AFTER ROUGH.", "2. FLATNESS 0.08 AT SEAL FACE.", "3. MAG-GLO 100% ASTM E1444."])
s += titleblock("SM-2210", "SAE 4140 PH & T", "120 pcs")
write("carrier-flange.svg", s)

# ============ 3. marine propeller shaft ============
C = 460
s = head("Marine Propeller Shaft", "SM-3357")
s += center_h(C, 200, 1470)
s += f'<path d="M260 {C-140} L350 {C-185} L350 {C+185} L260 {C+140} Z" fill="url(#hatch)" stroke="{PART}" stroke-width="2"/>'
s += f'<rect x="350" y="{C-185}" width="150" height="370" fill="url(#hatch)" stroke="{PART}" stroke-width="2"/>'
s += f'<rect x="500" y="{C-92}" width="230" height="184" fill="url(#hatch)" stroke="{PART}" stroke-width="2"/>'
s += f'<rect x="730" y="{C-110}" width="470" height="220" fill="url(#hatch)" stroke="{PART}" stroke-width="2"/>'
s += f'<rect x="1200" y="{C-78}" width="150" height="156" fill="url(#hatch)" stroke="{PART}" stroke-width="2"/>'
s += f'<rect x="830" y="{C-110}" width="280" height="30" fill="{BG1}" stroke="{PART}" stroke-width="1.8"/>'
s += f'<line x1="830" y1="{C-50}" x2="1110" y2="{C-50}" stroke="{PART_DIM}" stroke-width="1.2" stroke-dasharray="8 6"/>'
for i in range(8):
    x = 1208 + i * 18
    s += f'<line x1="{x}" y1="{C-78}" x2="{x}" y2="{C+78}" stroke="{PART_DIM}" stroke-width="0.9" opacity="0.75"/>'
s += dimh(350, 500, 700, "170")
s += dimh(500, 730, 700, "250")
s += dimh(730, 1200, 700, "500")
s += dimh(1200, 1350, 700, "160")
s += dimh(260, 1350, 782, "1 980.00 OVERALL")
s += dimv(C - 185, C + 185, 235, "\u00d8 290 TAPER")
s += ext_v(235, 260, C - 140) + ext_v(350, 235, C + 185)
s += callout(970, C - 95, 900, 250, "KEYWAY 40 x 40 x 620 DIN 6885")
s += callout(615, C - 92, 560, 300, "\u00d8 210 j5 BEARING SEAT")
s += callout(1275, C + 78, 1240, 640, "M140 x 6 UNC", "start")
s += notes(["NOTES:", "1. RUNOUT 0.03 TIR BETWEEN CENTRES.", "2. SEAL JOURNAL CHROME 0.25 mm.", "3. BALANCE ISO 1940 G2.5.", "4. ALL CORNERS R3 MAX."])
s += titleblock("SM-3357", "AISI 316L", "6 pcs", "1:4")
write("propeller-shaft.svg", s)

# ============ 4. hydraulic manifold block ============
bx, by, bw, bh = 660, 230, 620, 420
s = head("Hydraulic Manifold Block", "SM-4418")
s += f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="{BG1}" stroke="{PART}" stroke-width="2.4"/>'
s += f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="url(#hatch)" opacity="0.3"/>'
for i in range(5):
    for j in range(4):
        px, py = bx + 78 + i * 116, by + 68 + j * 94
        r = 27 if (i + j) % 2 == 0 else 17
        s += f'<circle cx="{px}" cy="{py}" r="{r}" fill="{BG2}" stroke="{PART}" stroke-width="1.8"/>'
        s += f'<circle cx="{px}" cy="{py}" r="{r+11}" fill="none" stroke="{BRAND}" stroke-width="0.7" stroke-dasharray="5 4" opacity="0.6"/>'
for j in range(4):
    py = by + 68 + j * 94
    s += f'<line x1="{bx+28}" y1="{py}" x2="{bx+bw-28}" y2="{py}" stroke="{CYAN}" stroke-width="0.9" stroke-dasharray="9 7" opacity="0.45"/>'
s += f'<rect x="{bx+bw-62}" y="{by+bh-62}" width="30" height="30" fill="none" stroke="{PART}" stroke-width="1.6" transform="rotate(45 {bx+bw-47} {by+bh-47})"/>'
s += dimh(bx, bx + bw, 700, "480.00")
s += dimv(by, by + bh, 610, "330.00")
s += ext_h(by, by + bh, bx + bw)
s += callout(bx + 78, by + 68, bx + 40, 190, "16 \u00d7 M22x1.5 PORTS")
s += callout(bx + 420, by + 340, bx + 470, 745, "CROSS-DRILLED \u00d8 12 GALLEY")
s += notes(["NOTES:", "1. PRESSURE TEST 310 bar, 5 min.", "2. PORTS PLUG NPTF, PLATE OFF.", "3. BREAK EDGE 0.5 x 45\u00b0 ALL."])
s += titleblock("SM-4418", "AL 7075-T651", "18 pcs", "1:1")
write("manifold-block.svg", s)

# ============ 5. conveyor sprocket ============
cx, cy, R = 800, 425, 320
s = head("Conveyor Sprocket", "SM-5502")
s += f'<path d="{gear_path(cx, cy, 19, R, R-52)}" fill="{BG2}" stroke="{PART}" stroke-width="2.4"/>'
s += f'<circle cx="{cx}" cy="{cy}" r="205" fill="{BG1}" stroke="{PART}" stroke-width="2"/>'
for i in range(5):
    a = math.radians(-90 + i * 72)
    s += f'<circle cx="{cx+148*math.cos(a):.1f}" cy="{cy+148*math.sin(a):.1f}" r="40" fill="{BG2}" stroke="{PART}" stroke-width="1.8"/>'
s += f'<circle cx="{cx}" cy="{cy}" r="78" fill="{BG2}" stroke="{PART}" stroke-width="2.4"/>'
for i in range(4):
    a = math.radians(45 + i * 90)
    s += f'<circle cx="{cx+62*math.cos(a):.1f}" cy="{cy+62*math.sin(a):.1f}" r="8" fill="{BG1}" stroke="{PART}" stroke-width="1.4"/>'
s += center_h(cy, cx - R - 60, cx + R + 60) + center_v(cx, cy - R - 60, cy + R + 60)
s += dimh(cx - R, cx + R, 840, "OD 368.00")
s += dimh(cx - 287, cx + 287, 795, "PITCH \u00d8 322.60")
s += dimv(cy - 78, cy + 78, 555, "\u00d8 176 H7")
s += ext_v(555, cx - 78, cy - 78) + ext_v(555, cx - 78, cy + 78)
s += callout(cx + 300, cy - 160, cx + 330, 215, "19T, 1\u2033 PITCH ANSI 208B")
s += callout(cx + 148, cy + 109, cx + 400, cy + 290, "\u00d8 176 H7, KEY 5021")
s += notes(["NOTES:", "1. TEETH IND. HARDEN 50-55 HRC.", "2. CHECK WITH GAUGE CHAIN.", "3. BLACK OXIDE FINISH."])
s += titleblock("SM-5502", "C1045 / 4140", "75 pcs")
write("sprocket.svg", s)

# ============ 6. marine shaft bracket weldment ============
s = head("Marine Shaft Bracket Weldment", "SM-6673")
pts = "M620 220 h250 v150 h400 v80 h-400 v150 h-250 v-150 h-130 v-80 h130 z"
s += f'<path d="{pts}" fill="url(#hatch)" stroke="{PART}" stroke-width="2.4"/>'
for px, py in [(745, 295), (745, 495)]:
    s += f'<circle cx="{px}" cy="{py}" r="23" fill="{BG1}" stroke="{PART}" stroke-width="1.8"/>'
for px, py in [(1040, 410), (1200, 410)]:
    s += f'<circle cx="{px}" cy="{py}" r="22" fill="{BG1}" stroke="{PART}" stroke-width="1.8"/>'
    s += f'<circle cx="{px}" cy="{py}" r="32" fill="none" stroke="{BRAND}" stroke-width="0.7" stroke-dasharray="6 5" opacity="0.6"/>'
s += f'<circle cx="745" cy="395" r="14" fill="{BG1}" stroke="{PART}" stroke-width="1.6"/>'
s += f'<line x1="620" y1="220" x2="1270" y2="220" stroke="{PART_DIM}" stroke-width="1" stroke-dasharray="14 6" opacity="0.5"/>'
s += dimh(620, 1270, 700, "720.00 OVERALL")
s += dimv(220, 580, 450, "360.00")
s += ext_h(220, 580, 470)
s += callout(745, 295, 640, 190, "2 \u00d7 \u00d8 52 HARDENED BUSH.")
s += callout(1150, 450, 1060, 752, "6 mm FILLET WELD, ALL ARND")
s += (f'<g stroke="{CYAN}" stroke-width="1.2" fill="none"><line x1="1310" y1="250" x2="1460" y2="250"/>'
      f'<line x1="1310" y1="250" x2="1310" y2="300"/><path d="M1310 250 l24 -15 l24 15"/></g>'
      f'<text x="1360" y="238" fill="{CYAN}" font-size="16">\u25b3 6 mm</text>')
s += notes(["NOTES:", "1. WELD AWS D1.1, BT 2, PT EXAM.", "2. STRESS RELIEVE BEFORE MACHINE.", "3. MACHINE DATUMS A & B ONE SETUP.", "4. GALVANIZE AFTER MACHINING."])
s += titleblock("SM-6673", "SR-450 / ASTM A36", "24 sets", "1:2")
write("weldment-bracket.svg", s)
