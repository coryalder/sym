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
│   └── check-site.py       Markup + internal link validation (gates the deploy)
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
* `scripts/`, `original/`, `logo.svg` and `logo_preview.png` stay in the repository but out of
  the published bundle.
* To preview the Pages-style subpath layout locally: `BASE_PATH=/sym SITE_URL=https://coryalder.github.io/sym bash scripts/build.sh`.

## Design direction

Industrial and precise rather than corporate: graphite surfaces, hairline rules, blueprint
grids, and a single signal-red accent taken from the shop's red "SM" logo mark
(`#e0202f`, sampled from `original/assets/img/ipage_1_0.jpg`). Condensed uppercase display
type sits over a neutral body face.

| Token | Value | Use |
| --- | --- | --- |
| `--ink-900 / -800 / -700` | `#070a0e … #11161d` | page and panel surfaces |
| `--paper` | `#eef1f5` | light bands (capabilities, contact) |
| `--brand` | `#e0202f` | single accent: rules, CTAs, hazard stripes, drawing dimensions |
| `--brand-bright` | `#ff4257` | accent text and focus rings on dark surfaces |
| `--brand-hover` / `--brand-deep` | `#c81628` / `#b0101f` | button hover / accents on light bands |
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
* `logo.svg` / `logo_preview.png` in the repository root are a separate logo exploration; the
  header currently uses a CSS/text wordmark with the `SM` monogram so it stays crisp and
  re-colours with the theme. To use the artwork file instead, replace `.brand__mark` and
  `.brand__text` with an `<img src="./logo.svg" alt="Symmetric Machining Ltd." width="…">`.
