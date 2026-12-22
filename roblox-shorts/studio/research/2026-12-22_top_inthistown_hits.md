# The biggest "In This Town" Shorts, and the engines behind them (Dec 22, evening)

**Owner's ask:** "We need a hit ASAP. Keep analyzing the top biggest-viewed In This Town stories and replicate that into our own stories." The owner also mentioned "one last ride" and "I'll let you hang on to my jacket".

**What's new here vs. earlier files.** `2026-12-22_top_hits_study.md` and `scripts/2026-12-22/hit_engine_rewrites.md` worked from **titles only**. This file adds **verified view counts (today), upload dates, the creator's description (often the story's opening lines), and the top comments** for 30+ of the biggest "In This Town" Shorts. Comments let us read the plot, the twist and the lines fans quote.

**Tags:** **[M]** = measured today. **[I]** = our inference. **[U]** = unverified.

---

## Method and limits

- **Source:** YouTube's public web endpoint (`youtubei/v1/next`, the same call the watch page makes, with no login and no cookies), plus www.youtube.com search pages and WebSearch. Fetched Dec 22, about 22:20–22:35 UTC.
- **Got [M]:** exact views, upload date, channel, description, and the top ~12 comments with like counts.
- **Not available:**
  - **Length.** The player call returns `LOGIN_REQUIRED` (a bot check), and we stopped there.
  - **Transcripts.** The transcript call returns HTTP 400.
  - So no hook line is quoted word for word **unless the creator's description repeats it**. Kip's descriptions are written as the story's first lines.
- **Comment like counts** are matched to comments by order in the response. They may be off by one row [I].
- **No Apify, no logins, no cookies, nothing from the owner's PC.** No video, audio or frames were downloaded.
- The base list came from `data/top_hits_2026-12-22.csv` (8,951 rows). This study re-checked every "In This Town" title over 5M views, plus extra searches.

---

## The phrases the owner mentioned

- **"One last ride" [M]:** no big hit uses it. Search turned up **6 fresh copies of "the dead get one last ride / meal / call / train ride"**, all posted Dec 18–22. Each has 3–5,785 views:

| Title | Channel | Views |
|---|---|---|
| He Found a Genius Loophole to Save His Best Friend | @OneRuleTown-r9i | 5,785 |
| In This Town, When You DIE, Your Phone Makes One Last Call | @roblox_medium | 1,425 |
| The Last Ride Home \| In This Town | @HoldThatThought-t5l | 1,395 |
| I Got One Last Train Ride With My Sister | @itsyowiz | 1,229 |
| In This Town, The Dead Get One Last Ride | @imaginewithadi | 660 |
| One Last Meal With Someone You Lost | @VirtuallyViralVids | 3 |

  - **What this means:** the "ride with someone who died" premise is the crowded late-copy trap (finding 8 in the channel stalk). **Don't make that premise.**
  - We use "one last ride" as a **beat** inside a proven engine instead (Script A).
- **"I'll let you hang on to my jacket" [U]:** no Roblox Short with this line was found (YouTube search, WebSearch).
  - **The nearest big hit is a jacket story:** Xenost's **"Mom made me wear a JACKET!"**, **17,439,812 views** (Nov 27), plus Pt 2 at 3,777,630 [M].
  - From its comments: a kid is mocked for wearing mom's jacket, the weather turns absurdly to "the North Pole", and **he shares the jacket even with the kids who laughed at him** ("I don't know why he shared the jacket with the people that were laughing at him").
  - The "Furious 7" goodbye scene is also called "One Last Ride" (8.4M, Movieclips). The owner may be remembering that [I].
  - We use the line as our own in Scripts A and B. Sharing your jacket is the payoff beat in both.

---

## The table: top 25 "In This Town" story Shorts by views [M]

Lengths are unknown for all of them (see Method). Engine codes match the next section.

| # | Title (hashtags cut) | Channel | Views | Uploaded | Premise (description + comments) | Quoted / top comment | Engine |
|---|---|---|---|---|---|---|---|
| 1 | In This Town, You Get 1,000,000 Steps 👣 | Gneef | 36,895,666 | Oct 15 | Everyone gets 1M steps for life; step past it and you die. | "Then why not use cars? That's technically 0 steps" (18K) | **E3** |
| 2 | In This Town, SMART is banned...😭 | Ryex | 15,651,116 | Nov 3 | "Anyone who gets high grades gets taken away… So everyone fails. But Leo discovers something crazy." | Pinned: "So, what is 2+2? 🤔" (4.8K) | **E1** |
| 3 | In This Town, HALLOWEEN is dangerous...😭 | Ryex | 15,374,672 | Nov 1 | "Monsters check people for costumes… But Leo didn't." | "How many plot twists do you want? Him: yes" (923) | **E1** |
| 4 | In This Town, NEVER go outside...😭 | Ryex | 13,413,447 | Nov 2 | Aliens came; the military "takes everyone somewhere safe". Leo finds the secret. | "Based off a real movie called the 5th Wave" (294). Pinned: "Should Leo save Lily or not?" | **E1** + movie plot |
| 5 | In This Town, Eating Food Is DEADLY..🤯🍔 | Revan | 13,130,742 | Oct 6 | A food-sniffing monster (named "Pebble") finds anyone who eats. | "His breath smelled like cheese burgers" (278) | **E1** |
| 6 | You Must Paint To Get Things In This Town 🎨 | GreenBroRants | 10,823,649 | Oct 20 | "Everything was born grey"; you paint things to own them. Twist: the hero is the villain. | "Never knew you had a villain arc" | other |
| 7 | In This Town, the GIANT Only Moves in the DARK | OddlyBlox | 10,292,477 | Dec 3 | "All day the sun keeps him still. All night, my dad's lighthouse does." Then Dad fails. | "throw dad in jail and find someone responsible" (10K) | keeper (E1 variant) |
| 8 | In this town, touching the ground is forbidden | ItsGuestCap | 10,277,833 | Oct 23 | A family moves in. Mom saves the mayor's sons and the town blames her. | "The mom saves people… The town: YoUr GOnNa GEt uS KilLeD!" (4.6K) | **E1** |
| 9 | In This Town, Never Tell It Your Name | Kip Stories | 9,979,659 | Nov 28 | "It waits at the school gate and asks every kid… I've never said mine." A friend says the narrator's name to save himself. | "Watch who u call ur homie". Pinned: "What would you have done?" (1.9K) | **E2** |
| 10 | In This Town, Standing Up Is DEADLY..🤯 | BloxyRiddles | 9,492,728 | Oct 2 | Everyone moves on their heads. | "Light [Yagami] be doing side quests" (760) | **E1** |
| 11 | In This Town, You Can Only Love Someone With the SAME First Letter... | TeamDeam | 9,481,741 | Dec 12 | A rule from your first letter that viewers check on themselves. | "My name is Xyla, I'm cooked" (146) | **E5** |
| 12 | In This Town, Everyone Wears A Paper Bag..🤯😷 | BloxyRiddles | 9,000,580 | Oct 4 | A faceless thing; hiding your face keeps you safe. | "Why is my name so popular now?😭" (1.5K) | **E1** |
| 13 | In This Town, Nobody Ever Gets Sick | Kip Stories | 8,409,667 | Dec 9 | "Every day, somebody has to hurt the Healer… It never stops crying… My name is Kip. I'm 11, and on Saturday it was my turn." | "Why are they hurting the healer and it heals them for free?" (9.1K) | **E2** |
| 14 | In This Town, Sleeping Inside Is DEADLY..🤯😴 | Revan | 8,371,624 | Oct 9 | Everyone sleeps outside. | "What is Toji doing here😭" (2.5K) | **E1** |
| 15 | In This Town, Walking Alone Is DEADLY..🤯 | BloxyRiddles | 8,026,383 | Sep 30 | A ritual goes wrong; four creatures punish them. | "We need a whole story made from this" (906) | **E1** |
| 16 | In This Town, You Pick a Door When You Turn 12 | Kip Stories | 7,589,892 | Dec 12 | Red door = a wish + a red ribbon (you become a puppet). Grey door = you vanish. "I used to think the ribbon was a present." | Pinned: "What Door Would u Choose?" (660). "Basically there's no winning here" (2.6K) | **E2** |
| 17 | In This Town, Every Door Has a Line of Salt🚪🧂 | Phito | 6,717,987 | Nov 22 | Twist: the kid inside the salt circle is the ghost; the real kid is knocking outside. | "Bro was the 'visitor' the whole time" | **E2** |
| 18 | HUSS HUSS HUSS! In this town everybody goes out partying except me 🌌 | Verntix | 6,612,652 | Nov 15 | Meme: a kid works out alone ("I'm locked in"). | "Huss huss huss" (6.7K); kids chant it at school | meme |
| 19 | In this town, lonelier people are quieter | HenreeeBlox | 6,380,861 | Nov 12 | Wholesome, then a comedy twist. | Pinned: "Do you ever get lonely? 🤔". "Why is there always some plot twist after the wholesome video" (8.4K) | heart + twist |
| 20 | PART2: In this town you can never stop dancing | Storybyblues | 6,172,291 | Dec 14 | Comedy. **Not kid-safe** (swearing in the quoted lines). | — | skip |
| 21 | In This Town, Nobody Ever Gets Hurt | Kip Stories | 5,900,307 | Dec 13 | "The Dollmaker keeps a doll of every one of us… Whatever happens to your doll, happens to you. My name is Kip. I'm 11, and my mom is having a baby." | Pinned: "Would you have taken your doll off the shelf?" (1.1K) | **E2** |
| 22 | In This Town, We Live on a Giant Capybara… 🦫😱 | Zaylento | 5,811,835 | Nov 17 | The town is on a giant animal's back. | "DO A PART 2" | spectacle |
| 23 | In This Town, A Game Of Tag Is Deadly💀 | cannonanimates | 5,595,548 | Oct 19 | Being "it" draws a monster. | "All these stories is always Verity💔" (631) | **E1** |
| 24 | In This Town, You Can Whisper a Name to the Monster | Kip Stories | 5,244,266 | Dec 2 | "One name, into its ear, and by morning that person is gone. Everybody hates it out loud. Everybody loves it in secret." | "Bro just say the monster name💀" (4.5K) | **E2** |
| 25 | In This Town, Never Let the Monsters Know You Can See Them | Kip Stories | 5,127,816 | Nov 23 | "One walks me home every day… whispering 'Can you see me?' You just keep walking. Right?" | "BRO BETRAYED ME 🥀" (10K). "He's looking at you". Me: waves (3.1K) | **E2** |

**Next rows [M]:**

| Title | Channel | Views | Engine | Notes |
|---|---|---|---|---|
| When It Waves, You Have to Wave Back | Kip | 4,604,226 | **E2** | Grandpa is the only one who never waves. Twist: the waver was warning them. |
| EVERYONE lives on one block | Ryex | 4,292,841 | **E3** | "If you work hard, you get more blocks." |
| Everybody Can Only Say 100 Words A Day | Timmii | 4,038,896 | **E3** | |
| If You Get Hurt, You Die | Gelo | 3,607,872 | **E1** | |

**Off-format reference:** Xenost, "Mom made me wear a JACKET!", 17,439,812 views (Pt 2: 3,777,630). Engine **E4**.

---

## What the top hits share

1. **The premise shape is one normal thing made deadly, banned or counted.** "In This Town, [NORMAL THING] is DEADLY / banned / you only get N." Food, sleeping, standing, Halloween, being smart, steps. 13 of the top 25 [M].
2. **The first 3 seconds are the rule, then who breaks it.**
   - The descriptions show the opening lines: rule → one-sentence world detail → the narrator's personal stake.
   - "My name is Kip. I'm 11, and on Saturday it was my turn." / "But Leo didn't." / "My grandpa is the only one who never does." [M]
   - The stake comes in the first ~10 s, and it's always **one person** (me, Leo, my grandpa, my dad).
3. **The emotional core is protecting or betraying one person.**
   - Save Lily (Ryex, pinned question).
   - Mom saves the mayor's sons, and the town blames her (ItsGuestCap).
   - A friend betrays you to the monster (Kip ×3: "Watch who u call ur homie", "BRO BETRAYED ME" 10K likes).
   - Dad fails his one job (OddlyBlox: "throw dad in jail" 10K).
   - The comments are angriest and most-liked when **someone close fails or betrays**, or when **the kind one gets punished** (the Healer, 9.1K).
4. **The twist is that the rule protects the wrong thing.**
   - The waver was warning them. The Healer was the good one. The red ribbon makes you a puppet. The kid in the salt is the ghost. "Somewhere safe" isn't safe.
   - In 6 of Kip's 7 hits, the scary or approved thing turns out to be the opposite [M from comments]. "How many plot twists do you want? Him: yes" (923 likes).
5. **The endings are dark or open, and almost never wrapped up.**
   - The commenters' top reflex is "PART 2" or arguing a loophole ("just use a car", "build more lighthouses", "give her new thread": 3.6K).
   - **A loophole the viewer can argue is comment fuel** [I].
6. **Fans quote three kinds of lines:**
   - **Absurd specifics:** "His breath smelled like cheese burgers", "everything was BORN grey", "Mr… Sterling".
   - **Sound gags:** "Huss huss huss".
   - **The creature's line:** "Can you see me?"
   - Also a huge pattern: **"[famous character] doing side quests"**. Verity, Light Yagami, Toji, Mob and a Lois Griffin-style mom appear as background extras, and comments about them get 500–2.5K likes on 8 of the 25 videos [M].
   - That is a **fan-art cameo engine**, and the owner has OK'd homage. Put one recognisable look-alike extra in the background of every video.
7. **Every top creator pins a one-line question** about the hero's choice: "What door would u choose?", "What would you have done?", "Would you have taken your doll off the shelf?", "Should Leo save Lily?" [M]. That matches our either/or rule.
8. **Recurring narrators:** Leo (Ryex), Kip (Kip Stories). Nothing new; it's already in the stalk file.
9. **Movie plots work.** Ryex's 13.4M "NEVER go outside" is openly read by commenters as *The 5th Wave* ("based off a real movie… google it", 294 likes), and nobody minds. This supports the movie-plot lane [M].

---

## The 5 strongest engines, ranked by total views [M]

| Rank | Engine | Shape | Verified views (videos) |
|---|---|---|---|
| **1** | **E1: Normal thing = DEADLY, and the enforcer has a secret** | "In This Town, [everyday thing] is DEADLY/banned...😭" | **≈112M** (10): Ryex ×3, Revan ×2, BloxyRiddles ×3, ItsGuestCap, cannonanimates, Gelo |
| **2** | **E2: Kip's creature rule, where the rule protects the wrong thing** | "In This Town, Never/You Have to [do X to IT]" | **≈54M** (8): Kip ×7 + Phito |
| **3** | **E3: A counted resource** | "In This Town, you get [N] ___" | **≈45M** (3): Gneef 36.9M, Ryex 4.3M, Timmii 4.0M (+ Timmii's wish at 18, 2.8M [U]) |
| **4** | **E5: A self-test rule from your name or letter** | "Only love someone with the SAME first letter" | **9.5M** "In This Town" + 18M "Your Name Picks Your Girlfriend" (TeamDeam; earlier study, not re-checked today [U]) |
| **5** | **E4: The warning comes true, and you share the jacket** | Mom's warning comes true absurdly. The mocked kid shares his jacket even with the bullies. | **21.2M** (2), Xenost (not an "In This Town" title) |

### E1. Normal thing = DEADLY, and the enforcer has a secret
- **Hook:** "In this town, [normal thing] is deadly." The next line names who breaks it: "But Leo didn't."
- **Core:** a rule-breaker protects someone (Lily, the mayor's sons).
- **Twist:** the enforcer or the "safe place" isn't what the town thinks.
- **End:** open, or a part-2 bait.
- **Quotes:** an absurd sensory detail, and a riddle in the pinned comment ("What is 2+2?").

### E2. Kip's creature rule, where the rule protects the wrong thing
- **Hook:** rule → creature detail → "My name is ___, I'm 11, and ___" (the stake).
- **Core:** a friend's betrayal, or a family member's secret (Grandpa never waves).
- **Twist:** the scary thing is the good one, or the approved choice is the trap.
- **End:** dark or open.
- **Quotes:** the creature's line, and "watch who you call your homie".

### E3. A counted resource
- **Hook:** a number a kid can picture.
- **Core:** saving or spending the last one.
- **Twist:** what counts and what doesn't.
- **End:** a loophole debate.
- **Quotes:** maths in the comments.

### E5. A self-test rule from your name or letter
- **Hook:** the viewer checks it on themselves before the story starts.
- **Core:** the hero's letter is the impossible one (Z, X).
- **Twist:** re-read the rule's wording.
- **Quotes:** "My name is ___, I'm cooked."

### E4. The warning comes true, and you share the jacket
- Comedy escalation into a kindness payoff.
- The most-liked complaint is the kindness itself ("why did he share it with the people laughing at him").

**Not in the top 5:**
- **Keeper:** "Dad's lighthouse keeps the giant still", 10.3M as a single video. Copies of "giant + music stops" are now saturated (10+ found).
- **Heart-reunion "last ride":** crowded and cold, under 6K each.
- **Laughing is banned:** **25+ copies** in one search today. Dead premise.

---

## What we do with it (feeds `scripts/2026-12-22/hit_scripts_v1.md`)

1. **Script B uses E1, our #1 engine**, with E2's stake line and E4's jacket share: "In This Town, If You Shiver, the Frost Man Hears You".
   - **Copy check today [M]:** 2 cold-rule copies appeared on Dec 20, both with no creature:
     - "If you complain about the cold, you freeze solid": 10,243 views.
     - "If You Say 'I'm Cold' Your Feet FREEZE": 4,681 views.
   - The winter-cold lane is warming up but not saturated. Our version is different in kind: a giant you can picture, the jacket sacrifice, and the protector twist.
   - **Post it this week or not at all.**
2. **Script A uses E3** (a counted resource), carrying the owner's "one last ride" and "hang on to my jacket" as beats: "In This Town, Every Bike Gets 1,000 Rides".
   - Searches for bike rides and counters found **no copies** [M].
3. **Script C uses E5** (a letter rule viewers check on themselves), with a heart twist.
   - **Copy check [M]:** the premise is proven but now being copied.
     - TeamDeam's "Your Name Decides Your Pet..." got **787,919** views (Dec 15).
     - 3 copies since then are under 3K: a dinosaur version (1,067), "first letter picks your pet" (9), "Your Name Decides What You Can Own" (2,782).
   - That is under our 5-copies cut-off, but close. **It's the riskiest of the three on freshness.**
4. **Every script:**
   - One fan-art look-alike extra in the background (the "side quests" engine).
   - A pinned either/or question about the hero's choice.
   - A Kip-style description: the first 2–3 story lines, ending on the stake.
5. **Before posting:** re-search the exact title the same day. If 5 or more copies under 10K appeared, re-title.
