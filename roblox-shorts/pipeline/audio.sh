#!/usr/bin/env bash
# Usage: pipeline/audio.sh episodes/epNN [music_bed.mp3]
# Makes narration (Liam, sped up + pitched up), word timings, and the final audio mix.
# ElevenLabs auth is injected by the environment proxy; the key below is a dummy.
set -euo pipefail
EP="$1"; BED="${2:-$(dirname "$0")/../assets/music/bed_mellow_92bpm.mp3}"
VOICE=TX3LPaxmHKxFdv7VOQHJ   # Liam
SPEED="${SPEED:-1.2}" python3 - "$EP/script.txt" > "$EP/.tts.json" <<'PY'
import json,sys
t='\n'.join(l for l in open(sys.argv[1]).read().splitlines() if l.strip() and not l.startswith('#')).strip()  # blank lines add ~0.3 s of pause each: dropped (Dec 17)  # '# Action:' header is not narrated
t=t.replace('[BEEP]','bleep')  # owner Dec 18: never cuss; a censored word is narrated as "bleep"
assert len(t)<4000, "script too long for budget"
print(json.dumps({"text":t,"model_id":"eleven_multilingual_v2","voice_settings":{"stability":0.45,"similarity_boost":0.8,"style":0.3,"speed":float(__import__("os").environ.get("SPEED","1.2"))}}))
PY
curl -sf -o "$EP/.raw.mp3" "https://api.elevenlabs.io/v1/text-to-speech/$VOICE?output_format=mp3_44100_192" \
  -H "xi-api-key: dummy" -H "Content-Type: application/json" -d @"$EP/.tts.json"
ffmpeg -v error -y -i "$EP/.raw.mp3" -af "asetrate=44100*1.26,aresample=44100,loudnorm=I=-14" -b:a 192k "$EP/narration.mp3"
curl -sf https://api.elevenlabs.io/v1/speech-to-text -H "xi-api-key: dummy" -F model_id=scribe_v1 -F file=@"$EP/narration.mp3" > "$EP/words.json"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$EP/narration.mp3")
END=$(python3 -c "print(round($D+2,2))"); FO=$(python3 -c "print(round($D-1,2))")
ffmpeg -v error -y -i "$EP/narration.mp3" -stream_loop -1 -i "$BED" -filter_complex \
 "[1:a]volume=0.2,atrim=0:$END,afade=t=out:st=$FO:d=3[m];[0:a]apad=pad_dur=2[v];[v][m]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-14[o]" \
 -map "[o]" -b:a 192k "$EP/audio_mix.mp3"
rm -f "$EP/.raw.mp3" "$EP/.tts.json"
echo "narration_seconds=$D"
