# Symmetric Machining Ltd. — website redesign

A modernised, hand-built static site for <https://symmetricmachining.ca/> plus an archived
copy of the site it replaces. No build step, no framework, no dependencies: open the files
with any static server (or double-click `index.html`).

```
.
├── index.html              Home: hero, services, capabilities, industries, process, work teaser, contact
├── gallery.html            Gallery of work: industry filters + detail lightbox
├── 404.html                Branded not-found page served by GitHub Pages
├── robots.txt, sitemap.xml Absolute URLs injected at build time
├── .nojekyll               Tells Pages to serve the files as-is (no Jekyll processing)
├── css/styles.css          Design system (tokens, components, responsive, reduced-motion)
├── js/main.js              Nav, scroll reveal, counters, filters, lightbox, mailto inquiry form
├── assets/
│   ├── favicon.svg
│   ├── img/                Hero, video poster (responsive jpg + webp) and the shop photographs
│   └── work/               Six placeholder "working drawings" for the gallery
├── scripts/
│   ├── build.sh            Assembles the deployable bundle into _site/
│   ├── check-site.py       Markup + internal link validation (gates the deploy)
│   ├── make-gallery-art.py Regenerates the placeholder gallery drawings
│   └── make-social-card.py Composes assets/img/social-card.png from logo-inverse.svg
├── logo*.svg               Brand lockups, marks and favicons (see "Brand assets")
├── .github/workflows/deploy.yml   Build + publish to GitHub Pages
└── original/               Archived copy of the previous live site (see original/ARCHIVE.md)
```

## Preview and build locally

```bash
python3 -m http.server 8099                 # serve the source tree
python3 scripts/check-site.py --allow-tokens # validate markup + internal links
bash scripts/build.sh                        # assemble _site/
python3 -m http.server -d _site 8088         # serve exactly what gets deployed
```

`original/` is the archive and is never published — `scripts/build.sh` copies only the
allow-listed pages, `css/`, `js/` and `assets/` into `_site/`.

## Deploying to GitHub Pages

The workflow is in place; two one-time settings are needed, both on github.com (I have not
changed any GitHub settings).

1. **Push the site**

   ```bash
   git add .nojekyll robots.txt sitemap.xml 404.html index.html gallery.html \
           css js assets scripts .github .gitignore README.md
   git commit -m "Rebuild site with modern industrial design + Pages deploy"
   git push -u origin main
   ```

2. **Turn on the Actions build**: repository **Settings → Pages → Build and deployment →
   Source: GitHub Actions**. Without this, `actions/configure-pages` fails with a message
   telling you to switch the source.

3. Done. Every push to `main` (and any manual **Deploy site to GitHub Pages → Run workflow**
   run from the Actions tab) runs:

   | Step | What it does |
   | --- | --- |
   | `check` job | `scripts/check-site.py` — tag balance, internal links, missing metadata, leftover build tokens |
   | Configure Pages | `actions/configure-pages` — reports the base path / URL the site will live at |
   | Assemble `_site` | `scripts/build.sh` — allow-listed copy + `__BASE__` / `__SITE_URL__` substitution |
   | Validate built copy | the same checks, run strictly against what is about to be published |
   | Upload + deploy | `actions/upload-pages-artifact` → `actions/deploy-pages` |

   The live URL appears in the deployment job summary and under **Deployments → github-pages**.
   A failed check blocks the deploy, so a broken link cannot reach production.

   `robots.txt` and `sitemap.xml` are filled in automatically from wherever Pages reports it
   will serve the site (project path or custom domain). To force a specific host — for example
   the production domain while the site still lives on `github.io` — define a repository Actions
   **variable** named `SITE_URL`.

### Project path vs custom domain

All page links are relative (`./gallery.html`, `./assets/…`), so the site works at
`https://coryalder.github.io/sym/` without changes. The one exception is `404.html`, which
Pages serves for unmatched URLs at unknown depth: `scripts/build.sh` rewrites its `__BASE__`
link tokens to the real base path, taken from `actions/configure-pages`, so it is correct in
either hosting mode. `__SITE_URL__` in `robots.txt` / `sitemap.xml` (and the canonical/OG
metadata, which is currently written for the production domain) is filled from the Pages base
URL reported by Actions — update the two `canonical`/`og:url` pairs in `index.html` and
`gallery.html` if the site will live only on the `github.io` URL.

### Using symmetricmachining.ca

1. Create a file named `CNAME` in the repository root containing exactly:
   `symmetricmachining.ca` — the build copies it into the bundle, and Pages shows the domain
   under Settings → Pages.
2. DNS at the domain registrar/mail host:
   ```
   A     @     185.199.108.153
   A     @     185.199.109.153
   A     @     185.199.110.153
   A     @     185.199.111.153
   AAAA  @     2606:50c0:8000::153   (optional, with the A records)
   CNAME www   coryalder.github.io.
   ```
3. Enable **Enforce HTTPS** in Settings → Pages once the certificate is issued, then cut over
   the MX/SPF records separately if mail is hosted with the current provider — email DNS is
   independent of the web records and should not be changed to move the site.

### Notes

* `.nojekyll` stops Pages from running Jekyll, so files are served byte-for-byte (and the
  deploy stays fast).
* `_site/` is git-ignored; it is generated by the build, never committed.
* `scripts/`, `original/`, the `*-preview.png` review sheets and `concepts/` stay in the
  repository but out of the published bundle. The brand files listed under "Brand assets" are
  copied in by name — including `logo.svg`, which is the lockup a printed page gets.
* **Action versions**: the workflow uses the Node 24 majors — `checkout@v7`, `setup-python@v7`,
  `configure-pages@v6`, `upload-pages-artifact@v5`, `deploy-pages@v5`. Do not send
  `deploy-pages` back to v4: the artifact client bundled in v4 predates GitHub's Actions
  artifact-storage move, so it looks in the wrong place and the deploy fails with *"No artifacts
  named github-pages were found for this workflow run"* — even though
  `upload-pages-artifact` reported success and the artifact is listed on the run. Keep
  `upload-pages-artifact` and `deploy-pages` moving together when Dependabot bumps them.
* To preview the Pages-style subpath layout locally: `BASE_PATH=/sym SITE_URL=https://coryalder.github.io/sym bash scripts/build.sh`.

## Design direction

Industrial and precise rather than corporate: graphite surfaces, hairline rules, blueprint
grids, and a single red accent driven by the brand files below. Condensed uppercase display
type sits over a neutral body face.

| Token | Value | Use |
| --- | --- | --- |
| `--ink-900 / -800 / -700` | `#070a0e … #11161d` | page and panel surfaces |
| `--paper` | `#eef1f5` | light bands (capabilities, contact) |
| `--brand` | `#c8102e` | the lockup's red: fills, rules, hazard stripes, drawing dimensions |
| `--brand-bright` | `#e85564` | accent text and focus rings on dark (the logo's `#E14B5A` lifted one step for AA) |
| `--brand-hover` / `--brand-deep` | `#a80d26` / `#9c0d24` | button hover / accents on light bands |
| `--ink-600` | `#16202b` | panels — the graphite ground of `logo-inverse.svg` |
| `--f-display` | Barlow Condensed | headings, buttons, stat numbers |
| `--f-body` | Inter | copy |
| `--f-mono` | JetBrains Mono | micro-labels, dimensions, spec tables |

Red is used as an accent only: white text on `--brand` clears 4.7:1, and buttons *darken* on
hover (lightening a saturated red would drop white label text below 4.5:1).

Fonts load from Google Fonts with local fallback stacks in each token, so the layout survives
an offline machine.

Accessibility and craft details included: skip link, keyboard-operable gallery lightbox
(`←` / `→` / `Esc`, focus is trapped and restored), `aria-pressed` filter buttons, visible
focus rings, `prefers-reduced-motion` fallback that disables reveals and counters, semantic
landmarks, `LocalBusiness` JSON-LD, responsive `picture`/`srcset` hero, and print styles.

## The inquiry form

There is no back end, deliberately. Submitting composes a pre-filled email to
`symmetricmachining@shaw.ca` (subject, name, company, contact details, service, job notes) in
the visitor's own mail client, so drawings can be attached and nothing is stored on the site.
If a form service is preferred later, point the `<form>` at its endpoint and delete the
`data-inquiry-form` handler in `js/main.js`.

## Gallery placeholders — replacing them with real photos

The six entries in `assets/work/` are **generated technical renders**, not photographs of real
jobs, and the gallery says so on-page. Each is a plain SVG drawing (part geometry, dimensions,
notes, title block) produced from the script pattern below; regenerate or replace them freely.

Each card in `gallery.html` is self-describing — the lightbox reads its content from data
attributes, so adding a job means copying one `<article class="work-card">` block:

```html
<article class="work-card" data-category="forestry industrial" data-work
         data-title="Part name"
         data-cat-label="Forestry &middot; Machine sub-assembly"
         data-full="./assets/work/your-photo.jpg"
         data-material="SAE 4140 PH &amp; T"
         data-process="Saw &rarr; mill &rarr; heat treat &rarr; finish bore"
         data-tolerance="&plusmn;0.05 mm"
         data-volume="120 pieces per run"
         data-desc="One or two sentences about the job.">
  <button class="work-card__btn" type="button" aria-label="View details: Part name">
    <!-- image + caption -->
  </button>
</article>
```

* `data-category` takes one or more of `forestry oil-gas marine industrial aerospace` — the
  filter buttons match on these. Update the `.filter__count` labels and the "Showing N pieces"
  default after adding work.
* Regenerate the drawings after a palette change: `python scripts/make-gallery-art.py`. It
  keeps its own copy of the accent colours (`BRAND`, `CYAN`), so change them together with the
  `--brand-*` tokens in `css/styles.css`.
* Drop real photographs in `assets/work/` (or a `assets/work/photos/` folder) and point
  `data-full` plus the card `<img>` at them; square-ish crops around 1450×1000 suit the frames.
* Delete the `.notice` block at the top of the gallery once the entries are real photographs.

### Regenerating the placeholder drawings

The drawings are deterministic SVG (grid, hatch patterns, dimension lines, arrowheads, title
block). To create or tune one, follow the shape of the existing files — for example
`assets/work/carrier-flange.svg`: a `<rect>` sheet with the `#coarse` grid pattern, the part
outline in `#DCE4EE`, centre lines and dimensions in `#F2A104`, callouts in `#6FD3E8`, plus
notes and a title block in the lower corners. They render at any size because they are vector.

## Brand assets

The logo system lives in the repository root and ships in the deploy bundle, so the files can
be linked straight from email signatures or invoices (`https://…/logo.svg`).

| Asset | Where it is used |
| --- | --- |
| `logo-inverse.svg` | **Site header**, 240 px wide (all pages) · **site footer**, 280 px · source of `assets/img/social-card.png` |
| `logo-mark-inverse.svg` | **Site header below 640 px**, 48 px tall, swapped in by `<picture>` |
| `logo.svg` | Printed output only (`@media print` shows `.print-brand` at the top of a printed page) |
| `favicon.svg`, `favicon-16/32/48.png` | `<link rel="icon">` — SVG first, PNG sizes as fallback |
| `apple-touch-icon.png` | `<link rel="apple-touch-icon">` |
| `logo-stacked.svg`, `logo-mark.svg`, `logo-mark-onecolor.svg` | Not placed in the layout — signage, letterhead, engraving and one-colour print. Still published so they are one URL away |

Three deliberate adaptations, all respecting the usage rules in the brand notes:

* **Header sizing.** The header carries the real horizontal lockup rather than a re-set
  wordmark, so the brand lettering is the same artwork everywhere it appears. It renders 240 px
  of artwork — about 223 × 45 px of visible ink — which is at or above the 220 px screen minimum
  for the horizontal lockup, with clearance from the nav and header edge far beyond one grid cell. Below 640 px that width no longer fits beside the menu button, so `<picture>` swaps
  in the inverse *mark* sized by height at its 48 px minimum; only one of the two files is
  fetched. Nothing is ever rendered below its stated minimum, and the grid dots are never small
  enough to mush.
* **Header surface.** The inverse lockup carries its own `#16202B` ground, so the sticky bar is
  painted that same graphite (`--ink-600`, solid rather than frosted) and the logo sits flush
  with it instead of reading as a lighter rectangle. Header height is a single token,
  `--header-h` (78 px desktop, 70 px phone), which also drives `scroll-padding-top` and the
  position of the collapsed nav panel. A −5 px top margin on the lockup cancels the artwork's own
  uneven internal margins (50 units of air above the cap line, 24 below the baseline) so the ink
  sits optically centred in the bar.
* **Footer clear space.** The lockup sits in a column with far more than one grid cell of
  padding on every side, and a hairline `--line` border that reads as an intentional plate on
  the `#070a0e` footer rather than a floating rectangle. Printed pages get the primary lockup at
  220 px.

One consequence worth knowing: the heritage line is 11 units of a 680-unit artwork, so at header
scale it is roughly 4 px and reads as a hairline texture rather than a sentence — that is inherent
to the 220 px minimum, and the share card (~9 px type) is where it starts to read. If you want it
legible in the header, raise `.brand__lockup` width and `--header-h` together (the bar grows fast:
300 px of artwork means a ~98 px header).

### Lockup geometry (monogram height)

In `logo.svg` and `logo-inverse.svg` the monogram is scaled to span the whole text stack: its ink
runs from the cap line of SYMMETRIC (y 49.9) to the baseline of the heritage line (y 176) — 126
units, which is 126/82 = **1.537×** the mark's local ink height. Consequences, all recorded in a
comment inside both files:

* the mark is 264.5 units wide (was 146), so the wordmark slid from x 210 to x 328.5 and the
  canvas widened **560 → 680** (3.4:1); the 32-unit mark/wordmark gap is unchanged;
* the mark's stroke scales with it, 4 × 1.537 ≈ 6.1 units, which matches the ~5.6-unit stems of
  the 56 px bold wordmark — the monogram and the lettering now read at one weight;
* `logo-stacked.svg`, the three `logo-mark*.svg` files and the favicons keep their own
  proportions: the mark is unchanged, only its size *inside the horizontal lockups*.

The alternative — mark spanning only the two wordmark lines (cap line to MACHINING baseline,
95.3 units) — is a three-value edit, and the exact `viewBox`, `transform` and `x` numbers for it
are in the comment at the top of both lockup files.

Colours come from the files themselves: `--brand` is the lockup red `#C8102E`, `--ink-600` is
the inverse ground `#16202B`, and `--brand-bright` is the inverse bright red `#E14B5A` lifted to
`#E85564` purely so small accent text clears WCAG AA on graphite panels (the SVGs keep the exact
brand values).

The share image is generated, not hand-saved — `python scripts/make-social-card.py` re-composes
`assets/img/social-card.png` (1200×630) from `logo-inverse.svg` whenever the logo changes. It
measures the lockup's ink box with ImageMagick (`-alpha extract -format "%@"`) rather than
hard-coding it, so the card stays aligned no matter how the artwork is re-cut. The tracked
`logo-preview.png` / `logo-inverse-preview.png` sheets are plain renders at 300 px tall — refresh
them after any geometry change:

```bash
magick -background white    -density 288 logo.svg         -resize 1020x300 -depth 8 -strip logo-preview.png
magick -background '#16202b' -density 288 logo-inverse.svg -resize 1020x300 -depth 8 -strip logo-inverse-preview.png
```

## The shop video

The clip that was embedded in the old site's hero is back, in the **Watch** band between
Services and Capabilities — implemented as a click-to-load facade:

* the page ships only a poster image (`assets/img/cnc-clip-poster.*`, self-hosted so it does not
  depend on YouTube and needs no extra DNS lookup) plus a play button;
* **no request goes to YouTube until a visitor presses play**, so no YouTube cookies or consent
  banner are involved;
* on play, `js/main.js` swaps in a `youtube-nocookie.com` iframe with `autoplay=1&rel=0`;
* with JavaScript disabled the poster stays and a plain "Watch the clip on YouTube" link is
  offered instead.

The video currently embedded (`OxwzNsYxnEA`, kept because the previous site used it) is
*“We Turned Our CNC Mill into a Lathe”* by the channel **TITANS of CNC MACHINING** — it is not
footage of this shop, which the caption under the player says plainly.

To embed your own video, change the ID on the `<figure class="embed">` element and refresh the
poster from that video's thumbnail:

```html
<figure class="embed" data-youtube="YOUR_VIDEO_ID" data-title="Title — Author">
```

```bash
curl -o assets/img/cnc-clip-poster.jpg https://i.ytimg.com/vi/YOUR_VIDEO_ID/maxresdefault.jpg
magick assets/img/cnc-clip-poster.jpg -resize 1280x -quality 82 -strip assets/img/cnc-clip-poster.jpg
magick assets/img/cnc-clip-poster.jpg -resize 800x  -quality 82 -strip assets/img/cnc-clip-poster-800.jpg
magick assets/img/cnc-clip-poster.jpg -resize 1280x -quality 78 -strip assets/img/cnc-clip-poster.webp
magick assets/img/cnc-clip-poster.jpg -resize 800x  -quality 78 -strip assets/img/cnc-clip-poster-800.webp
```

Then update the caption link (`https://www.youtube.com/watch?v=YOUR_VIDEO_ID`), the `alt` text
and the button's `<span class="sr-only">` label. Hosting the file yourself instead of on YouTube
is also easy: replace the `.embed__stage` contents with a `<video controls poster="…">` element
and delete the `data-youtube` attribute so the facade code stays idle.

## Carried-over content

Business facts came from the archived copy in `original/`: services (CNC milling — vertical,
horizontal, manual; CNC turning — lathe and manual; auto saw, key seating, drilling; welding,
heat treatment, surface coating, finishing), the "one stop shop" positioning, forestry / oil
and gas / marine industries, Canada and USA customers, "since 1979", the 30-years-experience
claims, phone `604-576-2876`, email `symmetricmachining@shaw.ca`, address
`#14 - 27272 Gloucester Way, Langley, BC V4W 4A1`, hours `Mon–Fri 8am–4pm, Sat & Sun closed`.

New prose (process steps, capability table, quality list) is written to be true-to-typical-shop
and deliberately avoids inventing hard numbers: **review it and correct anything that does not
match the real shop** — machine makes and table travels, tolerance capability, inspection
equipment and certifications are the usual items worth stating explicitly once confirmed.

## Known notes

* The shop's own photograph for the "Additional Services" card had a "Keyways" annotation
  burned into it; the label and leader lines have been removed in
  `assets/img/additional-services.jpg`. The original untouched file is kept at
  `original/assets/img/download.jpg`.
* Contact map is an OpenStreetMap embed (no API key). Swap for a static image or Google embed
  if preferred.
* The logo SVGs set their wordmark in Arial/Helvetica with `textLength`, so the lockup keeps
  its exact width on every machine, but the letterforms follow whatever nearest sans the visitor
  has installed. If the wordmark must be pixel-identical everywhere, convert its text to outlines
  in the source files and the site picks that up with no markup change.
* `logo_preview.png`, `logo-*-preview.png`, `concepts_sheet*.png` and `logo_system_sheet.png` are
  internal review sheets. They stay out of the deploy bundle (the build copies brand files by
  name) and can be deleted from the repo whenever you like.
