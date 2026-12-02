#!/usr/bin/env bash
# Retakes the README's screenshots (docs/images/themes/*.png and docs/images/phone.png) from a
# freshly built image: the mock data at the example location (Goodsprings, NV, never a real one),
# tidied into a likely day by tests/browser/take-screenshots.js, the map on, no night dimming, and
# the theme button hidden. Needs Docker and internet access (Playwright, and the
# OpenStreetMap tiles and radar the map shows).
#
#   scripts/screenshots.sh                          the built-in themes, into docs/images
#   scripts/screenshots.sh ../outpost-themes        every theme in a copy of the community themes
#                                                   repository, as <user>/<theme>/screenshot.jpg there
set -euo pipefail

# Git Bash on Windows: Docker wants the Windows form of a path
windows_path() { (cd "$1" && (pwd -W 2>/dev/null || pwd)); }

COMMUNITY_DIR=""
COMMUNITY=""
if [ $# -gt 0 ]; then
    COMMUNITY_DIR="$(windows_path "$1")"
    # Every <user>/<theme> folder with a theme.css
    COMMUNITY="$(cd "$1" && find . -mindepth 3 -maxdepth 3 -name theme.css -not -path './.git/*' \
        | sed -e 's|^\./||' -e 's|/theme\.css$||' | sort | paste -sd, -)"
    [ -n "$COMMUNITY" ] || { echo "No <user>/<theme>/theme.css folders in $1" >&2; exit 1; }
fi

cd "$(dirname "$0")/.."
NAME=outpost-screenshots
PLAYWRIGHT=1.49.1
HERE="$(windows_path .)"

cleanup() {
    docker rm -f "$NAME" >/dev/null 2>&1 || true
    docker network rm "$NAME" >/dev/null 2>&1 || true
}
trap cleanup EXIT
cleanup

docker build -q -t "$NAME" . >/dev/null
docker network create "$NAME" >/dev/null
# Only the example location and settings; nothing from .env.
# The contact for the map's tile server is the project page.
THEMES_MOUNT=()
[ -n "$COMMUNITY_DIR" ] && THEMES_MOUNT=(-v "$COMMUNITY_DIR:/config/themes:ro")
MSYS_NO_PATHCONV=1 docker run -d --name "$NAME" --network "$NAME" "${THEMES_MOUNT[@]}" \
    -e OUTPOST_PROVIDER=mock -e OUTPOST_MOCK_ALERTS=true -e TZ=America/Los_Angeles -e OUTPOST_DIM_LEVEL=1 \
    -e OUTPOST_LOCATION_NAME="Goodsprings, NV" -e OUTPOST_LATITUDE=35.8319 -e OUTPOST_LONGITUDE=-115.4328 \
    -e OUTPOST_MAP=true -e OUTPOST_CONTACT=https://github.com/maxtrax04/outpost \
    -e OUTPOST_THEME_SWITCHER=false \
    "$NAME" >/dev/null

for _ in $(seq 1 30); do
    [ "$(docker inspect -f '{{.State.Health.Status}}' "$NAME")" = healthy ] && break
    sleep 2
done

if [ -n "$COMMUNITY_DIR" ]; then
    OUT="$COMMUNITY_DIR"
else
    mkdir -p docs/images/themes
    OUT="$HERE/docs/images"
fi
MSYS_NO_PATHCONV=1 docker run --rm --network "$NAME" \
    -v "$HERE/tests/browser:/work:ro" -v "$OUT:/out" -w /tmp \
    -e OUTPOST_URL="http://$NAME" -e SCREENSHOTS=/out -e COMMUNITY_THEMES="$COMMUNITY" \
    "mcr.microsoft.com/playwright:v$PLAYWRIGHT-noble" \
    sh -c "npm install --silent --no-save playwright@$PLAYWRIGHT >/dev/null 2>&1 && cp /work/take-screenshots.js . && node take-screenshots.js"
