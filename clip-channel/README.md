# Clip Channel: stream → Shorts pipeline

This is for the clips channel, which is separate from the Roblox animated series. It takes a long stream (IShowSpeed first, plus any popular streamer) and turns it into vertical Shorts ready to post:

1. **Scan.** Checks the channels in `streamers.json` and lists new streams.
2. **Download.** Gets the whole stream or just a section of it.
3. **Transcribe.** Whisper writes down every word with its timestamp.
4. **Find the moments.** Claude reads the transcript and picks the funniest and wildest parts. It also uses volume spikes (screaming, crowds) as a hint. Without an API key, the script picks the loudest moments instead.
5. **Edit.** Each moment becomes a 9:16 clip with the video zoomed in on a blurred background, a hook line at the top, word-by-word captions, background music that dips under the voice, and loudness set to YouTube's level.
6. **Review.** `review.md` lists each clip with its title, a description that credits the streamer and links the exact timestamp, and hashtags. You watch the clips, keep the best and post them.

## Setup (once, on your computer)

**Run this on your own computer, not a server.** YouTube blocks downloads from cloud servers. Your home internet works fine.

1. Install **Python 3.10+** and **ffmpeg**:
   - Mac: `brew install python ffmpeg`
   - Windows: install Python from python.org, then run `winget install ffmpeg`
2. In this folder, run:

```bash
pip install -r requirements.txt
```

3. For Claude's moment picking, sign in once (no code to copy):

```bash
ant auth login
```

   Or set an `ANTHROPIC_API_KEY` from console.anthropic.com. Without either, the script still works but picks moments by volume only.

4. Put licensed background music in `music/` (see `music/README.md`). Leave it empty for no music.

## Daily use

```bash
python clipper.py scan
```

This shows new streams from your watch list, marked NEW.

```bash
python clipper.py make "https://www.youtube.com/watch?v=VIDEO_ID" --section 1:00:00-2:00:00
```

IRL streams run 4 to 6 hours, so work in 1–2 hour sections. They download and process much faster. Finished clips go to `out/<streamer>_<stream title>/` along with `review.md`.

To change a clip's timing or hook, edit `clips.json` in that folder, then run:

```bash
python clipper.py render "out/<folder>/clips.json"
```

Useful options:

| Option | What it does |
|---|---|
| `--max-clips 12` | Makes more clips per run (default 8) |
| `--layout fill` | Crops the video to full screen. Good for selfie-cam IRL. Other choices: `zoom` (default) and `fit` |
| `--hook-seconds 3` | Shows the hook for the first 3 seconds only (default: the whole clip) |
| `--music-db -24` | Makes the music quieter (default -20) |
| `--no-music` | Leaves the music out |
| `--whisper medium` | More accurate captions, but slower (default `small`) |
| `--no-ai` | Skips Claude and picks moments by volume only |
| `--font "Montserrat Black"` | Changes the caption font. It must be installed on your computer |

To add or remove streamers, edit `streamers.json`.

## Rules that keep the channel alive

- **Credit every clip.** `review.md` writes the streamer's name and a link to the stream into each description. Keep it.
- **Music must be licensed.** See `music/README.md`. A popular song in the background is the fastest way to get claimed.
- **Add your own edit.** The hook, captions and zoom count as your work. That helps with YouTube's "reused content" check on monetization.
- **Movie and TV scenes are higher risk** than stream clips. Studios claim them hard. Keep them short, always add your own commentary or edit, and keep them a small part of what you post.
- **Check each streamer's rules.** Some run official clipping programs that pay per view; some ask clippers not to post. Following their rules protects the channel.
- **Review before posting.** The AI picks moments, but you decide what goes up.
