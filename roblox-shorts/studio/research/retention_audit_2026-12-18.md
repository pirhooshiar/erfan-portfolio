# Retention audit: published and upcoming episodes (Dec 18)

The owner asked for this after ep03 and ep07 both stalled after the first test batches. Timings come from each episode's `words.json` (the real voice track).

## The three fixes every script must pass

1. **The conflict hits by 8–10 s.** This means the hero's own problem with a stake, not world gags or side characters. ep03 kept only 67% of viewers at 0:30.
2. **The ending loops.** The last line should lead straight back into the first line, so viewers rewatch instead of swiping (ep03 fell to 35–40% at the end).
3. **The hidden CTA is a share reason** at least every other episode, such as "the friend who…" or "your sibling who…". Shares so far are 0 on ep03 and 1 on ep07.

There is also a standing rule: **cut slow lines, don't shorten for its own sake.** A slow line is any line that does none of these: moves the hero's problem forward, lands a joke that pays off later, or pays off a plant. Side characters who appear once and never return are the usual culprits. The target is 80%+ average viewed; today we're at 63–64%.

## Published: ep07 "Worst Nightmare" (the owner's example)

| Time | Line | Problem |
|---|---|---|
| 6.2 | "My grandpa was scared of geese, so now he honks." | Third world gag; a side character who never returns |
| 17.2–25.1 | Jax flies, the backpack goes up the flagpole twice, "even the lunch lady, and she can lift a bus" | 8 s of bully plus a one-off side character before any stake. **The lunch lady never comes back.** |
| 25.1 | "Nightmare Night was my last chance" | **The stake lands at 25 s**, right as a third of viewers leave |
| 39.6 | "Jax locked me in the old gym" | The real conflict lands at 40 s |
| 68.8 | "Jax still lives on the ceiling." | A good joke, but it doesn't loop back to "In this world…" |

How it should have opened: "Tonight they lock the kids with no power in the gym with the monsters. I'm the only kid with no power." That's conflict at 0–5 s; the world gags can follow. The owner's read is right: length wasn't the problem, the slow side-character lines were.

## Upcoming, cheapest to fix first

### Blokko Pt 2 "Every Lie Shrinks You" (`episodes/ep10_lie_pt2`). NOT animated yet, so this is the best place to apply everything.
- ✅ Conflict at 0.1 s ("my little sister vanished through a door in my wall"). This is the model opening.
- Cut 4 slow lines (about 8 s; 86.9 s becomes about 79 s):
  - 4.3 "A man said, 'Love your haircut.' Now he's hamster-sized." (keep the sock kid; one gag is enough)
  - 30.4 "The room was a kitchen built for giants." (the picture shows it)
  - 50.5 "They don't hurt, so they barely work." (explains what the viewer just saw)
  - 66.2 "My face burned. My chest ached." (the voice acting carries it)
- Loop the ending. Swap "The door in my wall faded like breath on a window." for something that leads back into line 1, e.g. "Tonight, the door came back. And Mia's bed is empty." The last line then rolls into "Last night, my little sister vanished…" This also sets up Part 3. If the owner wants a closed ending instead, end on "Lies made us small. The truth brought us home."
- Share CTA: replace "So what truth would make you grow?" with "Send this to the sibling who still owes you a truth."
- Cost: re-voice only (voice credits). The storyboard drops 4 shots, so animation gets **cheaper**.

### Sneeze Teleport (`ep09_sneeze`, Sun). Animated; re-edit only, 0 credits.
- Stake: the hero's problem at 13.6 s ✅. Pip's promise (the heart) lands at 26–31 s, which is late.
- Cut "The mailman sneezed once, and now he delivers mail by raft." (2.6 s, a third one-off side character). Drop its clip.
- The ending is a comment dare; it's fine as an A/B against Pt 2's share line.

### ep08 Birthday Swap (Sat). Animated; re-edit only, 0 credits.
- Conflict at 9–12 s ("Brock. The school bully… Today? Payback.") ✅.
- The middle stack of 31–50 s has four sad discovery beats. Cut these lines and their clips (about 6 s; 70 s becomes about 64 s):
  - 36.9 "I had to know why Brock is so mean."
  - 38.9 "His room: no posters, no games. One punching bag." (the trophy line carries it)
  - 26.1 "His own gang didn't know him."
- The ending already nearly loops ("Next year, I want his body again"); leave it.

### VAR Checks Everything (`ep11_var`). **Fully animated (89.6 s), ready to post.** Re-edit only, 0 credits.
- The hero ("Except me") doesn't arrive until about 25 s, after three family gags and a villain intro. **This needs the biggest fix.**
- Free re-edit: drop the dad/car gag and "A goal that counts is boring." plus their clips (about 5 s), so the hero arrives about 5 s sooner. Moving "Except me" up to about 8 s would mean a new edit order. That's a lesson for the next soccer script.
- It already has a share CTA ✅ and an "In this world… Except itself" loop ✅.

### Door Says Four, Rewind a Year (Mon, Tue). Being trimmed from ~100 s.
- Trim using the slow-line test above, not by speeding up delivery.

## The check every finished cut must pass from now on

This check runs before the owner sees a cut. One person reads the timed script (`line_times.json`) and fills this in:

| Check | Pass |
|---|---|
| Time when the hero's problem plus stake is said | ≤ 10 s |
| Side characters used once and never again | 0 (or 1 if it's the best joke) |
| Lines that only explain what the picture shows | 0 |
| The last line leads back into the first | yes |
| Hidden CTA type (share / comment / part two) | share every other episode |

## What to measure

When ep07's retention graph lands (up to 2 days), read **% still watching at 0:30** and **at the last second**. Compare them with ep03's 67% and 35–40%. Every episode made with these fixes should beat both.
