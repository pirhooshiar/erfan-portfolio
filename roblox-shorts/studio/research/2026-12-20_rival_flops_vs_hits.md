# Rival flops vs hits (Channel Researcher, Dec 20, 2026)

**Question:** inside one rival channel (same look, same voice, same posting time), what separates a Short that
gets millions from one that stalls? Follow-up asked for in `2026-12-20_lasenu_viral_roblox_shorts.md` ("study the
flops, not just the hits").

**Channels (4):** Xenost, Custki (the two named in HOOKS.md) plus Bloxy Productions and TeamDeam (the two in
`rival_storytelling.md`). Study only: we take mechanics, never a story, character or line.

| Channel | Handle | Channel ID |
|---|---|---|
| Xenost | @Xenost-j3i (2.41M subs) | UC6VBobwMlMuAQPcc04ImdLQ |
| Custki (PT/BR, titles localized to EN) | @Custki | UCieWWOnmFlS6HGIz9vz0fOg |
| TeamDeam | @TeamDeam | UC8gew-znaaBaCwq8rgSscgg |
| Bloxy Productions | @TheBloxyProductions | UCpj-i0cqQ95L67rcKE5LWmA |

Note: `@Xenost` is an empty 2011 channel, not the rival. The real one is `@Xenost-j3i` (its Shorts match the HOOKS.md
list, e.g. "My brother can't feel pain."). Several copycat "Xenost" channels exist; ignore them.

---

## 0. How the data was pulled, and why the sample is small

- **RSS feed** (`/feeds/videos.xml?channel_id=…`), pulled Dec 20 ~20:40 UTC: last 15 uploads per channel with
  **exact** view counts. Problem: Xenost posts every 3 h and TeamDeam/Custki 4–8 times a day, so **almost every
  feed video is under 3 days old** (Xenost: all 15; TeamDeam: 14 of 15; Custki: 10 of 11 Shorts). The feed alone
  could not answer the question.
- **Channel Shorts tab** (public channel page, not a watch page; no cookies, no API, no Apify): newest 48 Shorts per
  channel, in upload order, with **rounded** view counts as YouTube shows them ("7.7 million views"). Rounded
  numbers below are quoted exactly as that page shows them. Where a video is also in the feed, the exact feed number
  is given too.
- **"Under 3 days old" filter:** the Shorts tab has no dates. Ages were anchored with the feed's dates and the
  channel's cadence (Xenost uploads exactly every 3 h; tab positions ≥ 24 are ≥ 3 days old). TeamDeam, Custki:
  everything older than the oldest ≥ 3-day feed item. Bloxy: dates known from the feed and from the Dec 17 Apify
  pull already in `analytics/2026-12-17/rival_bloxy_stats.json`.
- **Eligible pool:** Xenost 24 Shorts (~3–6 days old), TeamDeam 34 (~3–10 days), Custki 38, Bloxy 40 (Nov 21–Dec 17).
- **Length:** not in the feed or the Shorts tab. Known only for Bloxy (from the Dec 17 repo data). For the others,
  "unknown".
- **Thumbnails:** `oardefault.jpg` (the vertical Shorts cover) for each pick, stored outside the repo in
  `/home/user/rivals_study/`. 12 extra covers were pulled to test two thumbnail hypotheses.

**Honesty box:** 3 hits vs 3 flops per channel is 24 videos total. Views are a lifetime total, not APV or
"viewed vs swiped". We can't see their retention, their first 3 seconds, or how YouTube's seed batch reacted. Pattern
counts (medians by title type) cover 136 Shorts but are still correlation from 4 channels in one month. Treat
everything below as **strong hints**, not laws.

---

## 1. Xenost (eligible: 24 Shorts, median 1.9 million, range 497 thousand – 7.7 million)

| | Video | Views (Shorts tab) | Title |
|---|---|---|---|
| HIT 1 | wWD30v0UBjM | 7.7 million | My dad got a SUNBURN! |
| HIT 2 | G7QXpcdkgbU | 7 million | Never let Dad pick you up from SCHOOL! |
| HIT 3 | esPBdTFecFQ | 6.5 million | Mom answered the PHONE! |
| FLOP 1 | GbzgnzlI-Gg | 497 thousand | Never pick up my baby sister's SPOON! |
| FLOP 2 | uQdE3YIMy9Y | 576 thousand | Dad said, "Do I look like an ATM? |
| FLOP 3 | OVPgwn4Lrjc | 776 thousand | My best friend has a CRUSH! |

**Title / premise:** same template on all six (short first-person sentence, one CAPS word, "!"). None use "In this
world". Hits are **a parent doing something physical and embarrassing in public or at home** (a giant dad sunburnt, a
giant dad at the school gate, mom on the phone). Flops are a **quote** ("Dad said…"), a **small object** (sister's
spoon) or a **side character's crush**, where the main character isn't a parent.
**Topic counts (24 eligible):** titles with "dad" median 2.1 million (n=9) vs 1.7 million others; mom/grandma/uncle
2.35 million (n=4); sister/brother 1.15 million (n=2); "crush" 776 thousand (n=1); "In this world…" 1.4 million
(n=3) vs 2.0 million others.
**Thumbnail:** no difference that holds. Hits and flops use the **same giant muscular dad**, 1–3 characters, bright
colours, one burned-in caption word ("SHIRT", "HELD" / "IT", "YOUR"). Hit 2 and flop 3 even share a gag (the dad
holding a handwritten sign). Biggest face: hit 1 (dad fills ~60% of the frame, worried); flop 1 has the smallest
faces (~15%, angry girl, cluttered table).
**Length:** unknown (repo data from earlier: top Xenost hits run 35–61 s, PRODUCTION.md).
**What separates them:** the **premise's star**. The giant-parent gag is the channel's engine; Shorts where the
parent is the subject and something happens *to his body or in public* hit 6–8x the flops. Note Xenost's floor is
high (worst eligible = 497 thousand): the channel has momentum, so its "flops" are still big.

## 2. TeamDeam (eligible: 34 Shorts, median 2.95 million, range 48 thousand – 18 million)

| | Video | Views | Title (hashtags cut) |
|---|---|---|---|
| HIT 1 | m_9HHBSBDpw | 18 million | Your Name Picks Your Girlfriend... |
| HIT 2 | RZn5D2RWWUY | 11 million | Boys Get the Day, Girls Get the Night… |
| HIT 3 | QRuflJUMzaE | 9.2 million (feed, exact: **9299557**) | If Your Name Is INSIDE Her Name, She Loves You FOREVER... |
| FLOP 1 | J1ydGpNnJ70 | 48 thousand | In This Town, You Can't Stop DANCING When Your Crush Walks By... |
| FLOP 2 | jdVgftSImLE | 67 thousand | In This Town, Your Crush Becomes a MAGNET... |
| FLOP 3 | J75LQRyKpC8 | 77 thousand | If You Look At Your Crush Your Eyes Becomes Hearts... |

**Title / premise:** the biggest spread of any channel (375x). Hits are **a rule the viewer can test on
himself right now** (your name, your gender). Flops are **a cute body effect around a crush** (dancing, magnet,
heart eyes) that the viewer can't check and that has no stakes.
**Counts (34 eligible):** titles about name/letter median **4.4 million** (n=20) vs **259 thousand** others;
"In This Town…" median **117 thousand** (n=6) vs 3.25 million; "crush" **77 thousand** (n=5) vs 3.2 million. Note
"love / date / marry" isn't the problem: those titles have a median of 6.3 million (n=10). Romance with a checkable rule
works; romance as a magic gag doesn't.
**Thumbnail:** all auto-style frames with one caption word ("in", "my", "had" / "contest", "of", "my"), 1–2 small
Roblox characters, ~10–20% of the frame, no big emotion. One real difference: **2 of 3 hits show the character's name
as an on-screen label** ("Hannah", "Gus"), so the cover itself shows the rule. Flop 3 has no vertical cover at all
(only the 4:3 fallback exists): a technical miss.
**Length:** unknown here. (`rival_storytelling.md`: their earlier 2:00 "power except me" Shorts flopped at 18–80k.)
**Big confound:** all six "In This Town" Shorts and most crush ones are the **oldest** in the pool (tab positions
34–44, before the name run started at position 33 with the 18 million hit). Newer-half median 4.1 million vs
older-half 529 thousand. So part of the gap is channel momentum, not the premise alone. But the turn came **with** the
premise switch, and the channel never went back.

## 3. Custki (eligible: 38 Shorts, median 2.15 million, range 216 thousand – 10 million)

Titles: Portuguese originals (EN titles YouTube shows to English viewers in brackets).

| | Video | Views | Title |
|---|---|---|---|
| HIT 1 | CL1vjav7lA8 | 10 million | NÃO CAIA 😭 (DON'T FALL 😭) |
| HIT 2 | EJvTMvC9v2s | 8.3 million | NÃO CRUZE A LINHA 😭 (DO NOT CROSS THE LINE 😭) |
| HIT 3 | CGxqO1_X0E0 | 5.3 million | SOU O PRÍNCIPE SECRETO 😱 (EN title: "V1 PRINCE v2 EN") |
| FLOP 1 | iiXJIOdApuw | 216 thousand (feed, exact: **216442**) | SOZINHOS NO ESPAÇO 😳 (ALONE IN SPACE 😳) |
| FLOP 2 | vPTy857L_og | 218 thousand | NÃO SUBA A CACHOEIRA 😭 (DON'T CLIMB THE WATERFALL 😭) |
| FLOP 3 | bKGmDn4iYzE | 519 thousand | SOU O MAIS FRACO 😭 (EN title: "THE NOBLES FULL MOVIE PT") |

**Title / premise:** 2–4 word CAPS command + emoji. "NÃO [verb]" prohibitions median **3.3 million** (n=22) vs 1.8
million others. Crush/romance (😳, CRUSH, NAMORADA) 1.7 million (n=3) vs 2.6 million. Flop 1 is a cut-down of a
long-form crush video (its long version: 182549 views in the feed). Flop 2 shows the prohibition format alone
doesn't save a weak world.
**Telling detail:** hit 3's **English title is a file name** ("V1 PRINCE v2 EN") and it still got 5.3 million. In the
Shorts feed, the title is a small lever; the opening seconds carry it.
**Thumbnail:** this is the one channel where the look differs. **All 3 hits are classic blocky Roblox characters**
(plain faces, one character close at 40–60% of the frame, calm or worried). **Flops 1 and 2 use an anime-style girl**
(big shiny eyes, blush, fangs), a different art style from the channel's usual look. Check with 6 more covers: the
next 3 highest (4.5, 4.4, 4.0 million) are all blocky; of the next 3 lowest (560, 564, 699 thousand), one is a
plush-toy creature (off-style) and one a dark horned villain at burning ruins. Off-style look in 3 of 6 low covers, 0
of 6 high. The recurring hero (green ushanka, white suit, red tie) appears in both hits and flops, so he isn't the
reason.
**Length:** unknown.

## 4. Bloxy Productions (eligible: 40 Shorts, median 2.9 million, range 397 thousand – 15 million)

Exact numbers here are from the Dec 17 Apify pull already in the repo (not re-pulled); Dec 20 Shorts tab in brackets.

| | Video | Views (Dec 17, exact) | Length | Posted | Title |
|---|---|---|---|---|---|
| HIT 1 | r0zFK83k9CM | 14808313 (15 million) | 2:34 | Dec 7 | They Become Your MOM. |
| HIT 2 | x8pRVbYyX6Y | 13483521 (13 million) | 2:51 | Nov 26 | Last Words Become YOUR SUPERPOWER. |
| HIT 3 | 6v___rXhs7c | 12430957 (12 million) | 2:38 | Nov 22 | They Become Your Friend FOREVER. |
| FLOP 1 | fLjHk6vueQw | 392789 (397 thousand) | 2:38 | Nov 26 | You Can FLY Until You LIE. |
| FLOP 2 | wKGj7Pp3GEg | 422272 (430 thousand) | 2:49 | Nov 29 | Every Hero Has A Villain. |
| FLOP 3 | OCJPd9mWTAw | 583337 (589 thousand) | 2:39 | Nov 28 | You Can Change Anything BORING. |

**Title / premise:** hits are about **a bond with a person** (mom, a friend forever, someone's last words, so loss).
Flops are **a power or mechanic** (flying, hero vs villain, changing boring things). "Become" titles median **12.5
million** (n=4); titles naming mom/dad/friend/twin/baby/old man median **5.3 million** (n=8) vs 2.25 million;
power/hero/wish titles 2.2 million (n=6) vs 3.05 million.
**Length:** no difference (hits 2:34–2:51, flops 2:38–2:49). Same era (Nov 22–Dec 7), so age isn't the cause.
**Thumbnail:** hits are indoors (classroom, school hallway, school steps), 1–3 smiling characters at 20–40% of frame.
All 3 flops are outdoors with the same smiling cartoon sun in the sky, wider shots. Tested on 6 more covers: a 9.7
million hit (Brush The Monsters Teeth.) also has the sun, outdoors. **Rejected**: the cover setting doesn't explain it.

---

## 5. What separates hits from flops, across all four

1. **The premise, not the picture.** In every channel the same look, voice, length and cover style produced both
   10x hits and flops. The covers are auto-style frames with one caption word; we found no face-size, colour or
   text pattern that holds on all 4 (one exception: Custki's off-style art, §3).
2. **Hits put a person the viewer cares about at the centre** (Bloxy's mom/friend, Xenost's dad); **flops lead with a
   power, a gadget or a body gag** (Bloxy's fly/hero, TeamDeam's crush magnet, Xenost's spoon).
3. **The best rules are self-checkable.** TeamDeam's "your name decides…" (median 4.4 million, n=20) makes every
   viewer test the rule on himself. That's comment bait built into the premise, with no prize.
4. **"In This Town / In this world" as the title opener underperforms** where we can measure it (TeamDeam 117
   thousand n=6; Xenost 1.4 million n=3, both under the channel median). The rule should be in the title, without the
   preamble.
5. **Crush as a cute magic effect flops** (TeamDeam 77 thousand n=5, Xenost 776 thousand n=1, Custki 😳 1.7 million n=3).
6. **When a premise family hits, they mine it**: TeamDeam 20 name Shorts, Custki 22 "NÃO…" Shorts, Xenost a dozen
   giant-dad Shorts. The run's hit rate stays above the channel's own median.

---

## 6. Five rules for Blokko

Status vs `studio/brain/RETENTION_PLAYBOOK.md` (v1, Dec 19). The Playbook is about retention inside the video; most
of this is about the premise, so most rules are **new** rather than in conflict.

| # | Rule | Evidence | vs Playbook |
|---|---|---|---|
| 1 | **Pick the premise that puts a person at the centre (parent, sibling, best friend), not a power.** The rule must change a relationship ("they become your mom"), not just give an ability. Powers only as a tool inside a family story. | Bloxy "become"/family titles 12.5M / 5.3M median vs power titles 2.2M; Xenost dad/mom titles above median; HOOKS.md "overpowered family member" is Xenost's #1. | **New.** Fits Playbook rule 3 (one spine: a person wants, tries, fails) and the rival_playbook "heart person" beat. |
| 2 | **Make the rule something a 10–14-year-old can check on himself** (his name, birthday month, height, eye colour, seat in class). Let the viewer's own answer be the comment. No prize, no "comment to unlock". | TeamDeam name rules 4.4M median (n=20) vs 259k for the rest. | **New.** Matches the Playbook's spirit of a story-native CTA (and the lasenu report's "no reward" rule). Keep it kid-safe: friendship or "best friend" rules, not dating/marriage like TeamDeam. |
| 3 | **Title = the rule itself, short, one CAPS word, no "In this world / In this town" preamble.** e.g. "Your NAME decides your best friend." Keep "In this world…" as the spoken first line if wanted, not the title. | "In This Town" 117k median (TeamDeam, n=6); "In this world" 1.4M vs 2.0M (Xenost, n=3); Custki's 2–4 word commands. | **Neutral to Playbook** (rule 1 says the rule happens in frame 1, which still holds). **Contradicts HOOKS.md**, which lists "In this world…" as the #1 hook shape: use it in the voice, drop it from the title. |
| 4 | **When one premise family beats our median by 2x, make 3–5 variations in the next week** before moving on (same rule shape, new object). Retire a family after 2 flops in a row. | TeamDeam's 20-Short name run; Custki 22 "NÃO…" Shorts; Xenost giant dad. | **New.** Not covered by the Playbook. Works with its "change one thing per test" rule: the family stays fixed, only the object changes. |
| 5 | **Keep one consistent look and spend the effort on the premise and the first seconds, not the cover.** No off-style characters (anime, plush) in an otherwise blocky Roblox world; don't design custom covers. Length isn't a lever either. | Covers didn't separate hits from flops in 3 of 4 channels; Custki off-style art in 3/6 low covers, 0/6 high; a 5.3M hit with a file name as its English title; Bloxy hits and flops all 2:34–2:51. | **Matches** Playbook rule 6 ("pictures are not our problem, story beats are") and the Hype Editor feed ("spend effort on meaning, not more cuts"). **Doesn't test** the lasenu "big face in frame 1" idea: covers aren't frame 1, so that needs our own A/B. |

**Avoid:** crush stories as a magic gag (rule 5 in §5). If a crush appears, give it a rule with stakes, and keep it
age-appropriate.

---

## 7. Gaps and next step

- No retention, swipe rate or first-3-seconds data for rivals: we compared premises and covers, not openings. A
  frame-by-frame opening check needs the videos themselves, which the bot wall blocks.
- Xenost's eligible pool is only ~3 days wide; TeamDeam's flops cluster in an older, slower period (confound, §2).
- Re-run this in 2 weeks from the same feeds + Shorts tabs (cheap, no keys) to see if the patterns hold.
- Raw files (feeds, Shorts tab pages, covers) are in `/home/user/rivals_study/`, outside the repo. No rival images are
  in this repo.
