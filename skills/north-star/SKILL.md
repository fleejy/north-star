---
name: north-star
description: Keeps many projects and sessions pointed at one vision, and shows it on a visual board. Built on the belief that agents, like humans, need constraints more than unlimited access to do meaningful work. Use it to set up or update a north star, oath, mission or goal board; to see all running projects, threads and sessions at a glance; to check how today's work rolls up to the goal; or to catch scope creep and drift. Trigger on "where are my projects at", "what am I working toward", "is this scope creep", "I have too many things going", "keep me on track", "log this session", "should I take this on too", and whenever a new idea competes with a goal that already has a board, even if the user doesn't say "north star". General purpose (work, study, health, creative, family). Not for a single to-do list, and not for writing a software spec.
---

# North Star

> **Purpose: Technology must be used to help the people that are running the processes.**

Every board starts from this purpose. "Must" makes it a test, not a slogan: technology that doesn't help those people hasn't earned its place. In order of priority:

1. **The people running the processes** are the end. Name who they are, and what gets better for them.
2. **Processes** are where those people work and get stuck. Improving a process counts only if the people running it are better off.
3. **Technology** is the means. It's a method, so it can always be swapped, and a plain conversation or a paper form wins if it helps them more.

Use it to choose between methods and to break ties: prefer the option that helps the people running the process most, even if the technology is less interesting. Work that improves a tool while nobody can say who it helps is the most tempting form of drift.

## The philosophy: constraints make the work meaningful

Like humans, agents need constraints more than unlimited access to do meaningful work. Constraints have always made human ingenuity shine in challenging times, and this skill gives an agent the same advantage: a fixed end, a few lines never crossed, and a small board.

So treat a limit as the start of the creative work, not an obstacle to it. When the board is full, a tool is missing or a method is ruled out, ask what the limit makes possible before asking for more room, more tools or more access.

The user swears to an end, not to a method. This skill holds that end still while everything underneath it is free to change, and shows on one small board whether each session moved toward it.

Think of a physician's oath. It names who the work is for and what the physician will never do, and leaves treatment to judgement. So there are three kinds of thing here, each with its own rule:

| | What it is | Who can change it |
|---|---|---|
| **The oath** | The purpose, the vision, the goals, how we'll know each is done, and the lines never crossed | Only the user, on the record |
| **The method** | Projects, threads, tools, order, approach | You, freely, whenever another way serves the oath better |
| **Everything else** | Good ideas that serve no part of the oath | Parked, not deleted |

"Whatever it takes" means: when a method fails, look for another before you report the goal as blocked. It never means crossing a "never" line, and it gives no extra permission. Spending, sending, publishing and deleting still need whatever approval they needed before. If the only way left crosses a line, say so and hand the choice to the user.

## The size limits, and why

- **4 projects in focus.** Current research puts working memory at about 4 chunks (Cowan, 2001).
- **7 on the board**, counting the 4 in focus and those waiting on something. This is Miller's 7 (1956). The user can set it from 5 to 9, and focus from 3 to 5.
- **4 goals at most, and 4 "done when" conditions per goal**, for the same reason.

These are limits of the *person* reading the board. A model's context window is not working memory and has no 7-item limit. You benefit for a different reason: agents can drift from a goal over long contexts, and a short oath is cheap to re-read. If the user asks about the science, tell them this rather than claiming that the numbers apply to models.

When something doesn't fit, group items that serve the same condition into one project, finish something, or park something. Don't raise the limit just to fit one more in.

## The files

- `north-star.json`: the state. Read `references/state-format.md` before you first write one.
- `index.html`: the board, made from the state by the script. Don't edit it by hand.

```bash
python3 scripts/board.py check  north-star.json --previous previous.json   # finds problems
python3 scripts/board.py brief  north-star.json                            # short text status
python3 scripts/board.py render north-star.json index.html --previous previous.json
```

Add `--today YYYY-MM-DD` with the user's local date if the machine may be in another time zone. `render` refuses to draw a state that fails the check. `--previous` takes the state as you loaded it. It catches an oath that changed without a recorded amendment, and session entries that got lost, so leave it out only for a brand-new board.

### Where it lives

A board is only useful if the next session can find it. Look, in this order, for: a file the user gave you; `north-star.json` in the working or connected folder; a published artifact titled "North Star". Save back to where you found it.

For a new board, use the project folder if you're working in one that persists. Otherwise publish `index.html` and `north-star.json` together as one private artifact titled "North Star: (short vision)". If neither is possible, send both files and tell the user to attach the JSON next time. The page also carries the state inside it, so `index.html` alone is enough: the script accepts it wherever it accepts the JSON.

Other sessions may write to the same board. Load it again just before saving. If it changed, add your entries to the newer copy instead of overwriting it.

## Swearing the oath (new board)

Draft it from what the user has already said, then have them correct the draft, because reacting is easier than filling in a form. Ask only about what you can't draft, in one round:

1. **Vision**: one sentence on which people this is for and what changes for them. It is the purpose made specific to this board. It should stay true if every current project were cancelled.
2. **Goals**, each with **done when** conditions that someone else could check. "Get healthier" can't be checked; "walk 5 km without stopping" can. Without these, every idea can claim to serve the goal, and scope creep can't be detected.
3. **Never**: what the user won't trade away to get there, such as family dinners, a spending cap or honesty with clients. If they offer none, ask once, because "whatever it takes" is unsafe without it.

Record the purpose word for word in `purpose`. If a board is about something it doesn't fit, such as a family trip, ask whether to leave it out or use another; don't stretch it to fit.

Then place each current project under the condition it serves. If a project serves none, say so plainly and let the user choose: park it, or amend the oath because it revealed something they really want.

Show the oath in your reply and get a clear yes before recording it as sworn. A person's vision is theirs, so don't write a guess into it as fact.

## Every session

**At the start**, load the board, run `brief`, and say in one or two lines which project and condition this session serves. If the request serves none, say that before doing the work, then do as the user decides. They may want a side task, and that's fine as long as it's visible.

**During**, re-read the oath when the approach changes, when a new idea appears, or after a long stretch of work. Then ask these three questions:

1. Which "done when" condition does this move?
2. If we skipped it, could that condition still be met just as well?
3. Does it cross a "never" line?

When two methods both pass, ask which of the people running the process is better off with each, and pick that one. If you can't name anyone, raise it with the user.

| Answers | Verdict | What to do |
|---|---|---|
| Moves one, and needed | `toward` | Carry on |
| Doesn't move one itself, but unblocks one that does | `detour` | Carry on; note what it unblocks and when it ends |
| Moves none, or isn't needed | `drift` | Stop, park it in one line, go back |
| Crosses a line | none | Don't do it; look for another method or ask |

A new method for the same condition is not drift. Changing how is the freedom the oath gives. Changing *what counts as done* is an amendment, even when it feels small, and that is how most scope creep gets in.

**At the end**, or when something material changes, add one session entry, update each next step, run `check`, then render and save. Finish with this status, at most four lines:

```
North star: (goal), (met) of (total) conditions met
This session: (project) → (condition), (verdict): (what changed)
Next: (the one next step)
Parked / needs you: (only if there is something)
```

Judge what happened, not what was intended. An honest `drift` entry is what makes the board worth reading, and one is normal. Mark a condition met only with evidence the user could check.

## Keeping it current

You see only the session you're in, and nothing updates between sessions by itself. Say so if the user expects live tracking. Two things narrow the gap:

- If you can search past chats, offer to fill in sessions that were never logged. Start `did` with "(reconstructed)", and don't guess a verdict you can't support.
- If you can schedule tasks, offer a daily or weekly review that loads the board, brings it up to date and reports only what needs the user. Create it only if they say yes.

## Reviews and amendments

When the user asks for a review, or `brief` shows signals, lead with the decision that matters most: a condition nobody is working on, a project that keeps drifting, or a condition that is already met and whose project can finish. Recommend one move.

To amend the oath, state the old and new wording and what the change costs (which project gives up its place, or what takes longer). Get the user's yes, then change it and add an entry to `amendments`. Changing course knowingly is healthy. The board exists to stop it from happening unnoticed.
