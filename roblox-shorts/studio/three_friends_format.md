# The three-friends format (Franklin, Trevor, Mikey). Follow it every time.
1. Kids: simple Roblox blocks, drawn cartoon faces that change with every line, clean clothes, layered hair.
2. Places: look real. Every surface has a worn, photographed-looking material (brick, concrete, wood, carpet, metal, glass with a room behind it), real plants, small everyday objects. Never flat toy colours, never plain painted walls. Code: render/blender/sold_real.py, real_sets.py.
3. Light: real sun outside, lamps and windows inside, soft open shadows. Grade: "real" in toon_look.py.
4. Colour: calm in the background, so the kids are the brightest thing in the picture.
5. A cut about every second, a new face on every line, everybody in the shot acts.
6. A new place is shown to the owner as pictures before anything is rendered.

# Measured from three hit videos of this format (Dec 31, 2026): hit these numbers
| | The three hits | Rule |
|---|---|---|
| Story length | 2:50, 2:52, 2:54 (+2.5 s ending) | 2:40 to 2:55 |
| Words | 715 to 806, 4.2 to 4.6 a second | about 4.5 a second |
| One spoken sentence | 4.4 to 5.8 words | short; hardly ever over 14 |
| Pause between lines | 0.08 s, never over 0.2 s | cut every pause to 0.08 s |
| Voice changes | every 1.4 to 1.7 s | three friends and the villain interrupt each other |
| Cuts | one every 0.9 s, longest 2 to 4 s | same |
| Narration | 14 to 22 lines, 11 to 14 words, 19 to 34 % of the time | only for things that HAPPEN (past tense), then straight back to the characters |
| Boom hit (2.7 s, double) | 17 to 33 times, right on the dumb line or the reaction | same |

Story: line 1 (3 s) says where we are and what went wrong. The villain talks at 3 s. The clueless friend does his first dumb thing by 5 s. A new problem every 10 to 15 s, always caused by him. He is calm and polite, everybody else screams. The narrator is one of the friends, same voice in both jobs, and gives him a new funny name each time. Something from the start comes back at the end. The last line is his name, screamed, over his worst mistake.
Voices: clueless friend highest (about 360 Hz), narrator 300, angry friend 230 to 290, villain 250 and rough. All fast, all loud, nobody sounds like reading.
Music: one light, quiet loop (109 beats a minute, comes round every 8.8 s, no bass) under everything; it never stops and never covers a word. Right after the last scream it hits loud with full bass for 2.5 s over fast black-and-blue flashes of the story. End.
Captions: white, capitals when shouting, the key word red.

Our own music for this format (Dec 31, 2026): `render/shots/sold1/beats.py` makes three original loops at 109 beats a minute (sneaky, goofy, chase). Each has four layers: tune alone, bass, light percussion, full band. Turn a layer on when the story gets worse; everything hits after the last scream.
The echo shout ("fuhh") goes right AFTER the line where something crazy happens, about every 10 to 15 s, never on top of a word that matters.
Music order: sneaky tune right up to the first dumb line, then the echo shout + a deep bass hit + the beat all land together (never silence), the song opens up loud with its sliding bass for one second, then the talking comes back and the song drops under it.

Volumes measured in the hits (the way ears hear it, against the talking): quiet opening music 12 dB under, song under the talking 14 to 15 dB under, shout about as loud as the talking, song alone at the end 3 dB under. Ours: exactly the same numbers (owner's choice, Dec 31). Whole file about -16.7 LUFS like theirs.
Voice tool warning: its line times drift up to 7 s in long takes. Always run align_lines.py + recut_lines.py, then check_lines.py (three lines at a time) before sending. Calm Mikey lines come out deep: lift them to about 235 Hz.
