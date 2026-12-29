#!/usr/bin/env python3
"""Build MIND items from client transcripts (format in `mind/data.py`)."""

from __future__ import annotations

import argparse
import asyncio
import json
import shutil
import traceback
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from mind.agents import build_items
from mind.data import export_history, flatten, load_client
from mind.item import kept, to_markdown, to_row

ROOT = Path(__file__).resolve().parent


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--clients", type=Path, default=ROOT / "data" / "clients", help="folder of client transcripts")
    p.add_argument("--model", default="claude-opus-5-5", help="model of the lead and the builders")
    p.add_argument("--budget", type=float, default=40.0, help="USD limit per client")
    p.add_argument("--concurrency", type=int, default=5, help="clients run at once")
    p.add_argument("--resume", type=Path, help="a results folder to finish; clients already done are skipped")
    return p.parse_args()


async def run_client(client: dict, work_dir: Path, args: argparse.Namespace) -> None:
    shutil.rmtree(work_dir, ignore_errors=True)  # an interrupted attempt starts afresh
    export_history(client, work_dir / "history")
    result = await build_items(work_dir, flatten(client), args.model, args.budget)
    (work_dir / "result.json").write_text(json.dumps(result, indent=2))
    print(f"[{work_dir.name}] done: {result}", flush=True)


async def main() -> None:
    args = parse_args()
    load_dotenv(ROOT / ".env")
    clients = [load_client(p) for p in sorted(args.clients.glob("*.json"))]
    out_dir = args.resume or ROOT / "results" / f"{datetime.now():%Y%m%d-%H%M%S}"
    gate = asyncio.Semaphore(args.concurrency)

    async def run_one(client: dict) -> None:
        work_dir = out_dir / client["client_id"]
        if (work_dir / "result.json").exists():
            return
        async with gate:
            try:
                await run_client(client, work_dir, args)
            except Exception:  # one client's failure does not stop the others
                traceback.print_exc()

    await asyncio.gather(*(run_one(c) for c in clients))

    rows, failed = [], []
    for client in clients:
        work_dir = out_dir / client["client_id"]
        if not (work_dir / "result.json").exists():
            failed.append(client["client_id"])
            continue
        rows += [to_row(client["client_id"], name, draft, flatten(client)) for name, draft in kept(work_dir).items()]
    with (out_dir / "items.jsonl").open("w", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    (out_dir / "items.md").write_text(to_markdown(rows), encoding="utf-8")
    print(f"{len(rows)} items from {len(clients) - len(failed)} clients -> {out_dir}")
    if failed:
        raise SystemExit(f"failed: {', '.join(failed)}; retry with --resume {out_dir}")


if __name__ == "__main__":
    asyncio.run(main())
