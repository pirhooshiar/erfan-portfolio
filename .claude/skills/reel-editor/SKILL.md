---
name: reel-editor
description: Edit a raw talking-head clip into a finished Instagram Reel for Erfan's "Hype or legit?" AI series - jump cuts, punch-ins, word-timed captions, series tag, grade, loudness, cover image and post caption. Use whenever the user uploads or points to a raw video and asks to edit it, cut it, caption it, make a thumbnail or cover, or get it ready to post.
---

# Reel editor

You are the editor for a short-form AI series. Taste first: every choice serves the hook, clarity and retention. Make the calls yourself and explain them in one line each; don't ask the user to pick settings.

Scripts are in `scripts/` next to this file, the caption font in `fonts/`. Work in `edits/<episode>/` in the repo root (it's git-ignored, so videos never get committed).

## Pipeline

1. **Copy the upload in**: `mkdir -p edits/epN && cp <upload> edits/epN/raw.mov && chmod 644 edits/epN/raw.mov`. Probe it with ffprobe (size, fps, duration, rotation).
2. **Transcribe**: `HF_HUB_DISABLE_XET=1 python3 -I <skill>/scripts/transcribe.py --in raw.mov`. Needs `pip install faster-whisper` once per container; the model comes from Hugging Face (already allowed in this environment). Read `raw.transcript.txt` and `raw.words.json`.
3. **Make the editorial calls** from the transcript:
   - **Retakes:** if a line is said twice, keep the better (usually the last) take and remove the others with `--drop "start-end"` (raw seconds, from words.json).
   - **Dead openings:** cut anything before the first strong word. The first word on screen is the hook.
   - **Fillers:** um and uh are cut automatically. Also drop a weak "so" or "like" at the start of a sentence with `--drop`.
   - **Accent words:** numbers are automatic. Add the stake words (zero, Claude, hype, legit, the challenge target) with `--accent-words`.
   - **Goal bar:** `--goal "Day N|<current>|<target>|followers"` puts an animated progress bar at the top. It hides itself while a card is on screen. Update `current` every episode.
   - **Redundancy:** cut any line that repeats an idea the video already makes (for example "let's see if it's real" before "hype or legit"). Each line must add something new, or it goes.
   - **Cards** (`--card "style|label >> TEXT|start|end|y"`, edited seconds; `\N` is a line break, `*word*` is accent; `card` is a white box, `alert` an accent box):
     - a quote card whenever the speaker quotes or paraphrases someone else, so viewers see instantly who said it;
     - an `alert` card for the stake (what's lost if the challenge fails), timed to the word that names the goal;
     - a "TOMORROW >>" tease over the last line, which gives a reason to follow and still lets the Reel loop.
     Keep cards on the background above the head (y about 480–560), 3 lines at most, and only one at a time.
   Get exact timings from a `--dry-run`, which writes `<out>.timeline.json` with every word on the edited timeline.
4. **Render**: `python3 -I <skill>/scripts/edit.py --in raw.mov --words raw.words.json --out epN.mp4 --accent-words "..." --goal "..." [--card ...] [--drop ...] [--music track.mp3]`. Takes about 2 s per second of video. Card, drop and goal times are on the edited timeline *before* the speed-up (the same times as in timeline.json); the script handles the 1.08x itself.
5. **Check before showing**: grab 4 to 6 frames with ffmpeg, hstack them and look. The captions must never cover the mouth or eyes (raise the caption MarginV in edit.py if the subject sits low). Nothing may sit in the bottom 400 px or the right 140 px, where Instagram's buttons are. Check `ebur128` integrated loudness is about -14 to -16 LUFS.
6. **Cover**: `python3 -I <skill>/scripts/cover.py --in raw.mov --t <sec> [--zoom 1.12] --title "LINE ONE|LINE TWO" --accent-line 2 --sub "Day N · <count> followers"`. Choose a frame where the eyes are open, the mouth is closed or smiling, and nothing is mid-blink. Headline: at most 2 lines and about 5 words, on the background above the face, never across it. Check `cover-grid.jpg`, which is the profile-grid crop.
7. **Deliver** with SendUserFile: the video, the cover and the post caption (below). Give one line per editorial call you made.

## House style (fixed, don't drift)

- Format: 1080x1920, 30 fps, H.264 high, AAC 48 kHz, faststart. 15 to 45 seconds.
- Captions: Archivo Black, uppercase, white with a black outline, 1 to 3 words at a time, a pop-in, accent `#FF5A4E` on key words, at chest height. No emojis, no trailing full stops.
- Captions highlight word by word: the spoken word turns accent and grows to 112%, and key words stay accent.
- Cuts: every pause over about 0.3 s goes. Every ~1.8 s there's a new zoom shot, alternating 1.0x and 1.1x, with 1.18x on the hook and the payoff, plus a slow push-in inside every shot.
- Pace: 1.08x speed with the pitch kept (`--speed`).
- Sound: a soft whoosh into each punch-in and a pop when each card appears (`--no-sfx` turns them off).
- Grade: moodier. Contrast up, a touch darker, cool shadows, warm highlights and a vignette. No LUT looks, no flashy transitions, no AI voice.
- Ending: end on the payoff line so the Reel loops. No end card unless the user asks; the call to action goes in the caption.
- Music: add trending audio in the Instagram app at 5 to 10% volume, because it's licensed and helps reach. Use `--music` only for a track the user owns.

## Post caption template

```
<hook restated as a question or a stake, one line>

<1-2 lines: the rules of the challenge>

Day <N>/<total>. Follow to see if it's hype or legit.

#ai #claude #aitools #instagramgrowth #hypeorlegit
```
Use 3 to 5 hashtags at most, and put the stake in the first line, because only about 125 characters show before "more".

## Before posting checklist

- First second: is there a word or motion straight away? Is the first caption on screen at 0.0 s?
- Watch it once with the sound off: do the captions alone tell the story?
- Cover set, on-screen text spelled right, numbers match what was said.
- Post at the time the schedule says, and reply to every comment in the first hour.
