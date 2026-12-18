# Head Critic verdict: 2026-12-18, Soccer desk (4 drafts, final 2)

Scoring: Tomatometer = % of the 6 analysts voting FRESH. Panel avg = mean of all 12 criteria across the 6 analysts.
Weighted = v3 weights (clarity, makes sense, tell-a-friend, hook x2; heart, momentum x1.5; jokes, BOOM, outcome, finish, can-make x1; bad guy x0.5).
**Note on the divisor:** those weights add up to **16.5**, not 14.5. Dividing by 14.5 pushes scores above the 1-10 scale (D would be 9.35, B 8.01), so every weighted total below is divided by 16.5.

## Panel scoreboard (drafts)
| Label | Title | Tomatometer | Panel avg | Weighted | Flow | Lowest criterion |
|---|---|---|---|---|---|---|
| D | In This World, VAR Checks Everything | 100% | 8.17 | **8.22** | 8.17 | heart 7.2 |
| B | In This Town, Everybody Wins… Except Red Devils FC ⚽ | 67% | 6.85 | **7.04** | 7.44 | bad guy 3.7 |
| A | In This World, Messi Wants Ronaldo Gone ⚽ | 67% | 6.71 | 6.69 | 6.61 | heart 5.3, finish 5.3 |
| C | In This World, 1st Place Carves the Turkey 🦃⚽ | 33% | 6.57 | 6.56 | 6.17 | clarity 5.7 |

Picked: **D** and **B**. A (Ronaldo vs Messi) loses on heart, finish and makes sense, and still has a real-person risk (an invented quote). It goes back to the desk as the series pilot, with the panel's notes. C is too UK-specific and too confusing for 10-14 year olds.

## Final 2 after editor rounds (Head Critic re-score)
| Script | Rounds | Words (~s at 4 w/s) | check_story.py | Panel avg | Weighted | Lowest | Certified Fresh |
|---|---|---|---|---|---|---|---|
| `final/04_var_checks_everything.txt` (In This World, VAR Checks Everything) | 2 | 325 (~81 s) | PASS | 8.50 | **8.61** | 8 (momentum, BOOM, finish, heart, bad guy, can-make) | **YES** (main) |
| `final/02_everybody_wins_except.txt` (In This Town, Everybody Wins… Except Red Devils FC ⚽) | 2 | 327 (~82 s) | PASS | 7.67 | **7.67** | 6 (bad guy) | **NO**: goes to the bank as "almost" |

Re-scores (hook/clarity/makes/mom/jokes/boom/outcome/finish/heart/bad/can/tell):
- D: 9/9/9/8/9/8/9/8/8/8/8/9. The rule is stated where it's planted, the hero wins with his own idea, and Ivy has a real moment.
- B: 8/8/8/8/9/7/8/7/7/6/8/7. The villain and the hero's comeback are now on the page, but tell-a-friend (7) and BOOM (7) are still soft, so it's below 8.0. Honest call: not certified.

## What changed
**D (VAR):**
- R1: The villain now has a motive: "He doesn't want fair calls. He wants a highlight. / A goal that counts is boring." This pays off in "his first highlight. As my assist."
- R1: The rule is stated where it's planted: "If VAR is in the play, the goal stands."
- R1: The sister in the examples is now Ivy (cast of 3). The recap list became a joke ladder: "My first goal. Offside. / My first A. Offside. / My first day not tripping. Also offside."
- R1: The loop is shown, not summarised ("Kickoff. Goal. Rewind. Forty times." / "Match nineteen, the ref brought a sleeping bag."). Added "Top bins".
- R1: The hero earns the win: Ivy presses her banner to the glass with the fine print written on the back, and "I'd read it forty times. I finally got it." The payoff is now airtight ("to check it, VAR had to check VAR"). The banner payoff is shown: "MY BROTHER SCORES. Finally true."
- R1: The last line now turns to the viewer as a hidden share: "Somewhere, VAR is still checking your friend's last goal."
- R2: Trimmed from 338 to 325 words (merged the booth lines, "League final. Ivy came.", shorter beard and bounce lines).

**B (Red Devils FC):**
- R1: Opens on the club, and the hero arrives by line 6 ("Their new manager? Me. I'm twelve."), about 8 s in.
- R1: Gave it a villain: the Pigeon Park keeper, who mails a taunt card every week. The fine print became "lose to the last-place team, and you swap homes", which gives the pigeon a motive.
- R1: The documentary-bush narrator is gone. In its place: "The mayor declared a public holiday. For one win."
- R1: "The fridge I signed" means the hero causes his own fall. New outcome turn: now we're last place, so the fine print works for us against first place.
- R1: The date-locked "Sunday… what's the score, you think?" comment ask is replaced by an evergreen hidden share: "In this town, everybody wins. Except us. And whoever you thought of first."
- R2: Fixed the check_story fails (filler "just", and "behind the dump" repeated within 2 lines, so the card now says "See you at the dump"). Trimmed from 339 to 327 words.

## Lines removed for monetization or defamation risk
- B: "My grandma wins bingo every Tuesday." became "Grandma wins the pie contest every Tuesday." (gambling-adjacent).
- B: The date-locked "Sunday we play first place" was removed. It goes stale after Dec 20 and implies a real fixture. No real club name, crest, devil badge or sponsor anywhere; plain red kit.
- D: "The ball smacked his window, bounced back, and rolled in." became "The ball bonked off his glass and rolled in." Nothing breaks, so it doesn't read as property damage. Booth screens are "plain blue", not a Windows error screen, and no league VAR graphics.
- A (not finalized): flagged for the desk. "Forty-one goals this year, and he called it 'not enough.'" puts an invented quote in a real player's mouth. Cut it or make it obviously cartoon. Check 989/991 and 41 goals on posting day.
- Not written at all: the owner's Cole Palmer / Morgan Rogers "caught with 12 girls" idea. It is a sexual rumor about real, named players, so it breaks the desk's hard guardrail (defamation and advertiser risk) and no draft uses it.

## Best writer and sharpest note
- **Best writer:** the Wildcard writer (D, `04_wildcard`). It was 100% FRESH before edits and the only draft with no guardrail risk. It's evergreen, has 3 characters, and its fine-print payoff works for both 10 and 18 year olds.
- **Sharpest analyst note:** Retention Analyst on D: "State the rule where it's planted so the payoff makes sense: 'VAR can't review VAR. If VAR is in the play, the goal stands.'" It raised clarity and makes sense, the two criteria that best predict watching to the end.
  **Withdrawn (owner, Dec 18):** this note was wrong. Explaining the catch early spoiled VAR's climax and the owner cut the line. The rule now: discover the weakness at the climax; plant a clue, never the explanation (`managers/script_factory.md`, story rules).

Ranking: **main = D (Certified Fresh)**. B is the backup candidate only after one more desk pass on tell-a-friend and BOOM. No 3rd post is worth it today. SLATE.md was not touched.

## Panel v2 re-rank (Dec 18, after the story-rule fix): `panel_v2/`

The panel was re-run cold under the owner's Dec 18 story rules (`managers/script_factory.md`): 7 fresh, independent critic sessions per round (Kid Viewer 10-12, Teen Viewer 13-15, Story, Retention, Comedy, Soccer Critic, Production), with blind labels. There were three rounds: `round1/` (the whole bank), `round2/` (v3) and `round3/` (v4, whose brief adds the owner's D16 note that a named-player parody is allowed). `ranking/` merges the R1 votes for every bank script with the R3 votes for the Ronaldo vs Messi rewrites. Read it with `python3 pipeline/tomatometer.py <dir>`.

| Script | Tomatometer | Avg |
|---|---|---|
| 01_ronaldo_vs_messi_v4 | 100% (Certified Fresh, R3) | 7.29 |
| 04_wildcard (VAR draft) | 86% (R1) | 7.50 |
| 01_ronaldo_vs_messi_v3 | 43% (R3) | 6.82 |
| 02_everybody_wins_except (final) | 14% | 6.50 |
| 01_ronaldo_vs_messi_v2 | 0% | 6.31 |
| 02_everybody_wins_except (draft) | 0% | 5.69 |
| 03_news_story_a | 0% | 5.01 |
| 01_ronaldo_vs_messi_pt1 | 0% | 4.87 |

The VAR draft was an anchor in R2 (43%) and R3 (0%). Under the new rules every panel marks its early "fine print: VAR can't review VAR" as a Rule 1 break, and it runs 332 words. The final VAR episode already has the owner's fix. Rounds 4-5 (each script read alone, cold, with the D16 note): v5 scored 71% (5/7 FRESH, avg 7.02) in R4. Three critics found a Rule 4 break: the stake lands at ~16 s. All 7 flagged the cape last line. v6 (`drafts/01_ronaldo_vs_messi_v6.txt`) fixed those notes but scored 29% (2/7, avg 6.94) in R5. That panel said Messi's deal is never stated, and Production rated "promised she would" a borderline D16 break: reported speech from a real player.

**Final pick: `drafts/01_ronaldo_vs_messi_v4.txt`** (R3: 100%, 7/7 FRESH, avg 7.29). It is the only version that went Certified Fresh. Its open notes are minor, and the R3 panel recorded no hard-rule break: the beach ball is never paid off, the deal is shown only by Messi pointing, "But I'd practised it every night" counts as a Rule 5 repeat for one critic, and the share line is direct. v5 and v6 stay in drafts as rejected rewrites.

## Round 6 (Dec 18, owner's ending change): 8 local background critics, cold, v7 alone
**100% FRESH (8/8), average 7.4** (v4 in R3: 7/7, 7.29). Votes: `panel_v2/round6/panel/`. Brief: `panel_v2/round6/brief.md`.
Shared notes, applied as v8 (3 lines re-voiced, no picture changes):
- 6/8: "Ronaldo let me keep it" happens off-screen right after "too drained to stand" -> "Ronaldo got up and let me keep it." (the last storyboard shot shows him up, fist-bumping Milo).
- 5/8: Messi's deal unclear (bribe or threat to Mom?) -> "He pointed at the big screen. Then at Mom. Her son, on the big screen. I nodded."
- 3/8: the cape never pays off -> "Messi spun and landed. Cape first. In Mom's nachos."
- Comment & Share: pinned comment changed to "Milo: hero or snake? 🦸 or 🐍" (Ronaldo-vs-Messi GOAT/cheese digs at a real player).
Not applied: "best player alive" logic note (Story; it's the hook phrase, kept); joke gap 39–51 s (Comedy; the booing/Mom beat is the drama stretch).
Process miss (mine): the v7 copy for the panel dropped the hidden `# Action:` header, so 4 critics couldn't score Finish fully. v8 keeps it.
