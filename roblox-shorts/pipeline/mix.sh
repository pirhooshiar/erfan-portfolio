#!/usr/bin/env bash
# Usage: pipeline/mix.sh episodes/epNN [numbers|piano]
# Rebuilds audio_mix.mp3 with ONE song for the whole episode (owner rule: never switch mid-video).
# Owner rule (2026-12-16): every episode uses "Numbers", the original song. No piano, no alternating.
# Levels: music sits clearly under the voice but loud enough to keep energy.
set -euo pipefail
EP="$1"; D0="$(dirname "$0")/../assets/music"
N=$(basename "$EP" | tr -dc '0-9'); N=$((10#$N))
PICK="${2:-numbers}"  # owner rule: ALWAYS "Numbers" (the original song). Never falls back to the piano.
if [ "$PICK" = numbers ]; then
  T="$D0/private/numbers.mp3"; V=0.42
  if [ ! -f "$T" ]; then
    U=$(ls /root/.claude/uploads/*/*Numbers* 2>/dev/null | head -1 || true)
    if [ -n "$U" ]; then mkdir -p "$D0/private"; cp "$U" "$T"; echo "copied Numbers from the owner's upload"
    else echo "ERROR: Numbers song missing (assets/music/private/numbers.mp3). HOLD the audio and ask the owner to re-upload it. No piano fallback." >&2; exit 1; fi
  fi
else T="$D0/piano_loop.mp3"; V=0.5; fi
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$EP/narration.mp3")
# Loop-friendly tail (rule 15): 0.35 s after the last word, no long fade-out.
END=$(python3 -c "print(round($D+0.35,2))"); FO=$(python3 -c "print(round($D+0.1,2))")
ffmpeg -v error -y -i "$EP/narration.mp3" -stream_loop -1 -i "$T" -filter_complex \
 "[1:a]atrim=0:$END,volume=$V,afade=t=out:st=$FO:d=0.25[m];[0:a]apad=pad_dur=0.35[v];[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14[o]" \
 -map "[o]" -b:a 192k "$EP/audio_mix.mp3"
echo "music: $(basename "$T") for the whole episode (vol $V)"
