# The Writers' Engine: how every Blokko script is built (Dec 17, owner: "make the story flow")

Every writer, critic and editor reads this before working. It combines:
- **what the top rival channel does** (`studio/research/rival_playbook.md`, from transcripts of their 11M–15M-view Shorts);
- **proven methods from open-source story tools.** We adapted their ideas only: we copied no files and run none of their code. Credits:
  - google-deepmind/dramatron (Apache-2.0 / CC-BY 4.0): outline first, then fill each beat.
  - danjdewhurst/story-skills (MIT): try/fail ladder; reader panel that marks the exact sag.
  - fahniazz/claude-shorts-skills (MIT): but/so curiosity chain; weighted critic gate that returns fixes.
  - facebookresearch/doc-storygen-v2 (Apache-2.0): insert a beat between two beats; check every beat landed.

## 1. Outline first (Dramatron)
Before any narration, fill this table at the top of the draft, as `#` lines so `audio.sh` skips them:
```
# Action: comment (lever: ___)
# Genre: ___   Villain: ___ (never a school bully as the main villain)   Trend: ___ or none
# Logline: In this world, ___. Everyone ___ except [hero], who ___.
# Catch (a CLUE by 20 s, never explained; revealed when it's used): ___        Pays off at: beat 7
# Heart person: ___ (what the hero could lose)   Running gag: ___ (pays off at the end)
# | # | sec | beat | outcome (no / no-and / yes-but / yes) | joke |
```

## 2. The 8-step engine (beat map)
| # | Time (90 s / 150 s version) | Beat |
|---|---|---|
| 1 | 0–8 / 0–10 | **Rule + 3 rapid examples**, each a joke, escalating. The examples ARE the jokes. |
| 2 | 8–15 / 10–20 | **The catch, as a clue**: an odd detail the viewer can piece together (ep07's tucked-in blanket). Never explain it here "so it makes sense later": the hero discovers it at the climax (owner, Dec 18). |
| 3 | 12–20 / 15–25 | **"Everyone… except [hero]."** He's different from his world: nicest in a mean town, abuser of the rule, the one who doesn't believe, the one it never works for. |
| 4 | 20–45 / 25–60 | **Try/fail ladder**: 3–5 attempts or mini-scenes. Each attempt CAUSES the next problem: **no → no-and → yes-but**. Never three clean wins. Use a running device (a counter, timestamps, a phone buzz, a score). |
| 5 | by 30 / by 45 | **The heart person** and **the villain move**. The Rulemaker writes a counter-rule, or the hero's own flaw bites. |
| 6 | 45–65 / 60–100 | **The fall**: the rule backfires; the world misreads him; he loses the heart person and tries the WRONG fix. A **false relief** (looks solved, isn't). |
| 7 | 65–85 / 100–140 | **Realization + the catch pays off.** A **callback line** from earlier returns with a new meaning. No coincidence rescues him: he wins with something only he has. |
| 8 | last 5 s | **The rule restated, flipped** (≤ 12 words; loops back to the first line). Hidden CTA. |

## 3. Line rules
- **But / So / Except, never "and then."** Every line answers the last one and opens the next.
- Sentences **≤ 10 words** (rival average ~7). Pace **~4 words/s** in the narration.
- **A dumb joke every ≤ 10 s**, in the middle too. Joke kit:
  - escalating examples;
  - a list of three where the 3rd is funny;
  - a body reaction after every setback ("his left eye twitched");
  - a running gag that pays off;
  - a number joke (+$12 … owns the moon).
- **One villain, getting cleverer.** Each villain move is smarter than the last. Bullies get one line at most.
- **Not one-dimensional:** the villain wants something specific; the hero has a flaw. Sometimes the hero IS the problem at first and changes.
- Each "AI trick" at most once per script: "not X but Y", dramatic fragments, tidy morals, lists of three.
- **Anti-template:** situation, outcome and closing line must differ from the last 3 episodes (`IDEAS.md [used]`).
- **Advertiser-safe, not babyish** (owner, Dec 18: "don't make it super kid-friendly… just make sure it doesn't swear… beep it out… we don't want to get demonetized… don't make it dumb"):
  - **Allowed:** real stakes, real scares, real sadness and loss, a kid getting hurt or worse **off-screen / not shown
    graphically**, mean characters, moral grey.
  - **Not allowed (demonetization):** swearing (if a character must, write `[BEEP]`: the Editor puts a beep in the mix,
    and never in the first 10 s), gore or blood close-ups, sexual content, drugs, real weapons used on people,
    dangerous acts kids could copy, hate, real brands or game names.
  - **Never babyish:** no baby-talk, no talking-down morals, no "pickle"-level jokes for the 11–13s. Dumb-funny is fine;
    dumb (cringe, lazy, makes no sense) is not.

## 4. Fixing a sagging middle (DOC v2)
If the panel marks a sag between beats N and N+1, the Editor writes **one new beat between them**, using
both sides as context and the prompt "what must happen here for N+1 to be forced, not lucky?" Then the
Editor checks that each outline row really happens in the narration (yes/no). A "no" means the beat goes back in.

## 5. Each writer gets a forced constraint (DOC v2: models repeat themselves)
The Writers' Room Manager hands each of the 10 writers one constraint, rotated daily, e.g.:
- tell it as a countdown;
- the hero is the villain at first;
- told by the little sister;
- the twist is in the first line;
- one location only;
- the Rulemaker wins a little;
- a trend mechanic;
- a running number;
- no dialogue until 30 s;
- an animal sidekick.
