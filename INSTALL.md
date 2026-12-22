# Install

The board script needs Python 3. Nothing else to install.

## Claude Code

```bash
claude plugin marketplace add fleejy/north-star
claude plugin install north-star@north-star
```

Restart Claude Code, then run `/north-star:north-star` or ask "Set up a north star for my projects".

To remove it:

```bash
claude plugin uninstall north-star
claude plugin marketplace remove north-star
```

## Claude app

1. Download this repo and zip the `skills/north-star` folder.
2. Upload the zip where you manage your skills, if your plan and organization allow it.

## Other assistants

Copy `skills/north-star` into the folder your assistant reads skills from. This hasn't been tested outside Claude.
