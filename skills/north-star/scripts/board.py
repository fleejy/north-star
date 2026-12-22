#!/usr/bin/env python3
"""Check a north-star state file and draw its board. Standard library only."""
import argparse
import copy
import datetime as dt
import html
import json
import re
import sys

STALE_DAYS = 14
VERDICTS = ("toward", "detour", "drift")
STATES = ("focus", "waiting", "parked", "finished")
TAG = re.compile(r'<script type="application/json" id="north-star-state">(.*?)</script>', re.S)


def load(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if text.lstrip().startswith("<"):
        found = TAG.search(text)
        if not found:
            sys.exit(f"{path}: no north-star state inside this page")
        text = found.group(1)
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        sys.exit(f"{path}: not valid JSON ({e})")


def conditions(s):
    return [c for g in s["oath"]["goals"] for c in g["done"]]


def active(s):
    return [p for p in s["projects"] if p["state"] in ("focus", "waiting")]


def is_date(v):
    try:
        dt.date.fromisoformat(v)
        return True
    except (TypeError, ValueError):
        return False


def sworn_text(s):
    """The protected part of the oath: all of it except evidence and amendments."""
    o = copy.deepcopy(s["oath"])
    o.pop("amendments", None)
    for g in o["goals"]:
        for c in g["done"]:
            c.pop("met", None)
            c.pop("amendment", None)
    return o


def check(s, prev=None):
    err = []
    try:
        oath, projects, sessions = s["oath"], s["projects"], s["sessions"]
        goals = oath["goals"]
        conds = conditions(s)
        ids = [c["id"] for c in conds]
        states = [p["state"] for p in projects]
        pids = [p["id"] for p in projects]
        [p["name"] for p in projects], [c["text"] for c in conds], [g["goal"] for g in goals]
    except (KeyError, TypeError) as e:
        return [f"The state is missing {e}. See references/state-format.md."]

    lim = {"focus": 4, "board": 7, **s.get("limits", {})}
    if not 3 <= lim["focus"] <= 5:
        err.append("limits.focus must be 3 to 5.")
    if not 5 <= lim["board"] <= 9:
        err.append("limits.board must be 5 to 9.")
    if not str(oath.get("vision", "")).strip():
        err.append("The oath has no vision.")
    if not is_date(oath.get("sworn")):
        err.append("oath.sworn must be a date, YYYY-MM-DD.")
    if not 1 <= len(goals) <= 4:
        err.append(f"There are {len(goals)} goals; keep it to 1 to 4.")
    for g in goals:
        if not 1 <= len(g["done"]) <= 4:
            err.append(f"Goal '{g['goal']}' has {len(g['done'])} conditions; keep it to 1 to 4.")
    for name, values in (("condition", ids), ("project", pids)):
        for v in sorted({v for v in values if values.count(v) > 1}):
            err.append(f"Two {name}s share the id {v}.")
    for c in conds:
        m = c.get("met")
        if m and not (isinstance(m, dict) and str(m.get("evidence", "")).strip() and is_date(m.get("on"))):
            err.append(f"{c['id']} is marked met without a date and evidence.")
        a = c.get("amendment")
        if a is not None and not (isinstance(a, int) and 1 <= a <= len(oath.get("amendments", []))):
            err.append(f"{c['id']} points to amendment {a}, which doesn't exist.")

    for p in projects:
        if p["state"] not in STATES:
            err.append(f"Project '{p['name']}' has an unknown state '{p['state']}'.")
        for x in p.get("serves", []):
            if x not in ids:
                err.append(f"Project '{p['name']}' serves {x}, which is not in the oath.")
        if p["state"] in ("focus", "waiting") and not p.get("serves"):
            err.append(f"Project '{p['name']}' is active but serves no condition. Park it, or ask the user about an amendment.")
        if p["state"] == "waiting" and not p.get("waiting_on"):
            err.append(f"Project '{p['name']}' is waiting, but on what? Set waiting_on.")
    focus, board = states.count("focus"), states.count("focus") + states.count("waiting")
    if focus > lim["focus"]:
        err.append(f"{focus} projects are in focus; the limit is {lim['focus']}. Group, finish or park one.")
    if board > lim["board"]:
        err.append(f"{board} projects are on the board; the limit is {lim['board']}. Group, finish or park one.")

    for i, x in enumerate(sessions, 1):
        where = f"Session {i} ({x.get('on')})"
        if not is_date(x.get("on")):
            err.append(f"{where} needs a date, YYYY-MM-DD.")
        if not str(x.get("did", "")).strip():
            err.append(f"{where} doesn't say what was done.")
        if x.get("verdict") not in VERDICTS:
            err.append(f"{where} has verdict '{x.get('verdict')}'; use toward, detour or drift.")
        elif x["verdict"] != "toward" and not x.get("why"):
            err.append(f"{where} is a {x['verdict']} and needs a why.")
        if x.get("project") is None:
            if x.get("verdict") != "drift":
                err.append(f"{where} served no project, so its verdict must be drift.")
        elif x["project"] not in pids:
            err.append(f"{where} names project {x['project']}, which doesn't exist.")

    if prev:
        old, new = prev["oath"].get("amendments", []), oath.get("amendments", [])
        if new[: len(old)] != old:
            err.append("Earlier amendments were changed or removed; they are a record.")
        elif sworn_text(prev) != sworn_text(s) and len(new) == len(old):
            err.append("The oath changed without an amendment. Get the user's yes and record it, or restore the old wording.")
        lost = [x for x in prev["sessions"] if x not in sessions]
        if lost:
            err.append(f"{len(lost)} earlier session entries are missing or were rewritten. Merge them back.")
    return err


def signals(s, today):
    """What deserves the user's attention, most important first."""
    out = []
    conds = conditions(s)
    served = {x for p in active(s) for x in p["serves"]}
    unmet = [c for c in conds if not c.get("met")]
    if not unmet:
        out.append("Every condition is met. Time to call it done, or swear a new goal.")
    for p in active(s):
        runs = [x for x in s["sessions"] if x.get("project") == p["id"]]
        off = [x["verdict"] != "toward" for x in runs[-2:]]
        if runs and runs[-1]["verdict"] == "drift":
            out.append(f"{p['name']} drifted in its last session: {runs[-1]['why']}")
        elif len(off) == 2 and all(off):
            out.append(f"{p['name']} has had two sessions in a row off the direct course.")
        if unmet and all(c.get("met") for c in conds if c["id"] in p["serves"]):
            out.append(f"{p['name']} has met everything it serves. It can finish.")
        elif p["state"] == "focus":
            last = max([x["on"] for x in runs], default=s["oath"]["sworn"])
            days = (today - dt.date.fromisoformat(last)).days
            if days >= STALE_DAYS:
                out.append(f"{p['name']} is in focus but hasn't moved for {days} days.")
        n = sum(1 for t in p.get("threads", []) if t.get("open", True))
        if n > 4:
            out.append(f"{p['name']} has {n} open threads. Close or group some to get to 4.")
    for c in unmet:
        if c["id"] not in served:
            out.append(f"No active project works on: {c['text']}")
    loose = [x for x in s["sessions"][-7:] if x.get("project") is None]
    if loose:
        out.append(f"{len(loose)} of the last {len(s['sessions'][-7:])} sessions served no project.")
    added = [c for c in conds if c.get("amendment")]
    if added:
        out.append(f"Scope has grown by {len(added)} condition{'s' if len(added) > 1 else ''} since the oath was sworn.")
    if not s["oath"].get("never"):
        out.append('No "never" lines are set, so "whatever it takes" has no limit.')
    return out


def brief(s, today):
    conds = conditions(s)
    lim = {"focus": 4, "board": 7, **s.get("limits", {})}
    act = active(s)
    lines = [f"Purpose: {s['oath']['purpose']}"] if s["oath"].get("purpose") else []
    lines.append(f"Vision: {s['oath']['vision']}")
    for g in s["oath"]["goals"]:
        met = sum(1 for c in g["done"] if c.get("met"))
        lines.append(f"Goal: {g['goal']} ({met} of {len(g['done'])} met)")
    for x in s["oath"].get("never", []):
        lines.append(f"Never: {x}")
    lines.append(f"In focus {sum(p['state'] == 'focus' for p in act)}/{lim['focus']}, on the board {len(act)}/{lim['board']}, "
                 f"parked {sum(p['state'] == 'parked' for p in s['projects'])}")
    text = {c["id"]: c["text"] for c in conds}
    for p in act:
        wait = f" (waiting on {p['waiting_on']})" if p["state"] == "waiting" else ""
        lines.append(f"- {p['name']}{wait} -> {text[p['serves'][0]]}. Next: {p.get('next') or 'not set'}")
    sig = signals(s, today)
    lines += [f"! {x}" for x in sig[:4]]
    if len(sig) > 4:
        lines.append(f"! and {len(sig) - 4} more on the board")
    return "\n".join(lines)


# ---------- drawing ----------
E = lambda v: html.escape(str(v), quote=True)


def day(v):
    d = dt.date.fromisoformat(v)
    return f"{d:%b} {d.day}"


def track(runs):
    """The project's last 7 sessions against a straight course line."""
    runs = runs[-7:]
    if not runs:
        return '<p class="quiet">No sessions yet</p>'
    y = {"toward": 9, "detour": 22, "drift": 37}
    pts = [(10 + i * 26, y[r["verdict"]], r) for i, r in enumerate(runs)]
    end = 10 + 7 * 26
    body = f'<line class="course" x1="2" y1="9" x2="{end - 8}" y2="9"/><path class="star" d="M{end} 1l2.2 5.8 5.8 2.2-5.8 2.2L{end} 17l-2.2-5.8L{end-8} 9l5.8-2.2z"/>'
    body += f'<polyline class="path" points="{" ".join(f"{a},{b}" for a, b, _ in pts)}"/>'
    for a, b, r in pts:
        tip = f"<title>{E(day(r['on']))}, {r['verdict']}: {E(r['did'])}</title>"
        if r["verdict"] == "toward":
            body += f'<circle class="toward" cx="{a}" cy="{b}" r="5">{tip}</circle>'
        elif r["verdict"] == "detour":
            body += f'<circle class="detour" cx="{a}" cy="{b}" r="4.5">{tip}</circle>'
        else:
            body += f'<rect class="drift" x="{a-4.5}" y="{b-4.5}" width="9" height="9" transform="rotate(45 {a} {b})">{tip}</rect>'
    label = "Last sessions: " + ", ".join(r["verdict"] for r in runs)
    return f'<svg class="track" viewBox="0 0 {end + 10} 46" role="img" aria-label="{E(label)}">{body}</svg>'


def project_html(p, s, text):
    runs = [x for x in s["sessions"] if x.get("project") == p["id"]]
    state = "In focus" if p["state"] == "focus" else f"Waiting on {E(p['waiting_on'])}"
    also = [text[x] for x in p["serves"][1:]]
    threads = [t["title"] for t in p.get("threads", []) if t.get("open", True)]
    out = f'<article class="project {p["state"]}"><div class="who"><h4>{E(p["name"])}</h4><p class="state">{state}</p></div>{track(runs)}'
    out += f'<div class="next"><p><b>Next</b> {E(p.get("next") or "not set")}</p>'
    if threads:
        out += f'<p class="quiet">Open threads: {E("; ".join(threads))}</p>'
    if also:
        out += f'<p class="quiet">Also serves: {E("; ".join(also))}</p>'
    return out + "</div></article>"


def render(s, today):
    o, conds, act = s["oath"], conditions(s), active(s)
    lim = {"focus": 4, "board": 7, **s.get("limits", {})}
    text = {c["id"]: c["text"] for c in conds}
    names = {p["id"]: p["name"] for p in s["projects"]}
    serves = {p["id"]: p.get("serves", []) for p in s["projects"]}
    met = sum(1 for c in conds if c.get("met"))
    grown = sum(1 for c in conds if c.get("amendment"))
    parked = [p for p in s["projects"] if p["state"] == "parked"]
    finished = [p for p in s["projects"] if p["state"] == "finished"]
    sig = signals(s, today)

    stats = [(f"{met} of {len(conds)}", "conditions met"),
             (f"{sum(p['state'] == 'focus' for p in act)} of {lim['focus']}", "places in focus"),
             (f"{len(act)} of {lim['board']}", "places on the board"),
             (f"+{grown}" if grown else "None", "scope added since sworn")]
    h = "<header>"
    if o.get("purpose"):
        h += f'<p class="purpose">{E(o["purpose"])}</p>'
    h += f'<p class="kicker">The vision</p><h1>{E(o["vision"])}</h1><dl class="stats">'
    h += "".join(f"<div><dt>{E(b)}</dt><dd>{E(a)}</dd></div>" for a, b in stats) + "</dl></header>"

    h += '<div class="pair"><section class="attention"><h2>Needs your attention</h2>'
    if sig:
        h += "<ul>" + "".join(f"<li>{E(x)}</li>" for x in sig[:4]) + "</ul>"
        if len(sig) > 4:
            h += f'<details><summary>{len(sig) - 4} more</summary><ul>' + "".join(f"<li>{E(x)}</li>" for x in sig[4:]) + "</ul></details>"
    else:
        h += "<p>Nothing. Every project is on course.</p>"
    h += '</section><section class="never"><h2>Never, whatever it takes</h2>'
    nev = o.get("never", [])
    h += ("<ul>" + "".join(f"<li>{E(x)}</li>" for x in nev) + "</ul>") if nev else "<p>No lines set yet.</p>"
    h += "</section></div>"

    h += '<p class="legend"><span><i class="k toward"></i>Toward the goal</span><span><i class="k detour"></i>Needed detour</span><span><i class="k drift"></i>Drift</span><span class="quiet">Each mark is one session, oldest first</span></p>'
    for g in o["goals"]:
        h += f'<section class="goal"><h2>{E(g["goal"])}</h2>'
        for c in g["done"]:
            here = [p for p in act if p["serves"][0] == c["id"]]
            else_ = [p["name"] for p in act if c["id"] in p["serves"][1:]]
            m = c.get("met")
            h += f'<div class="cond{" met" if m else ""}"><div class="when"><p class="tick">{"Met " + E(day(m["on"])) if m else "Done when"}</p><h3>{E(c["text"])}</h3>'
            if m:
                h += f'<p class="quiet">{E(m["evidence"])}</p>'
            if c.get("amendment"):
                h += f'<p class="quiet">Added by amendment {c["amendment"]}</p>'
            h += '</div><div class="projects">' + "".join(project_html(p, s, text) for p in here)
            if else_:
                h += f'<p class="empty">Also moved by {E(", ".join(else_))}</p>'
            elif not here:
                h += f'<p class="empty">{"No work left here" if m else "No active project works on this"}</p>'
            h += "</div></div>"
        h += "</section>"

    h += '<section class="log"><h2>Latest sessions</h2>'
    recent = s["sessions"][-7:][::-1]
    if recent:
        h += '<div class="scroll"><table><thead><tr><th>Day</th><th>Verdict</th><th>What changed</th><th>Rolls up to</th></tr></thead><tbody>'
        for x in recent:
            pid = x.get("project")
            up = f'{E(names[pid])}<br><span class="quiet">{E(text[serves[pid][0]]) if serves[pid] else "No condition"}</span>' if pid else '<span class="quiet">Nothing in the oath</span>'
            if pid and x["verdict"] == "drift":
                up = f'<span class="quiet">Nothing; it came up during {E(names[pid])}</span>'
            why = f'<br><span class="quiet">{E(x["why"])}</span>' if x.get("why") else ""
            h += f'<tr><td>{E(day(x["on"]))}</td><td><i class="k {x["verdict"]}"></i>{x["verdict"].capitalize()}</td><td>{E(x["did"])}{why}</td><td>{up}</td></tr>'
        h += "</tbody></table></div>"
    else:
        h += "<p>No sessions logged yet.</p>"
    h += "</section>"

    def fold(title, rows):
        return f"<details><summary>{title} ({len(rows)})</summary><ul>" + "".join(f"<li>{r}</li>" for r in rows) + "</ul></details>" if rows else ""

    h += '<section class="folds">'
    h += fold("Parked, not forgotten", [E(p["name"]) + (f' <span class="quiet">{E(p["why"])}</span>' if p.get("why") else "") for p in parked])
    h += fold("Finished", [E(p["name"]) for p in finished])
    h += fold("Amendments to the oath", [f'{E(day(a["on"]))}: {E(a["change"])} <span class="quiet">{E(a.get("why", ""))}</span>' for a in o.get("amendments", [])])
    h += f'</section><footer>Sworn {E(day(o["sworn"]))}. Board drawn {E(day(today.isoformat()))}; it changes only when a session updates it.</footer>'

    state = json.dumps(s, ensure_ascii=False).replace("<", "\\u003c")
    return PAGE.replace("%%BODY%%", h).replace("%%TITLE%%", E("North Star: " + o["vision"][:60])).replace("%%STATE%%", state)


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%%TITLE%%</title><style>
:root{color-scheme:light;--bg:#edf1f3;--card:#fbfcfd;--ink:#13232e;--quiet:#53646f;--rule:#c9d3d9;--sea:#0a5a78;--ochre:#8a5a00;--red:#b8341b}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){color-scheme:dark;--bg:#0f1a21;--card:#17252e;--ink:#e6edf1;--quiet:#9db0bb;--rule:#31434e;--sea:#6cc0de;--ochre:#e0ac4c;--red:#f48a70}}
:root[data-theme=dark]{color-scheme:dark;--bg:#0f1a21;--card:#17252e;--ink:#e6edf1;--quiet:#9db0bb;--rule:#31434e;--sea:#6cc0de;--ochre:#e0ac4c;--red:#f48a70}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 "Avenir Next",Avenir,"Segoe UI",Roboto,"Helvetica Neue",sans-serif}
main{max-width:1080px;margin:auto;padding:40px 24px 56px}h1,h2,h3,h4,p,ul,dl,dd{margin:0}ul{padding-left:1.1em}li+li{margin-top:6px}
h1{font-size:clamp(1.6rem,3.6vw,2.5rem);line-height:1.18;font-weight:600;max-width:24em;text-wrap:balance}h2{font-size:1.15rem;font-weight:600;margin-bottom:10px}h3{font-size:1rem;font-weight:600;line-height:1.35}h4{font-size:1rem;font-weight:600;line-height:1.3}
.kicker,.tick{color:var(--sea);font-size:.875rem;font-weight:600}.quiet,.state,dt,footer{color:var(--quiet);font-size:.875rem}
.purpose{font-size:1.1rem;font-weight:600;padding-bottom:16px;margin-bottom:24px;border-bottom:1px solid var(--rule)}.stats{display:flex;flex-wrap:wrap;gap:12px 40px;margin-top:22px}.stats div{display:flex;flex-direction:column-reverse}.stats dd{font-size:1.3rem;font-weight:600;font-variant-numeric:tabular-nums}
.pair{display:grid;grid-template-columns:3fr 2fr;gap:32px;margin:32px 0;padding:22px 0;border-block:1px solid var(--rule)}.attention h2{color:var(--red)}
.legend{display:flex;flex-wrap:wrap;gap:6px 22px;font-size:.875rem;align-items:center}.k{display:inline-block;width:10px;height:10px;margin-right:8px;border-radius:50%}.k.toward{background:var(--sea)}.k.detour{border:2.5px solid var(--ochre)}.k.drift{background:var(--red);border-radius:0;transform:rotate(45deg) scale(.85)}
.goal{margin-top:28px}.goal>h2{font-size:1.35rem}.cond{display:grid;grid-template-columns:250px 1fr;gap:28px;padding:18px 0;border-top:1px solid var(--rule)}.projects{display:grid;gap:10px;align-content:start;min-width:0}
.project{display:grid;grid-template-columns:170px 200px 1fr;gap:20px;align-items:center;background:var(--card);border-radius:8px;padding:14px 18px}.waiting{background:none;border:1px dashed var(--rule)}.next{font-size:.94rem;min-width:0;overflow-wrap:anywhere}.empty{color:var(--quiet);font-size:.94rem;padding:4px 0}.met h3{color:var(--quiet)}
.track{width:200px;max-width:100%;display:block}.course{stroke:var(--rule);stroke-width:2;stroke-dasharray:3 4}.path{fill:none;stroke:var(--quiet);stroke-width:1.5}.star,circle.toward{fill:var(--sea)}circle.detour{fill:var(--card);stroke:var(--ochre);stroke-width:2.5}rect.drift{fill:var(--red)}
.log{margin-top:36px}.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:.94rem;min-width:620px}th{text-align:left;color:var(--quiet);font-weight:600;font-size:.875rem}th,td{padding:9px 16px 9px 0;border-bottom:1px solid var(--rule);vertical-align:top}td:nth-child(-n+2){white-space:nowrap}
.folds{margin-top:24px}details{padding:8px 0}summary{cursor:pointer;font-weight:600}summary:focus-visible{outline:2px solid var(--sea);outline-offset:3px}details ul{margin-top:8px}footer{margin-top:24px}
@media(max-width:900px){.cond{grid-template-columns:1fr;gap:12px}}@media(max-width:680px){main{padding:24px 16px 40px}.pair{grid-template-columns:1fr;gap:22px}.project{grid-template-columns:1fr;gap:10px}}
</style></head><body><main>%%BODY%%</main>
<script type="application/json" id="north-star-state">%%STATE%%</script></body></html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=("check", "brief", "render"))
    ap.add_argument("state", help="north-star.json, or a board page that carries the state")
    ap.add_argument("out", nargs="?", help="render only: where to write the page")
    ap.add_argument("--previous", help="the state as it was loaded (JSON or page)")
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    a = ap.parse_args()
    if a.command == "render" and not a.out:
        ap.error("render needs an output path")
    s = load(a.state)
    problems = check(s, load(a.previous) if a.previous else None)
    if problems:
        print("\n".join(f"PROBLEM: {p}" for p in problems))
        sys.exit(1)
    if a.command == "check":
        print("OK")
    elif a.command == "brief":
        print(brief(s, a.today))
    else:
        page = render(s, a.today)
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(page)
        print(f"Wrote {a.out}")


if __name__ == "__main__":
    main()
