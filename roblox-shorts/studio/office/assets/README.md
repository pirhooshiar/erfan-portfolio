# Agent sprites

Drop one PNG per agent here, named as in the `AGENTS` config in `../index.html`
(`writer.png`, `art.png`, `anim.png`, `post.png`, `pack.png`, `data.png`). A missing or wrong-sized
file falls back to the procedural placeholder, so the page always runs.

**Sheet format:** 64 × 192 px, 4 columns × 8 rows of 16 × 24 frames, transparent background,
feet on the second-to-last pixel row of each frame (the page draws frame bottom-centre at the
character's feet). Frames play every 150 ms.

| Row | Animation | Notes |
|---|---|---|
| 0 | idle | facing the camera, slight breathing |
| 1 | walk down | frame 0 is the standing pose |
| 2 | walk up | frame 0 also used for idle facing up |
| 3 | walk left | |
| 4 | walk right | |
| 5 | typing | back view, seated at the desk (legs are hidden by the chair) |
| 6 | celebrate | facing camera, arms up, small jump |
| 7 | error | facing camera, hands on head, frustrated |

To start from the placeholder art, open the page, run `office.exportSheet("writer")` in the browser
console and save the data URL as `writer.png`, then paint over it. Keep natural skin tones.
