<p align="center">
  <img src="./logo.png" alt="north-star" width="140" />
</p>
<p align="center">
  <strong>One goal. Any method. No scope creep.</strong>
</p>
<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/github/license/fleejy/north-star?style=flat" alt="License"></a>
</p>

## Install

Copy/paste into Claude Code:

```text
Install the north-star plugin from https://github.com/fleejy/north-star. Follow the repo's AGENTS.md.
```

Or follow the [install steps](INSTALL.md) yourself.

## What it does

A skill for Claude that holds your goal still while the method stays free. It logs each session as toward the goal, a needed detour, or drift, and shows it all on one small board.

> Technology must be used to help the people that are running the processes.

Like humans, agents need constraints more than unlimited access to do meaningful work. Constraints have always made human ingenuity shine in challenging times.

![Example board for a community clinic](examples/board.png)

## What changes

You're recruiting patients for a new clinic, and you say: "Let's build a booking app."

<table>
<tr>
<td width="50%">

## Before

> Great idea! Here's a plan: a React front end, a calendar API, text reminders and an admin dashboard. Which framework would you like to start with?

</td>
<td width="50%">

## After

> That moves none of your conditions, and the shared calendar already takes bookings. I've parked it.
>
> North star: Open the Saturday clinic, 1 of 3 conditions met<br>
> Next: Agree the referral wording with the food bank

</td>
</tr>
</table>

*An illustration, not a recorded session.*

## The rules

7 rules, of course. Full text in [SKILL.md](./skills/north-star/SKILL.md).

1. Swear to the end, not the method.
2. Say what "done" means, so someone else could check it.
3. Name the lines you never cross, whatever it takes.
4. Keep 4 projects in focus and 7 on the board.
5. Park good ideas that don't serve the goal.
6. Log every session honestly, drift included.
7. Change the goal only on the record.

## Examples

Both are invented, and so are their names and numbers. Download a page and open it in your browser.

| Board | What it shows |
|---|---|
| [Community clinic](examples/community-clinic.html) | Trouble: repeated drift, a stalled project and a condition nobody works on |
| [Community farm](examples/community-farm.html) | Mostly on course: a detour that paid off and a project ready to finish |

## Good to know

- The board updates when a session updates it. It doesn't watch other sessions live.
- This is an early version. The script's checks have been tried on good and bad boards; how closely Claude follows the skill over many sessions hasn't been measured.

## Tune it

Fork it, edit `skills/north-star/SKILL.md`, then swap your copy in:

```bash
claude plugin uninstall north-star
claude plugin marketplace remove north-star
claude plugin marketplace add <your-username>/north-star
claude plugin install north-star@north-star
```

Restart Claude Code. To change only the limits, set `limits` in your board's `north-star.json`: 3 to 5 in focus, 5 to 9 on the board.

## Credits

- The 7 comes from George Miller's "The Magical Number Seven, Plus or Minus Two" (1956), and the 4 from Nelson Cowan's "The magical number 4 in short-term memory" (2001). Both describe people, not a model's context window.
- The oath is inspired by the Hippocratic Oath, and agreeing on the end first by [spec-kit](https://github.com/github/spec-kit).
- README layout inspired by [i-have-adhd](https://github.com/ayghri/i-have-adhd).

## License

[MIT](LICENSE).

Star ⭐ if it parked one idea you were about to build.
