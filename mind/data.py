"""Client transcripts: the input format, and the files the agents read.

One JSON file per client, `<client_id>.json`:

    {
      "client_id": "joel",
      "sessions": [
        {"time": "2026-03-15T20:40", "messages": [{"role": "user", "content": "..."}, ...]},
        ...
      ]
    }

Sessions are in time order and `time` is the local start time. `user` is the client, `assistant` the therapist.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

SPEAKERS = {"user": "client", "assistant": "therapist"}
PREVIEW = 100  # characters of each session's first client message shown in the index


def load_client(path: Path) -> dict:
    """Read and validate one client's transcript."""
    client = json.loads(path.read_text(encoding="utf-8"))
    if client["client_id"] != path.stem:
        raise ValueError(f"{path}: client_id {client['client_id']!r} must match the file name")
    times = [datetime.fromisoformat(s["time"]) for s in client["sessions"]]
    if not times or times != sorted(times):
        raise ValueError(f"{path}: sessions must be non-empty and in time order")
    for k, session in enumerate(client["sessions"], start=1):
        if not any(m["role"] == "user" for m in session["messages"]):
            raise ValueError(f"{path}: session {k} has no client message")
        for m in session["messages"]:
            if m["role"] not in SPEAKERS or not m["content"].strip():
                raise ValueError(f"{path}: session {k} has a message with an unknown role or no content")
    return client


def flatten(client: dict) -> list[dict]:
    """The client's messages in order, numbered m0001, m0002, ... across sessions S1, S2, ..."""
    messages = []
    for k, session in enumerate(client["sessions"], start=1):
        for m in session["messages"]:
            messages.append(
                {
                    "id": f"m{len(messages) + 1:04d}",
                    "session": f"S{k}",
                    "time": session["time"],
                    "role": m["role"],
                    "content": m["content"].strip(),
                }
            )
    return messages


def export_history(client: dict, out_dir: Path) -> None:
    """Write `index.md` (one line per session) and `sessions/S<k>.md` (one line per message)."""
    (out_dir / "sessions").mkdir(parents=True, exist_ok=True)
    messages = flatten(client)
    index = ["# Sessions", ""]
    for k, session in enumerate(client["sessions"], start=1):
        rows = [m for m in messages if m["session"] == f"S{k}"]
        time = datetime.fromisoformat(session["time"]).strftime("%Y-%m-%d %H:%M")
        lines = [f"[{m['id']}] {SPEAKERS[m['role']]}: {m['content']}" for m in rows]
        text = f"# Session S{k}, {time}\n\n" + "\n\n".join(lines) + "\n"
        (out_dir / "sessions" / f"S{k}.md").write_text(text, encoding="utf-8")
        said = [m["content"] for m in rows if m["role"] == "user"]
        preview = " ".join(said[0].split())[:PREVIEW]
        index.append(
            f"- S{k}: {time}, {rows[0]['id']}-{rows[-1]['id']}, {len(said)} client messages. Starts: {preview}"
        )
    (out_dir / "index.md").write_text("\n".join(index) + "\n", encoding="utf-8")
