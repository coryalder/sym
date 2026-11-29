#!/usr/bin/env bash
#
# Assemble the deployable site into _site/.
#
# The repository holds two things: the new site (deployed) and original/, an
# archived copy of the previous live site (NOT deployed). Everything the site
# actually references is copied explicitly below, so nothing extra can leak
# into the published bundle.
#
# Usage:
#   scripts/build.sh                 -> _site/ (links relative, absolute URLs default to the
#                                        production domain)
#   BASE_PATH=/sym SITE_URL=https://example.github.io/sym scripts/build.sh
#
# __BASE__    is used in 404.html only: Pages serves it for unmatched URLs at any
#             depth, so its links must be root-relative.
# __SITE_URL__ is used in robots.txt and sitemap.xml, which must be absolute.
#
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="${1:-$root/_site}"

# Hosting mode. In GitHub Actions, actions/configure-pages reports the base path
# and base URL; a CNAME file means the site is served from the production domain
# root. Defaults (no env at all) suit a local build served from "/".
cname=""
if [[ -f "$root/CNAME" ]]; then
  cname="$(tr -d '[:space:]' < "$root/CNAME")"
fi

base="${BASE_PATH:-}"
if [[ -z "$base" && -z "$cname" && -n "${REPO:-}" && -n "${OWNER:-}" ]]; then
  base="/$REPO"          # project site, and Actions reported no base path
fi

# Absolute site URL, in priority order: explicit SITE_URL (Actions variable or
# configure-pages base_url) -> derived github.io project URL -> CNAME -> the
# production domain, which is the sensible default for a local build.
derived=""
if [[ -n "${REPO:-}" && -n "${OWNER:-}" && -n "$base" ]]; then
  derived="https://$OWNER.github.io$base"
fi
SITE_URL="${SITE_URL:-$derived}"
SITE_URL="${SITE_URL:-${cname:+https://$cname}}"
SITE_URL="${SITE_URL:-https://symmetricmachining.ca}"

rm -rf "$out"
mkdir -p "$out"

pages=(index.html gallery.html 404.html robots.txt sitemap.xml .nojekyll)

# Brand assets referenced by the pages: inverse mark in the header, inverse lockup
# in the footer, and the favicon set. Source files live in the repository root;
# the concept sheets and *-preview.png files are internal and stay out of the bundle.
brand=(logo.svg logo-inverse.svg logo-stacked.svg
       logo-mark.svg logo-mark-inverse.svg logo-mark-onecolor.svg
       favicon.svg favicon-16.png favicon-32.png favicon-48.png apple-touch-icon.png)

dirs=(css js assets)

for f in "${pages[@]}"; do
  if [[ -f "$root/$f" ]]; then
    cp "$root/$f" "$out/"
  else
    echo "build: required file '$f' is missing" >&2
    exit 1
  fi
done

for f in "${brand[@]}"; do
  if [[ -f "$root/$f" ]]; then
    cp "$root/$f" "$out/"
  else
    echo "build: required brand asset '$f' is missing" >&2
    exit 1
  fi
done

for d in "${dirs[@]}"; do
  if [[ -d "$root/$d" ]]; then
    cp -R "$root/$d" "$out/"
  else
    echo "build: required directory '$d/' is missing" >&2
    exit 1
  fi
done

# Custom domain for GitHub Pages. Create a CNAME file containing e.g.
# "symmetricmachining.ca" once the DNS records point at GitHub.
if [[ -n "$cname" ]]; then
  printf '%s\n' "$cname" > "$out/CNAME"
  echo "build: including CNAME ($cname)"
fi

# The 404 page is served by Pages for any unmatched URL, at any depth, so its
# links must be root-relative rather than relative to the page.
base="${base%/}"
find "$out" -name '*.html' -print0 | xargs -0 -r sed -i "s|__BASE__|$base|g"
find "$out" \( -name '*.xml' -o -name 'robots.txt' \) -print0 |
  xargs -0 -r sed -i "s|__SITE_URL__|$SITE_URL|g"
echo "build: links rooted at '${base:-/}', canonical site URL $SITE_URL"

if grep -rq "__BASE__\|__SITE_URL__" "$out"; then
  echo "build: unresolved build tokens remain:" >&2
  grep -rn "__BASE__\|__SITE_URL__" "$out" >&2
  exit 1
fi

echo "build: wrote $out"
du -sh "$out"
