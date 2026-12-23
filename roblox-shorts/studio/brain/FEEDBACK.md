# Director's feedback (routed to one manager each)

Newest first. The named manager turns each note into a rule in `LESSONS.md`, tells their lead, and
marks it DONE here.

- **Dec 17 · ep06 · → Animation Manager:** We paid for the Zack laughing clip and the final cut
  still showed two stills. Fixed: clip now plays 44.4–46.3 s, cut to land on the tears.
  Rule added to LESSONS (Animation) + `pipeline/check_assets.py` must pass before SHIP. DONE
- **Dec 17 · ep06 · → Sound & Edit Manager:** Hook card dropped "POWER." Fixed in render.py. DONE
- **Dec 17 · ep06 · → Writers' Room Manager:** Captions said "Zach". Names are set in the script and
  used everywhere. DONE
- **Dec 17 · ep07 · Director: APPROVE.** 64.0 s, opening score 22.2, pacing OK, check_assets PASS
  (24 clips all in cut), main conflict ("I'm Brock") on screen by ~8 s. Look C reads Roblox, matte,
  natural skin, no LEGO.
- **Dec 17 · ep07 · → Animation Manager:** the s11 clip "two kids shove the small boy into a locker and
  slam the door" was blocked by the safety filter (refunded). Not retried; s11 ran as a 2.5 s still.
  Lesson: for bullying beats, animate the reaction (laughing, door swinging) not the shove itself. LOGGED
- **Dec 17 · ep07 · → Art Manager:** two close-ups of a hand (phone, cupcake) came out with human
  fingers. Rerolled as medium shots with "mitten hands, no fingers". Avoid hand-only close-ups. LOGGED
- **Dec 17 · owner (via Studio page) · → Writers' Room Manager:** lean into superpowers + horror, kid-safe (spooky, not gory). Written into PRODUCTION §2, LESSONS, IDEAS, HOOKS; ep08 (Fri) is the first horror episode, in the pure Roblox look. LOGGED
- **Dec 17 · owner (via Studio page) · → Operations Manager:** Blokko Part 2 unparked, ships Fri ~noon as ep08 in pure Roblox look; horror moves to ep09. Calendar, BLOKKO_SERIES, PARKED.md, LOG, agents.json updated. LOGGED
- **Dec 17 · owner · → Writers' Room Manager:** "Keep it consistent, fast paced… the first 20–30 s is good, then the middle to 1:10 is dull, going back and forth, repeating… no filler words. Keep it moving." Applies to all our videos. ep07 narration rewritten (middle tightened, clear stake "my last chance", repeats cut), same clips, re-timed; 83.7 s. Rule added to LESSONS Writers' Room and the story manager checklist. LOGGED
- **Dec 17 · owner · → Art Manager:** "I like this visualization more [horror ep07]. Make it as Robloxy as we can… the Pixar thing is a whole other genre; we could test it later when we pick up." PURE Roblox is the default look (D10); look C parked after ep08. PRODUCTION §2/§4c, LESSONS Art, style.md updated. LOGGED
- **Dec 17 · owner · → Writers' Room Manager:** hire someone to watch the Script Writer and the narrator: hook → what's going on → who's the bad guy → hype it up → boom → trade-off, CTA in it. Hired the Hype Editor (`managers/hype_editor.md`), with `pipeline/check_story.py` as gates before credits and after narration. First run: ep07 v2 PASS; ep08 FAIL (no hidden CTA, last line doesn't turn to the viewer, "just" x2). LOGGED
- **Dec 17 · owner · → Art Manager:** "The arms need to be a lot bigger… we're almost there animation-wise; the main thing is the story flow." Arm rule added (LESSONS Art, PRODUCTION §4c). Test: hero ref v2 + 1 scene (2 credits); arms wider, close to the rival. Compared our frames with Bloxy's top 6: our lighting and motion are more polished, theirs reads more like real Roblox. Story is the bigger gap. LOGGED
- **Dec 17 · owner · → Writers' Room + Growth:** "Their stories are jokes kids like and they progress; ours stall… 1.5 min shouldn't be an issue, it's the storytelling… drop-off after 30–40 s." Length up to ~90 s OK (D11). Jokes-all-the-way rule added. ep08 narration v2 (goal + CTA, same clips, 66.2 s) and Blokko Pt 2 v2 (new-viewer opening, 59 s). "In my town" opening saved for ep10+ as A/B T1. Hired the Test Planner (AB_TESTS.md). LOGGED
- **Dec 17 · owner · → Writers' Room (Hype Editor):** "The unibrow part makes no sense… that first transition isn't good, the story is cool but the beginning is shit." ep08 v3: first 4 lines rewritten to match the clips (rule stated plainly, "I woke up… huge", "Big hands. Big feet. Somebody else's pajamas.", mirror). Same clips, re-timed, 70.8 s. Rule added: the opening matches the picture, in order. LOGGED
- **Dec 17 · owner · → Operations + Writers' Room:** "that was a big slip… we don't want anything like that again." Cost of the slip: no image/clip credits (clips were fine), 3 extra voice takes. Root cause: no step compared the words with the pictures. Fix: storyboard gate (`pipeline/storyboard.py`) before any animation credits; Hype Editor + Art Manager sign PASS. Tested on ep08 v1: shows the unibrow line under a picture with no unibrow. LOGGED
- **Dec 18 · owner · → Writers' Room + Growth:** "i dont want to make it super kids alright i wanna make it so teens like it too." D14 logged. ep07 title, caption, hashtags and comments rewritten in a teen tone before posting (video unchanged). Script Factory, Hype Editor and Comment desk apply it from the next round. LOGGED

## Dec 23, 2026: future videos crazier, challenges first
- Owner: "stop doing these lame ass stories... we need a cooler, more, I don't know... The challenge videos did well." Then: "make the Frost Man a little bit crazier, cooler, less glitch, less hiccups... I'm excited for the final version. I just meant for future references."
- So: finish the five stories already made (Frost Man gets ground shakes and bigger hits). NEW work = short challenge videos and wilder ideas with an anticlimactic twist, not more long sweet stories.
- First one written: scripts/2026-12-23/challenge/02_find_the_fake.md
- Owner rejected "Find the Fake": wants rage-bait for both sides on a hugely popular game, a strong hook, "let's settle this once and for all", counting comments + likes. Script: scripts/2026-12-23/challenge/03_lets_settle_this.md
- Voice: owner's cousin (13-14) says the narrator "sounds a little depressed. Make it more energetic." New default for challenge videos: Adam with stability 0.22, style 0.75, speed 1.12 (scratch take settle_v4).
- "Let's Settle This" (Steal An Egg): first 12 min on YouTube = 81 engaged views, 46% stayed / 54% swiped (tiny sample). Owner: "pretty bad number", wants a different hook. Hook B built (assemble_settle.py --hook b): cage slam in frame 1 + "Girls can't steal one egg without getting caught!" first.
