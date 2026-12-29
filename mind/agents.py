"""Run the lead and builder agents on one client's history (Claude Agent SDK)."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from claude_agent_sdk import (
    AgentDefinition,
    AssistantMessage,
    ClaudeAgentOptions,
    PermissionResultAllow,
    PermissionResultDeny,
    ResultMessage,
    TextBlock,
    create_sdk_mcp_server,
    query,
    tool,
)

from mind.item import check, load_drafts, stats
from mind.prompts import BUILDER_PROMPT, LEAD_PROMPT, REVIEW_CHECKS

FILE_TOOLS = ("Read", "Grep", "Glob", "Write", "Edit")
MAX_ITEMS = 5  # kept per client
REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "kept": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "draft name, without .json"},
                    **{k: {"type": "string", "description": v} for k, v in REVIEW_CHECKS.items()},
                },
                "required": ["name", *REVIEW_CHECKS],
            },
        },
        "dropped": {"type": "string", "description": "one line per dropped draft: the check it failed"},
    },
    "required": ["kept", "dropped"],
}


def _server(work_dir: Path, messages: list[dict]):
    def text(content: str) -> dict:
        return {"content": [{"type": "text", "text": content}]}

    def problem_list(status: str, problems: list[str]) -> dict:
        return text("\n- ".join([status, *problems]))

    @tool("dataset_stats", "How the run's items spread over categories and directions, and this client's drafts.", {})
    async def dataset_stats(_args: dict) -> dict:
        return text(stats(work_dir))

    @tool("check_item", "Validate a draft file; returns OK or every problem found.", {"path": str})
    async def check_item(args: dict) -> dict:
        try:
            problems = check(json.loads((work_dir / args["path"]).read_text(encoding="utf-8")), messages)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            problems = [f"cannot check {args['path']}: {error!r}"]
        return problem_list("FAILED", problems) if problems else text("OK")

    @tool("submit_review", f"Record the kept drafts (0-{MAX_ITEMS}) with their checklist.", REVIEW_SCHEMA)
    async def submit_review(args: dict) -> dict:
        drafts, names = load_drafts(work_dir), [c["name"] for c in args["kept"]]
        problems = [f"{k}: no such draft" for k in names if k not in drafts]
        problems += [f"{k}: {p}" for k in names if k in drafts for p in check(drafts[k], messages)]
        if len(names) > MAX_ITEMS or len(set(names)) < len(names):
            problems.append(f"keep at most {MAX_ITEMS} drafts, each once")
        if problems:
            return problem_list("REJECTED", problems)
        (work_dir / "review.json").write_text(json.dumps(args, indent=2, ensure_ascii=False), encoding="utf-8")
        return text("Recorded.")

    return create_sdk_mcp_server("mind", tools=[dataset_stats, check_item, submit_review])


def _permit(work_dir: Path):
    """Allow builders, the tools above, and file tools inside the work directory, with the history read-only."""

    async def permit(name: str, args: dict, _context) -> PermissionResultAllow | PermissionResultDeny:
        if name.startswith("mcp__mind__"):
            return PermissionResultAllow()
        if name in ("Agent", "Task"):
            if args.get("subagent_type") == "builder" and not args.get("run_in_background"):
                return PermissionResultAllow()
            return PermissionResultDeny(message="launch only builder subagents, in the foreground")
        if name in FILE_TOOLS:
            path = (work_dir / (args.get("file_path") or args.get("path") or ".")).resolve()
            if not path.is_relative_to(work_dir):
                return PermissionResultDeny(message=f"{path} is outside {work_dir}")
            if name in ("Write", "Edit") and not path.is_relative_to(work_dir / "items"):
                return PermissionResultDeny(message="write only to items/")
            return PermissionResultAllow()
        return PermissionResultDeny(message=f"{name} is not available")

    return permit


async def build_items(work_dir: Path, messages: list[dict], model: str, budget: float) -> dict:
    """Build items from the history in `work_dir/history`: drafts in `items/`, the lead's choice in `review.json`."""
    work_dir = work_dir.resolve()
    (work_dir / "items").mkdir(exist_ok=True)
    options = ClaudeAgentOptions(
        system_prompt=LEAD_PROMPT.format(work_dir=work_dir),
        model=model,
        agents={
            "builder": AgentDefinition(
                description="Turns one anchor and its reports into one checked draft item. One per anchor.",
                prompt=BUILDER_PROMPT.format(work_dir=work_dir),
                tools=[*FILE_TOOLS, "mcp__mind__dataset_stats", "mcp__mind__check_item"],
                model=model,
            )
        },
        tools=["Agent", *FILE_TOOLS],
        mcp_servers={"mind": _server(work_dir, messages)},
        strict_mcp_config=True,
        can_use_tool=_permit(work_dir),
        max_budget_usd=budget,
        cwd=str(work_dir),
        setting_sources=[],
        # Only our builders, always in the foreground: can_use_tool is not consulted for built-in or background agents.
        env={"CLAUDE_AGENT_SDK_DISABLE_BUILTIN_AGENTS": "1", "CLAUDE_CODE_DISABLE_BACKGROUND_TASKS": "1"},
    )

    result, finished = None, asyncio.Event()

    async def prompt():  # can_use_tool needs a streamed prompt that stays open until the end
        yield {"type": "user", "message": {"role": "user", "content": "Build MIND items from this client's history."}}
        await finished.wait()

    with (work_dir / "log.jsonl").open("w", encoding="utf-8") as log:
        async for message in query(prompt=prompt(), options=options):
            log.write(json.dumps({"type": type(message).__name__, "message": str(message)}, ensure_ascii=False) + "\n")
            log.flush()
            if isinstance(message, AssistantMessage) and message.parent_tool_use_id is None:
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(f"[{work_dir.name}] {block.text[:300]}", flush=True)
            if isinstance(message, ResultMessage):
                result = message
                finished.set()
    if result is None or not (work_dir / "review.json").exists():
        raise RuntimeError("the lead submitted no review")
    return {"cost_usd": result.total_cost_usd, "turns": result.num_turns, "drafts": len(load_drafts(work_dir))}
