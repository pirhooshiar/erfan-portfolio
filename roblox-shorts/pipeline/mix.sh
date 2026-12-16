#!/usr/bin/env bash
# Usage: pipeline/mix.sh episodes/epNN SWITCH_SECONDS [intro_track] [piano_track]
# Rebuilds audio_mix.mp3: intro track (default: "Numbers" if present, else the mellow bed) under the
# setup, then a 2 s crossfade into the dramatic piano at SWITCH_SECONDS (the turning point) to the end.
set -euo pipefail
EP="$1"; SW="$2"; D0="$(dirname "$0")/../assets/music"
A="${3:-}"; [ -z "$A" ] && { [ -f "$D0/private/numbers.mp3" ] && A="$D0/private/numbers.mp3" || A="$D0/bed_mellow_92bpm.mp3"; }
B="${4:-$D0/piano_dramatic.mp3}"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$EP/narration.mp3")
read END FO AEND BLEN <<<$(python3 -c "d=$D;s=$SW;print(round(d+2,2),round(d-1,2),round(s+1,2),round(d+2-s+1,2))")
ffmpeg -v error -y -i "$EP/narration.mp3" -stream_loop -1 -i "$A" -stream_loop -1 -i "$B" -filter_complex \
 "[1:a]atrim=0:$AEND,volume=0.35,afade=t=out:st=$(python3 -c "print($SW-1)"):d=2[a];\
  [2:a]atrim=0:$BLEN,volume=0.32,afade=t=in:st=0:d=2,afade=t=out:st=$(python3 -c "print(round($BLEN-3,2))"):d=3,adelay=$(python3 -c "print(int(($SW-1)*1000))")|$(python3 -c "print(int(($SW-1)*1000))")[b];\
  [a][b]amix=inputs=2:duration=longest:normalize=0[m];\
  [0:a]apad=pad_dur=2[v];[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14[o]" \
 -map "[o]" -b:a 192k "$EP/audio_mix.mp3"
echo "music: intro=$(basename "$A") -> piano at ${SW}s"
