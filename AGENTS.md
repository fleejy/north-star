# For agents

**Asked to install this?** Follow [INSTALL.md](INSTALL.md) for the assistant you are running in. Tell the user what you will run before you run it, and ask them to restart the assistant afterwards.

**Asked to change this?**

- The skill is `skills/north-star/SKILL.md`. The state format is in `skills/north-star/references/state-format.md`.
- The board is drawn by `skills/north-star/scripts/board.py`, which uses the Python standard library only. Keep it that way.
- After changing the script, redraw both example pages and check that they still look right:

```bash
python3 skills/north-star/scripts/board.py render examples/community-clinic.json examples/community-clinic.html --today 2026-12-21
python3 skills/north-star/scripts/board.py render examples/community-farm.json examples/community-farm.html --today 2026-07-18
```

- The examples are invented. Don't add real people or organizations to them.
