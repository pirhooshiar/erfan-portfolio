# Story Critic v3: the hard panel (Dec 19, owner)

Why v3 exists: stories that passed Rubric v2 (for example Birthday Swap) still confused the owner. He saw two pancake scenes, didn't follow what happened after midnight, didn't get the ending, and said "the story mumbles on." Rubric v2 graded the script on paper, so it never caught confusion or wandering. v3 is built to catch exactly that. Rubric v2 still gives the score; v3 is a set of gates that run before the score counts.

## Gate 1: Cold viewer (blind)
- A separate agent gets ONLY the narration lines. No notes, no title, no header.
- It retells the story in 3 sentences: who wants what, what goes wrong, how it ends.
- Then it lists every moment where it had to guess or re-read.
- FAIL if the retelling gets the ending or the main want wrong, or if there are 2 or more guess moments.

## Gate 2: One spine
- Write the spine in one sentence, e.g. "Miguel wants Ava to notice him."
- Tag every line: SPINE (moves the main want), SETUP (plants something that pays off later; name the line where it pays off) or CUT.
- FAIL if more than 10% of lines are CUT. Those lines are the "mumbling."
- FAIL if a SETUP never pays off.

## Gate 3: No repeats
- List every place, prop and scene.
- FAIL if the same prop or scene type shows up twice without changing meaning (example: two pancake scenes). The second one must be the payoff, and it must be obviously different.
- FAIL if any time jump isn't clear (midnight, next morning, Saturday). Say plainly who is where after each jump.

## Gate 4: The ending lands in one listen
- The last 3 lines must be understandable without anything from the middle the viewer might have missed.
- FAIL if the final line needs explaining, or if it starts a new idea (example: "Guess whose body he gets?").

## Gate 5: After render (video, not script)
- Run on the finished render's 2 fps frame sheets plus words.json.
- FAIL if two shots look like the same scene and the narration doesn't make clear they're different moments.
- FAIL if any picture contradicts the line over it.

## Pass rule
- All 5 gates pass, AND Rubric v2 scores 90 or more.
- If any gate fails, the verdict is FAIL with the exact lines to fix. No "close enough."

## Owner taste (Dec 19)
- He wants characters falling in love and stories that build around it: crush, popular kids, the invisible kid becoming somebody.
- Keep it kid-safe (ages 10–14): a crush, nerves, holding hands at most.
- Brother/sister stories are out.
- Talk normally: short sentences, not a string of punchlines.
