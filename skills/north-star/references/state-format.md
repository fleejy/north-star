# State format: north-star.json

```json
{
  "version": 1,
  "limits": {"focus": 4, "board": 7},
  "oath": {
    "sworn": "2026-01-05",
    "purpose": "Technology must be used to help the people that are running the processes.",
    "vision": "One sentence: who this is for and why.",
    "goals": [
      {
        "id": "G1",
        "goal": "Short goal",
        "done": [
          {"id": "G1.a", "text": "A condition someone else could check", "met": null},
          {"id": "G1.b", "text": "Another one", "met": {"on": "2026-02-01", "evidence": "What proves it, or a link"}},
          {"id": "G1.c", "text": "One added later", "met": null, "amendment": 1}
        ]
      }
    ],
    "never": ["A line that is not crossed to get there"],
    "amendments": [
      {"on": "2026-01-20", "change": "Old wording, new wording", "why": "Reason", "cost": "What gives way"}
    ]
  },
  "projects": [
    {
      "id": "P1",
      "name": "Short name",
      "serves": ["G1.a"],
      "state": "focus",
      "next": "The one next step",
      "threads": [{"title": "Open line of work", "open": true}]
    },
    {"id": "P2", "name": "Blocked one", "serves": ["G1.a"], "state": "waiting", "waiting_on": "Who or what", "next": "Step after that"},
    {"id": "P3", "name": "Nice idea", "serves": [], "state": "parked", "why": "Serves no condition", "on": "2026-01-10"}
  ],
  "sessions": [
    {"on": "2026-01-06", "project": "P1", "did": "What changed, in a few words", "verdict": "toward"},
    {"on": "2026-01-07", "project": "P1", "did": "Fixed the shared calendar", "verdict": "detour", "why": "Needed to book the first visit"}
  ]
}
```

- `purpose` is the sentence above the vision. Leave the field out only if the user says it doesn't fit this board.
- `state` is `focus`, `waiting` (needs `waiting_on`), `parked` or `finished`. Only `focus` and `waiting` count toward the limits.
- A new idea is a `parked` project. Its `serves` may be empty. A project in focus or waiting must serve at least one condition.
- The board draws a project under the first condition in `serves` and mentions the others.
- `verdict` is `toward`, `detour` or `drift`. The last two need `why`.
- `sessions` is a record: add to it, and don't rewrite or drop entries. A session that served no project still gets an entry, with `"project": null` and verdict `drift`.
- `amendment` on a condition is the 1-based position in `amendments` of the change that added it. The board uses it to show how much the scope has grown.
- Everything in `oath` except `met` is protected: changing it needs a new entry in `amendments`.
- Dates are the user's local date, `YYYY-MM-DD`.
