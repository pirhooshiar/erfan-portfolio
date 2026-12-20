# Recording Part 1: the Roblox scenes

Every ROBLOX shot of Part 1 (`production_part1.md`) is a scripted scene in Blokko Hero HQ. One key plays one scene, so a Windows PC can record them with simulated keypresses and screen capture. F2 plays them all in one take, with black gaps to cut on.

Code: `roblox/hero_hq/src/filmset/` (scene data in `Scenes.luau`), `src/server/FilmService.luau`, `src/client/FilmDirector.client.luau`.

## Before the first recording

1. Add the FilmService line to `src/server/Main.server.luau` (see "Main line" below) and sync or build.
2. Play in Studio, or join the live game as the owner (UserId 12247896708). Nobody else gets the director. The server checks the UserId on every call.
3. Record at 16:9 (1920x1080 or larger). The final video is a 9:16 crop from the centre, and every scene keeps its subjects in the centre third.
4. Wait for `[FilmDirector] Ready` in the Output (about 1 to 3 s after joining, while the actor templates are built and the animations load).

## Keys

| Key | What it does |
|---|---|
| F1 | Director panel on or off. It shows a faint 9:16 guide only while it is open. It hides itself during scenes. |
| 1 to 9, 0 | Scenes 1 to 10 |
| Shift+1 to Shift+9 | Scenes 11 to 19 |
| R | Replay the last scene |
| Esc or Backspace | Stop. Esc also opens the Roblox menu, which stops the scene too. Backspace is the clean choice for automation. |
| F2 | Auto-run every scene in story order. Press F2 again to stop. |
| C | Countdown before single scenes on or off (default ON) |

A single scene does this: the frame goes clean and the camera holds the first frame, a white 3, 2, 1 shows for 3 s (if the countdown is on), the countdown disappears, and the shot plays. When the scene ends, the actors and props are removed and the camera goes back to the player.

During a scene, these are hidden on the recording screen: the HUD, Glow bar, GlowQuests tracker, stars and cards, NPC markers, speech bubbles, name tags, ProximityPrompts, all signs and screen text, the Roblox top bar and menus, the mouse, the real NPCs, pets and every player character. Only scene actors and props are visible. Nothing is changed on the server except the two workspace attributes below.

## Scene list (story order)

"Shots" are the line numbers in `production_part1.md`. Each scene is longer than the edit needs, so there are handles of about 1 s or more for the cut. "F2 time" is where the scene sits in the F2 recording.

| # | Key | Scene | Shots | Length | F2 time | What happens |
|---|---|---|---|---|---|---|
| 1 | 1 | R02 | 2 | 6 s | 2 to 8 s | A fair sign has tipped onto a kid by the bingo tent. Max hovers, lifts his wrist and glances at the gold glove, then dives to the kid. Slow push in to the glove. |
| 2 | 2 | R03 | 3 | 7 s | 10 to 17 s | Plaza centre, wide crane down. The cyan jogger is cheered and sparkles gold; beside him the brown-coat man is booed and drains gray. The crowd points both ways. |
| 3 | 3 | R04 | 4 | 6 s | 19 to 25 s | Grandpa (purple cardigan) rises out of the open-roof bingo tent holding his card, the bingo crowd cheering below. Low angle, tilt up. |
| 4 | 4 | P05 | 5 (AI start frame) | 5 s | 27 to 32 s | Plate for the AI shot: the crossing guard (orange vest) holds up one finger at the crosswalk, a scene-only delivery truck rolls in and stops, the driver bounces, kids cross. Use a still or the motion as the S-05 start frame. |
| 5 | 5 | R06 | 6 | 6 s | 34 to 40 s | Movie night: the giant screen shows a plain sky panel, the rows on benches turn and boo the spoiler kid (lime tee, phone, popcorn), who goes gray head to toe, popcorn too. Over the audience's backs. |
| 6 | 6 | R07 | 7 | 6 s | 42 to 48 s | Kai (red hoodie, red foam finger) yells up with the finger raised. Max flies overhead in gold. Low angle, tilt up to follow Max. |
| 7 | 7 | R08 | 8 | 6 s | 50 to 56 s | Gloom walks past a fallen sign. Kai cups his hands and boos the loudest, two fans boo quietly beside him. Kai in the foreground. |
| 8 | 8 | R09 | 9 | 6 s | 58 to 64 s | Kai walks through the balloon-arch fair gate, grinning, the finger over his shoulder. The Ferris wheel turns behind him. Tracking walk, front-on. |
| 9 | 9 | SET | 10, 20, 21, 22, 23 (AI references) | 15 s | 66 to 81 s | The Ferris wheel set piece, for start frames and motion reference. 0 to 1.5 s Kai in the top cart waving the finger; 1.5 s the hinge jolts (tiny click); 2.0 s the cart tips 35 degrees and Kai slides; 2.3 s he hangs one-handed from the bar and the finger drops to the headband girl; 3 to 5 s Gloom climbs the frame; 5.1 s Gloom grips Kai's wrist, arms shaking; 5.8 s Kai yells (voice ripple); 6.6 s one gold spark in Gloom's chest; 7.2 s Gloom scoops Kai; 7.4 to 9.2 s the leap while the cart snaps off and falls; 9.0 s the cart clangs on the grass; 9.2 s they land in the cotton candy stand in a pink puff; 9.5 s onward they sit in pink fluff. |
| 10 | 0 | R11 | 11 | 6 s | 83 to 89 s | Top-down past Kai's feet: the foam finger falls away from camera and the headband girl (teal, lemon headband) reaches up and catches it. |
| 11 | Shift+1 | R12 | 12 | 6 s | 91 to 97 s | Low angle from Kai's position: Max hovers calmly just above the tipped cart, arms crossed, framed against the sky. Kai dangles below. |
| 12 | Shift+2 | R13+R14 | 13, 14 | 12 s | 99 to 111 s | Two shots in one take, hard cut at 6.0 s. 0 to 6 s: over Kai's shoulder, Max lifts his glove instead of reaching down, slow push to the glove. 6 to 12 s: macro on the glove, thumb on the gold button, the counter ticks 4,812 to 4,830 (7 to 10 s). |
| 13 | Shift+3 | R18 | 18 | 6 s | 113 to 119 s | Wide from behind the crowd: Max points down at Gloom on the wheel frame, the whole fair turns and boos, gray puffs rise, Gloom grays. |
| 14 | Shift+4 | R19 | 19 (split frame) | 12 s | 121 to 133 s | The two halves of the split frame, hard cut at 6.0 s. 0 to 6 s: medium on Gloom draining darker with each boo puff (3 steps). 6 to 12 s: macro on the glove counter spinning fast, 4,830 to 6,480 (7 to 11 s). |
| 15 | Shift+5 | R24 | 24 | 6 s | 135 to 141 s | Low wide at the cotton candy stand: Max swoops down and lands arms up toward camera, gold sparkles, the crowd cheers. Kai and Gloom sit in the pink fluff; the fallen cart lies on the grass. |
| 16 | Shift+6 | R26 | 26 | 7 s | 143 to 150 s | The headband girl holds out the foam finger to Kai, then glances toward Max's glove. Push in on her glance; Max in the background. |
| 17 | Shift+7 | R28 | 28 | 5 s | 152 to 157 s | Below the wheel: gold sparkles rise off the crowd and stream into Max, who glows brighter. Slow tilt up. |
| 18 | Shift+8 | R29 | 29 (loop frame) | 5 s | 159 to 164 s | Kai's face close-up (same framing as shot 1) turns the foam finger to point right, where Gloom walks away. Max soft in the background, looking at Kai. |
| 19 | Shift+9 | TAG | end card | 7 s | 166 to 173 s | End-card background: Kai raises the foam finger to camera. |

Scenes total 135 s.

## AI shots (not recorded here)

| Shot | Tool | What | Roblox help |
|---|---|---|---|
| 1 | SEEDANCE | Kai hangs from the tipped cart, Max glows behind | Start frame S-01: SET at about 2.5 to 4.5 s, or R29 for the face framing |
| 5 | LITE | Crossing guard stops the truck | Start frame: scene 4 (P05) |
| 10 | SEEDANCE | The click and the tip | Start frame and motion reference: SET 0 to 2.5 s |
| 15 | LITE | Kai's eyes go from the button to the cracked hinge | (none) |
| 16 | LITE | Max whispers "Not yet. Bigger." | (none) |
| 17 | SEEDANCE | Gloom climbs the wheel | Reference: SET 3 to 5 s |
| 20 | LITE | Gloom grips Kai's wrist, arms shaking | Reference: SET 5 to 6.6 s |
| 21 | SEEDANCE | Kai yells "Go, Gloom!" | Reference: SET at 5.8 s |
| 22 | SEEDANCE | One gold spark, the leap, the cart snaps | Reference: SET 6.6 to 9 s |
| 23 | LITE | Crash into the cotton candy stand, pink puff | Reference: SET 9 to 11 s |
| 25 | LITE | Gloom in pink fluff: "Nobody's cheered for me in three years." | Start frame: SET at about 11 to 15 s |
| 27 | LITE | Max pats Kai's head for the cameras | (none) |

## F2 auto-run and cutting

- Total length: **175 s** = 135 s of scenes + 20 black gaps x 2.0 s (one before the first scene, one between each pair of scenes, one after the last scene).
- Each black gap is a full-screen pure black frame (RGB 0, 0, 0) for exactly 2.0 s. The next scene is built behind the black. If a scene ever takes longer than 2.0 s to build, the Output warns and that one gap is longer.
- The countdown is never shown in F2. Each scene starts on its first frame the moment the black ends and cuts to black on its last frame.
- To cut: split the recording at every black segment. Black segment N is followed by scene N in the table above (the "F2 time" column is the expected start and end, from the moment the black first appears). Scenes R13+R14 and R19 hold two shots each, with a hard cut at 6.0 s into the scene.
- If a scene fails, the Output shows an error, the screen stays black for that scene's slot, and the run moves on to the next scene.

## World attributes

- `workspace.FilmScene` is true while a single scene plays (countdown included) and false when it ends, is stopped or fails. In F2 it stays true for the whole run, gaps included, and turns false at the end or on stop. The townspeople (`world/Life.luau`) read it.
- `workspace.FilmWheelAngle` holds the Ferris wheel still during the wheel scenes (SET, R11 to R29). The real top cart is hidden on the director's screen and a scene cart takes its place.
- The server resets both if the director leaves, and a watchdog resets them 15 s after a scene should have ended.

## Main line

Add this line to `src/server/Main.server.luau`, after the `QuestService` step and before the final `print`:

```lua
step("FilmService", require(script.Parent.FilmService).init)
```

## Notes

- Everything in a scene exists only on the director's screen. Other players see nothing.
- Roblox Studio uses F1 for its help in some setups. If F1 opens help, click into the game view first.
- If the built-in R6 animations fail to load, the actors use pose fallbacks, so the scenes still play.
