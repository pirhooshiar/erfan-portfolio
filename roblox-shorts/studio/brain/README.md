# The Studio Brain

The studio's memory. Every run reads it before working and writes to it after. This is how the
studio stops repeating mistakes and stops going back and forth with the owner.

| File | What it holds | Who writes | Who reads |
|---|---|---|---|
| `LESSONS.md` | Rules the studio learned, by department, each with source and evidence | Department managers (after Director feedback) | Every agent of that department, before working |
| `DECISIONS.md` | Every call the Director makes, with a prediction and a check date, later scored | Studio Director | Director (before any new call), owner |
| `FEEDBACK.md` | Director's final-review notes per episode, routed to a manager | Studio Director | The named manager, next run |

## How a lesson is born
1. Something goes wrong, or works, or the owner corrects us (example: owner, Dec 17: "we paid for
   Zack laughing, it has to be in the cut").
2. The Director writes it in `FEEDBACK.md` addressed to ONE manager.
3. That manager turns it into a concrete rule in `LESSONS.md` under their department, with source
   and evidence, and tells their lead. Owner corrections are rules from that moment on.
4. If a lesson can be checked by a script, the Pipeline Mechanic writes the check
   (example: `pipeline/check_assets.py`) and the lesson says which check enforces it.
5. A lesson that is broken twice goes into that department's manager checklist.

## How the Director gets smarter
- Every call goes in `DECISIONS.md` with a prediction you can check ("ep06 at 12:00 PM gets more
  first-24h views than ep05") and a check date.
- On the check date the Director scores it RIGHT / WRONG / UNCLEAR with the numbers, and changes
  the rule behind it if wrong. The running hit rate sits at the top of the file.
- Before any new call, the Director reads the past calls on the same topic, so answers stay
  consistent and only change when the data does.
