# Mr Quad, "How to Make Viral In This Town Shorts Using Claude" (Dec 21; 10K views; owner pasted the transcript)

He had Claude study ~1,000 In This Town videos, then built one in Blender over 31 hours and 8 preview rounds. He sells a "skill"; we don't need it, because our `render/` pipeline already does most of this.

## What we already do ✓
- One weird town rule; Blender built by code; a new shot about every second (Gray Door: 138 shots in 144 s); a frame checker; Numbers as the music.

## What we should take (ranked)
1. **🚨 MUSIC: don't burn "Numbers" into the file.** His warning: a Short **over 1 minute with a copyright claim can get blocked.** YouTube has blocked Shorts longer than 1 min that carry an active Content ID claim since late 2024. Our `render/edit.py` mixes `numbers.mp3` into every cut, and our Shorts are 70–145 s. **Possible cause of VAR's 25 impressions / 43 views.**
   - Fix: export the voice + SFX only, then add Numbers from **YouTube's own sound picker** when uploading in the YouTube app ("Add sound"). That's licensed, with no claim.
   - Owner check now: Studio → Content → Shorts, **Restrictions** column. Any "Copyright claim" on VAR or others?
2. **Someone talking from the very first second** (his study's #2 trait). Combine it with our first-second rule: the cold open has a character speaking or screaming the strange thing, not silence.
3. **A visual loop: the last frame = the first frame.** "Another pro tip to double your retention." It goes with Retention Lab T1 (the loop line): the final shot cuts back to the exact opening frame.
4. **Faces that match the words:** 14 mouth shapes timed to each word, plus eyes and brows acting. Ours is lip flap inside time ranges plus face swaps (`render/web/faces.js`). Upgrade to word-timed visemes from `words.json`.
5. **Voice:** a normal ElevenLabs voice pitched **+4 semitones and sped to 1.25×** for the high, fast narrator sound. Add it to the voice test that's running.
6. **Polish that reads as "not a cheap copy":** golden-hour sun with one key light and a soft fill, thin haze, sun rays, floating dust; hair and hanging things with gravity; no clipping; a background crowd doing the story's thing (looking at phones); a frame-by-frame head-snap checker.
7. **Workflow time-savers:** approve stills before animating; render previews at ≥ 50% size; re-render only the shots that got notes; nothing else on the GPU while rendering.

## Don't take
- His "skill" or community: paid, and we have the pipeline.
- His exact town rule or script.
