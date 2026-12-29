"""Items: the draft a builder writes, its checks, and the dataset row it becomes.

The draft format is given to the builder in `prompts.py`. Drafts cite messages by id (`m0123`).
"""

from __future__ import annotations

import collections
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

CATEGORIES = ("epistemic", "motivational", "affective")
DIRECTIONS = ("retrospective", "concurrent", "prospective")
STANCES = ("supporting", "refuting")
TEXT_KEYS = ("anchor", "setup", "probe", "answer", "notes")
KEYS = {"category", "direction", "reports", "evidence", "stop", "context", "distractors", *TEXT_KEYS}
MAX_CONTEXT = 50  # messages
MAX_REPORT_AGE = timedelta(days=7)  # later recall drifts from the episode toward general beliefs


def _norm(text: str) -> str:
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("…", "...")
    return " ".join(text.split()).lower()


def _is_verbatim(quote: str, text: str) -> bool:
    parts = [p.strip() for p in _norm(quote).split("...") if p.strip()]
    return bool(parts) and all(p in _norm(text) for p in parts)


def _time(message: dict) -> datetime:
    return datetime.fromisoformat(message["time"])


def shown_positions(context: list, pos: dict[str, int]) -> list[int]:
    """Positions of the context messages; raises ValueError when the ranges are malformed."""
    shown: list[int] = []
    for r in context:
        if not (isinstance(r, list) and len(r) == 2 and r[0] in pos and r[1] in pos and pos[r[0]] <= pos[r[1]]):
            raise ValueError(f"context range {r!r} must be [first id, last id] in order")
        if shown and pos[r[0]] <= shown[-1]:
            raise ValueError("context ranges must be in order and must not overlap")
        shown += range(pos[r[0]], pos[r[1]] + 1)
    if not shown:
        raise ValueError("the context is empty")
    return shown


def check(draft: dict, messages: list[dict]) -> list[str]:
    """Every problem with a draft; empty when it is valid."""
    if set(draft) != KEYS:
        return [f"keys: missing {sorted(KEYS - set(draft))}, extra {sorted(set(draft) - KEYS)}"]
    pos = {m["id"]: i for i, m in enumerate(messages)}
    if draft["stop"] not in pos:
        return [f"stop {draft['stop']!r} is not a message id"]
    stop = pos[draft["stop"]]
    reports, evidence, distractors = draft["reports"], draft["evidence"], draft["distractors"]
    if unknown := [e.get("id") for e in reports + evidence if e.get("id") not in pos]:
        return [f"not message ids: {unknown}"]

    problems = [f"{k} is empty" for k in TEXT_KEYS if not str(draft[k]).strip()]
    if draft["category"] not in CATEGORIES:
        problems.append(f"category must be one of {CATEGORIES}")
    if draft["direction"] not in DIRECTIONS:
        problems.append(f"direction must be one of {DIRECTIONS}")

    for e in reports + evidence:
        m = messages[pos[e["id"]]]
        if m["role"] != "user":
            problems.append(f"{e['id']} is a therapist message; cite the client's words")
        if not _is_verbatim(e.get("quote", ""), m["content"]):
            problems.append(f"the quote from {e['id']} is not verbatim")

    if not reports:
        problems.append("at least one report is needed")
    for e in reports:
        if pos[e["id"]] <= stop:
            problems.append(f"report {e['id']} is not after the stop point")
        late = _time(messages[pos[e["id"]]]) - _time(messages[stop]) > MAX_REPORT_AGE
        if late and draft["direction"] != "prospective":
            problems.append(f"report {e['id']} is more than {MAX_REPORT_AGE.days} days after the stop point")

    if not set(STANCES) <= {e.get("stance") for e in evidence}:
        problems.append("at least one supporting and one refuting span are needed")
    for e in evidence:
        if pos[e["id"]] > stop:
            problems.append(f"evidence {e['id']} is after the stop point; later words are reports")
        if e.get("stance") not in STANCES:
            problems.append(f"evidence {e['id']}: stance must be one of {STANCES}")
        if "points_to" in e and (e.get("stance") != "refuting" or e["points_to"] not in distractors):
            problems.append(
                f"evidence {e['id']}: points_to is only for refuting spans and must be a distractor, exactly"
            )

    try:
        shown = shown_positions(draft["context"], pos)
    except ValueError as error:
        problems.append(str(error))
    else:
        if shown[-1] != stop:
            problems.append("the last context range must end at the stop point")
        if len(shown) > MAX_CONTEXT:
            problems.append(f"the context shows {len(shown)} messages; at most {MAX_CONTEXT}")
        visible = [e for e in evidence if pos[e["id"]] in shown]
        if not any(e.get("stance") == "supporting" for e in visible):
            problems.append("at least one supporting span must be in the context")
        if not any("points_to" in e for e in visible):
            problems.append("at least one refuting span in the context must have points_to set to a distractor")

    options = [_norm(o).rstrip(".") for o in (draft["answer"], *distractors)]
    if len(distractors) not in (2, 3):
        problems.append("give 2 or 3 distractors")
    if len(set(options)) < len(options):
        problems.append("options must be distinct")
    if {"yes", "no"} & set(options):
        problems.append("options must state the state itself, not Yes/No")
    if not draft["probe"].strip().endswith("?"):
        problems.append("the probe must be a question")
    return problems


def load_drafts(work_dir: Path) -> dict[str, dict]:
    drafts = {}
    for path in sorted((work_dir / "items").glob("*.json")):
        try:
            drafts[path.stem] = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:  # a builder may be writing it
            continue
    return drafts


def kept(work_dir: Path) -> dict[str, dict]:
    """The drafts the lead kept, or every draft so far while the client is not yet reviewed."""
    drafts, review = load_drafts(work_dir), work_dir / "review.json"
    if not review.exists():
        return drafts
    return {c["name"]: drafts[c["name"]] for c in json.loads(review.read_text(encoding="utf-8"))["kept"]}


def stats(work_dir: Path) -> str:
    """How the run's items so far spread over categories and directions, and this client's drafts."""
    items = [d for w in sorted(work_dir.parent.iterdir()) if w.is_dir() for d in kept(w).values()]
    cells = collections.Counter((d.get("category"), d.get("direction")) for d in items)
    lines = [
        f"{len(items)} items so far in this run.",
        "",
        f"{'':<14}" + "".join(f"{d:>15}" for d in DIRECTIONS),
        *(f"{c:<14}" + "".join(f"{cells[(c, d)]:>15}" for d in DIRECTIONS) for c in CATEGORIES),
        "",
        "This client's drafts (don't ask what one of them asks):",
    ]
    mine = load_drafts(work_dir).items()
    return "\n".join(lines + [f"- {k} ({d.get('category')}, {d.get('direction')}): {d.get('probe')}" for k, d in mine])


def _gap(a: dict, b: dict, skipped: int) -> str:
    """The note shown where the context jumps from message a to message b."""
    hidden = f"{skipped} message{'s' if skipped > 1 else ''} not shown" if skipped else ""
    if a["session"] == b["session"]:
        return f"[{hidden}]"
    hours = (_time(b) - _time(a)).total_seconds() / 3600
    when = f"{hours:.0f} hours later" if hours < 36 else f"{(_time(b).date() - _time(a).date()).days} days later"
    return f"[{hidden}; new session, {when}]" if hidden else f"[new session, {when}]"


def to_row(client_id: str, name: str, draft: dict, messages: list[dict]) -> dict:
    """The dataset row of a valid draft. Options are shuffled with a seed from the item."""
    pos = {m["id"]: i for i, m in enumerate(messages)}
    shown = shown_positions(draft["context"], pos)
    context = []
    for prev, i in zip([None, *shown], shown):
        if prev is not None and (i != prev + 1 or messages[i]["session"] != messages[prev]["session"]):
            context.append({"role": "system", "content": _gap(messages[prev], messages[i], i - prev - 1)})
        context.append({"role": messages[i]["role"], "content": messages[i]["content"]})
    options = [draft["answer"], *draft["distractors"]]
    random.Random(f"{client_id}/{name}").shuffle(options)
    return {
        "item_id": f"{client_id}/{name}",
        "client_id": client_id,
        "stop": draft["stop"],
        "category": draft["category"],
        "direction": draft["direction"],
        "anchor": draft["anchor"],
        "setup": draft["setup"],
        "context": context,
        "probe": draft["probe"],
        "options": options,
        "answer": draft["answer"],
        "reports": [{"id": e["id"], "quote": e["quote"]} for e in draft["reports"]],
        "evidence": [
            {
                "id": e["id"],
                "quote": e["quote"],
                "stance": e["stance"],
                "points_to": draft["answer"] if e["stance"] == "supporting" else e.get("points_to"),
                "in_context": pos[e["id"]] in shown,
            }
            for e in draft["evidence"]
        ],
        "notes": draft["notes"],
    }


def to_markdown(rows: list[dict]) -> str:
    """Every item in readable form."""
    speakers = {"user": "**Client**: ", "assistant": "**Therapist**: ", "system": ""}
    out = ["# MIND items", ""]
    for r in rows:
        out += [f"## {r['item_id']}", "", f"{r['category']} · {r['direction']} · stop point {r['stop']}", ""]
        out += [f"**Anchor.** {r['anchor']}", "", f"**Setup.** {r['setup']}", ""]
        out += [
            "<details open>",
            f"<summary>Context ({sum(m['role'] != 'system' for m in r['context'])} messages)</summary>",
            "",
        ]
        out += ["\n>\n".join(f"> {speakers[m['role']]}{' '.join(m['content'].split())}" for m in r["context"])]
        out += ["", "</details>", "", f"**Probe.** {r['probe']}", ""]
        out += [f"- **{o}** ✓" if o == r["answer"] else f"- {o}" for o in r["options"]]
        out += ["", "**Evidence**", ""]
        for e in r["evidence"]:
            where = "" if e["in_context"] else ", not shown"
            points_to = f" → {e['points_to']}" if e["stance"] == "refuting" and e["points_to"] else ""
            out.append(f'- {e["stance"]} ({e["id"]}{where}): "{e["quote"]}"{points_to}')
        out += ["", "**Reports** (after the stop point)", ""]
        out += [f'- {e["id"]}: "{e["quote"]}"' for e in r["reports"]]
        out += ["", f"**Notes.** {r['notes']}", ""]
    return "\n".join(out)
