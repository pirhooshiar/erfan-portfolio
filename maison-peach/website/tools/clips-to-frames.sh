#!/usr/bin/env bash
# Turns the film clips into frame sequences the homepage can scrub smoothly on scroll.
#   clips/s01.mp4 … s14.mp4     (landscape 16:9, for laptops)
#   clips-m/s01.mp4 …           (optional vertical 9:16 versions, for phones)
# Output: film/<shot>/0001.webp …, film-m/<shot>/…, and film/manifest.js
# Needs ffmpeg (with libwebp). Run from anywhere: bash website/tools/clips-to-frames.sh
set -euo pipefail
cd "$(dirname "$0")/.."
FPS=${FPS:-24}

convert() { # $1 = source dir, $2 = output dir, $3 = width
  [ -d "$1" ] || return 0
  for clip in "$1"/s*.mp4 "$1"/s*.mov; do
    [ -e "$clip" ] || continue
    id=$(basename "${clip%.*}")
    rm -rf "$2/$id"; mkdir -p "$2/$id"
    ffmpeg -v error -y -i "$clip" -an -vf "fps=$FPS,scale=$3:-2:flags=lanczos" -c:v libwebp -quality 72 -compression_level 5 "$2/$id/%04d.webp"
    echo "  $id: $(ls "$2/$id" | wc -l | tr -d ' ') frames → $2/$id"
  done
}

echo "Laptop clips:"; convert clips film 1600
echo "Phone clips:";  convert clips-m film-m 900

# manifest: number of frames per shot, read by film.html
mkdir -p film
{
  echo "window.FILM_FRAMES = {"
  for d in film/s*/; do
    [ -d "$d" ] || continue
    id=$(basename "$d"); dn=$(ls "$d" | wc -l | tr -d ' ')
    mn=0; [ -d "film-m/$id" ] && mn=$(ls "film-m/$id" | wc -l | tr -d ' ')
    echo "  \"$id\": { \"d\": $dn, \"m\": $mn },"
  done
  echo "};"
} > film/manifest.js
echo "Wrote film/manifest.js"
