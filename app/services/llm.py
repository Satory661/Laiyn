import json
import re

from pathlib import Path
from datetime import datetime
from groq import AsyncGroq

from app.config import get_timezone, get_model

PROMPTS_DIR = Path(__file__).resolve().parents[1] / "prompts"


def build_instructions():
    timezone = get_timezone()
    now = datetime.now(timezone)

    instructions = "".join(
        (PROMPTS_DIR / name).read_text(encoding="utf-8")
        for name in ("system.txt", "memory.txt", "tools.txt")
    )

    return instructions.replace(
        "__CURRENT_TIME__", now.strftime("%Y-%m-%d %H:%M")
    ).replace("__TIMEZONE__", timezone.key)


async def generate_turn(history, use_memory=False):
    instructions = build_instructions()

    if not use_memory:
        instructions += "\nВсегда возвращай memories: []."

    async with AsyncGroq(
        timeout=30.0,
        max_retries=0
    ) as client:
        response = await client.chat.completions.create(
            model=get_model(),
            messages=[
                {
                    "role": "system",
                    "content": instructions
                },
                *history
            ],
            response_format={"type": "json_object"},
            max_completion_tokens=2000
        )

    data = json.loads(
        response.choices[0].message.content
    )

    answer = data.get("answer")

    if not isinstance(answer, str) or not answer.strip():
        if isinstance(data.get("action"), dict):
            answer = ""
        else:
            raise RuntimeError("Invalid LLM answer")

    memories = []
    categories = {
        "profile", "preferences", "habits",
        "goals", "projects"
    }

    items = data.get("memories", [])

    if use_memory and isinstance(items, list):
        for item in items:
            if not isinstance(item, dict):
                continue

            key = item.get("key")
            content = item.get("content")
            category = item.get("category")

            if (
                isinstance(key, str)
                and re.fullmatch(r"[a-z0-9_]{1,80}", key)
                and isinstance(content, str)
                and 0 < len(content.strip()) <= 500
                and isinstance(category, str)
                and category in categories
            ):
                memories.append({
                    "key": key,
                    "content": content.strip(),
                    "category": category
                })

    action = data.get("action")

    if action is not None and not isinstance(action, dict):
        raise RuntimeError("Invalid action")

    return answer.strip(), memories, action
