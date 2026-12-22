# What the top "In this town / In this world" channels did to win (Dec 22)

We copy their methods, never their content. No premise, line, character or title below is ours to use.

**Tags:** **[M]** = measured from public pages today. **[I]** = inferred (our reading, not proven).

---

## The 10 findings that matter (one screen)

1. **The story engine is the same everywhere. The packaging and the rhythm are what differ.** We already have the engine (see `rival_storytelling.md`). [I]
2. **Families make the hits.** Each channel's hits come in runs of one premise shape. TeamDeam has 40+ "your name decides who you love" stories. Ryex has 15+ "In This World, X is deadly". Gelo has 40+ "Nobody Can X". Kip has 20+ "In This Town, never/nobody…". [M]
3. **A family wears out.** OddlyBlox's giant run went 10M, then 2.3M, 113K, 246K, 1.4M, 38K, 62K, 114K. Ryex's last two did 97K and 40K after months of 1M+. [M]
4. **Spamming kills a channel.** Gelo went to about 8 posts a day with "!!!" titles. Its new Shorts now get 1–20K, down from 1–17M. [M]
5. **Big views don't need daily posts.** ItsGuestCap (35M, 29M, 22M) posts about twice a week. Ryex posts every 3–4 days and 77% of its Shorts pass 1M. [M]
6. **The right format hits fast.** Ryex and Gelo hit 1M by their 3rd story, Kip by its 7th, and Phito and OddlyBlox by their 11th. ItsGuestCap posted 93 non-story clips with no 1M hit, then its first story did 2.7M. We are 12 Shorts in with nothing over 1.3K. That is a signal to change something, not to wait. [M]/[I]
7. **Their floor is about 30× ours.** Phito is the closest match to us: new, original stories, 11K subs. Its Shorts get 25–80K. We get about 1K. Kip has never had a Short under 10K. [M]
8. **Late copies of a big premise get nothing.** Search "everyone can see your lies" and you find 15+ copies at 1–8K views. Our "Every Lie Shrinks You" got 379. [M]
9. **Short titles that state only the rule win. "…except me" titles lose.** Our titles run 11.5 words on average. Theirs run 5–9 (Gneef 5). On TeamDeam, Gelo and Phito, the "except me / mine is the bad one" titles do worse than the channel's middle Short (TeamDeam 82K vs 313K). [M]
10. **Compilations flop for everyone, and no one promotes a Roblox game.** Kip's compilation got 8K, OddlyBlox's 4K and 2.7K, Phito's 359, ours 20 and 58. Kip, TeamDeam and OddlyBlox each put a Roblox link on the channel page, but none of their latest uploads mention a game. [M]

---

## Method and limits

- **Sources:** plain curl on www.youtube.com, on Dec 22, roughly 14:00–14:20 UTC.
  - Each channel's /shorts tab, with the page's own "load more" calls, to get every title and view count.
  - Each channel's public RSS feed (`/feeds/videos.xml`), which gives the newest 15 uploads with exact dates, view counts and descriptions.
  - Search results, for ages ("4 months ago") and to find channel handles.
  - oEmbed, for the author of a given video.
- **Thumbnails:** six hit thumbnails were viewed once, in a temporary folder, then deleted. Nothing was saved in the repo.
- **Blocked:** watch pages returned Google's "sorry" bot page on the first try, so I stopped there.
  - So we have **no runtimes, no pinned comments and no full descriptions** for older Shorts.
  - Our Dec 17 runtimes still stand: 2:14–3:00 for TeamDeam and Bloxy (measured then).
- **No Apify, no cookies, nothing from the owner's PC.** No videos or transcripts were downloaded.
- **View counts favour older uploads.** A 4-month-old Short has had more time to collect views. "Hit rate" is the share of a channel's Shorts showing ≥1M today.
- **Upload order is the /shorts tab order.** If a channel deleted old Shorts, its "first upload" is only the oldest one still up. TeamDeam is likely such a case: the channel is from Nov 2024, but its oldest Short still up is about 4 months old. [I]

---

## Per-channel table

| Channel | Subs / Shorts | Posting rhythm [M] | ≥1M share [M] | Before the first 1M hit [M] | Families, Part 2s, recurring characters [M] | Titles [M] | Descriptions [M] | Roblox link [M] |
|---|---|---|---|---|---|---|---|---|
| **ItsGuestCap** @Itsguestreal | 699K / 167 | About 2 a week (15 uploads, Oct 18–Dec 21) | 28% overall; ~55% since it switched to stories. Median 178K. | 93 flops (facts, "pick a SCP" clips). Its 1st story did 2.7M. | Runs of about 10: sad "He… until…" stories, then "The boy who could…", then "In this world, everyone…", now one-word worlds ("Whirlpool 🌀" 16M, "Pencils and Erasers ✏️" 22M). No Part 2s. | Median 8 words. Emoji in 122 of 167. Always "#roblox #viral #shorts" in the title. | Empty | None |
| **Kip Stories** @Kipstoriess | 144K / 72 | About 3 a day lately; oldest Short up is about 1 month old | 26%. Median 584K, none under 10K. | 6 (73K–659K) | "In This Town, Never/Nobody/You Have to…". Premises repeated after a hit: Door at 12 (7.5M), Golden Slide (4.7M), Cake at 12 (877K); Nobody Gets Sick (8.4M), then Nobody Gets Hurt (5.8M). Recurring narrator: "My name is Kip. I'm 11." | Median 9 words, few emoji. Now testing short titles ("Respawn 🔄" 474K, "Red = you're The Monster" 1.8M). | The first 2–3 lines of the story in first person ("I'm eleven, and I've never been cold…"), then hashtags. No questions. | A roblox.com/join link on the channel page. What it points to isn't shown. |
| **TeamDeam** | 1.07M / 193 | 4–5 a day, on fixed clock times (02, 06, 11, 16, 21 UTC) | 30%. Median 313K. | Unknown (older Shorts likely deleted) [I] | The name/crush family: 40+ variations in about 2 months, still 1–3M a few times a week. It went through long dry spells (about 80 Shorts with few hits) before finding it. | Median 9 words. Title Case, one CAPS word, "…", "#roblox #robloxstory #usa". | Empty | Roblox profile: "follow me to join me in games". No game of its own. |
| **OddlyBlox** | 21.6K / 20 | Bursts, about 0.75 a day (Dec 1–20) | 15%. Median 48K. | 10 (12K–64K) | The giant family: 7 follow-ups, fading fast (see finding 3). | Median 10 words. Caps on key words ("GIANT", "DARK"), "…". No emoji. | Hashtags only. Sometimes one story line. | A Roblox community (group) |
| **Gneef** | 2.49M / 383 | 2–4 a day | 94%. Median 4.4M. | 2 | An old, established channel (created 2017), so its path isn't a fair model. Rarely says "In this world" now. | Median 5 words. 1–3 word noun title + 1 emoji ("Tangled 🎀" 21M, "Arms & Legs 🪵"). No hashtags in the title. | 5 fixed hashtags | None (Google Form to hire animators) |
| **Phito** @phitorants | 11.2K / 59 | About 1.4 a day; channel opened Nov 3 | 2% (one hit). Median 32K. | 10 (2.7K–142K) | Part 2 of its 6.6M salt story got 336K (5%). Its other Part 2s fell below its Part 1s. | Median 12 words. Lower-case "In this town, …" + one object emoji at the end. | Hashtags only | None |
| **Gelo Stories** | 790K / 401 | Now about 8 a day, every 1.5–3 h | 15%, nearly all in its first ~140 Shorts. Median 103K. | 2 | "Nobody Can X" (40+). Recurring character: "Gelo just arrived in a strange town". Copied Ryex's "Music is deadly" (4.0M vs Ryex's 9.1M). | Started as "…😭 #roblox #robloxshorts #sad". Now "…!!!" and ALL CAPS. | Keyword stuffing ("roblox animation, roblox story…") | None |
| **Ryex** (extra) | 732K / 47 | Every 3–4 days; nothing since Dec 13 | **77%**. Median 2.1M. | 2 | A single template: "In This World, [THING] is deadly...😭". 2 Part 2s (1.7M after 6M; 1.1M after 3.2M). | Median 6 words. One CAPS noun, "...😭", "#roblox #rblx #stories". | A one-line synopsis for search: "In this Roblox short story, …" ending on "Until something insane happened." | Discord + a form to hire animators |
| **@aidenwong2874** ("InThisWorld") | 1.1K / 14 | Bursts; it reposts the same premise | 0%. Median 2.6K. | n/a | Posted "the nicer you are the taller you get" 4 times (1.4K–3.3K each). The building Short (207K) was a one-off. | Median 8 words, plain | Empty | None |
| **Blokko** (us) | 8 / 12 Shorts + 2 long | About 2 a day, including long videos | 0%. Median 1.0K. | 12 so far | No family yet | Median **11.5 words**. No CAPS word. Two clauses (the rule + "…except me / I got a snail"). | A story hook + hashtags | None (the game isn't live) |

**Runtime:** not measurable today (watch pages blocked). Dec 17 data put TeamDeam and Bloxy at 2:14–3:00, so our 1:55–2:30 is in range. **Length is not our gap.** [M then, I now]

**Thumbnails and first frames** (6 hits viewed) [M]:
- They are frames from the story, not designed posters. Most look like the auto-picked frame.
- Each shows **one strange thing, big and centred**: a glowing monster face, a giant over the sea, a counter floating over a kid's head, a huge smiley mask.
- Each has **one burned-in caption word** in white with a black outline. Kip coloured a name red ("Ruby").
- There is no headline text on any of them.

**Pinned comments:** unknown (watch pages blocked). **Questions in descriptions:** none of the 9 channels asks one in its newest 15 descriptions. [M]

**Market signal** [M]:
- Thinknoodles posted "Reacting to THE MOST-VIRAL IN THIS TOWN Videos!" 2 days ago: 255K views on a long video.
- The format is now mainstream. The newest titles on Gneef, ItsGuestCap and Kip are moving away from the literal "In This Town/World" wording. [I]

---

## Compared with us

| | Us | Them |
|---|---|---|
| Day-1 views | about 1–1.3K | At 5–12 hours old: TeamDeam 27–250K, Kip 50–80K, Gelo (in collapse) 1–8K [M] |
| Floor | about 1K | Phito 25–80K, Kip never under 10K [M] |
| Kept per video | 42–64% | Not public |
| Runtime | 1:55–2:30 | 2:14–3:00 (Dec 17) |
| Posting | about 2 a day with compilations | Ranges from 2 a week (ItsGuestCap) to 4–5 a day (TeamDeam), but **only after a family is proven** |

Reading [I]:
- Our 1K stall looks like YouTube's first test batch, with not enough viewers staying to unlock the next one.
- Rivals clear it because the first frame shows one strange thing and the premise is fresh to that audience.
- We have been entering crowded premises (lies, powers at 10, pets, last names) with long two-part titles.

---

## What we do this week (ranked by impact on retention and views)

1. **Pick one premise family and make 4–5 variations this week. Judge it after 3.**
   - Every channel's hits came from families.
   - The family with the highest floor right now is Kip's "In This Town, never/nobody ___". Use it as a *shape* (a warning rule with a spooky-cute threat), with our own rules.
   - Keep the shape after any Short that beats 3× our median (about 3K). Drop it after 3 Shorts that don't.
2. **The first frame is the strange thing, big and centred, with one caption word.**
   - This is how every hit opens.
   - The rule is spoken in line 1. Don't open with the hero walking in, a wide shot, or a title card.
   - This is our biggest lever on the swipe-away rate that holds us at 1K. [I]
3. **Fewer, better: at most 1 Short a day, and no more compilations.**
   - Ours got 20 and 58 views, and rivals' compilations flop too.
   - Gelo's 8 a day collapsed. ItsGuestCap and Ryex win at 2 a week.
   - Put the saved time into the edit: a new shot every 1–1.5 s and close framing (see `2026-12-21_reference_breakdown.md`).
4. **Check the premise before scripting.**
   - Search the premise on YouTube Shorts. If 5 or more copies under 10K appeared in the last month, drop it.
   - This kills "everyone can see your lies / one wish / love count / music is deadly" types.
   - **Fix now:** the Gray Door description still opens "In this town, when you turn twelve, you pick a door." That echoes Kip's 7.5M title, which the Dec 22 lab told us to avoid. Change line 1 of the description.
5. **New title rule: the rule only, 5–8 words, one CAPS keyword, one emoji at the end. No "…except me / I got a ___".**
   - For example, "In This Town, Never Feed the CLOCK 🕰️", not our current 11-word, two-clause titles.
   - This week, test one 1–3 word noun title (Gneef and ItsGuestCap style) against the rule title.
6. **Descriptions: write them Kip-style.**
   - 2–3 first-person lines that read like the story's opening, ending on the hook. Then 3–4 hashtags: #roblox #robloxstory plus one topic tag.
   - No questions and no "subscribe". Low impact, but it costs nothing.
7. **Make Blokko the recurring narrator in line 1 or 2 of every Short.**
   - Kip ("My name is Kip. I'm 11.") and Gelo built their channels around a returning kid.
   - It turns one viewer into a returning viewer. [I]
8. **Part 2s only after a Short reaches 1M, and expect 5–35% of Part 1's views.**
   - Phito's Part 2 got 5%. Ryex's got 28% and 34%.
   - Don't promote the Roblox game yet. None of the winners use their videos for that, and ours isn't live.
