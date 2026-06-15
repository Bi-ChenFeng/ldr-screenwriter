#!/usr/bin/env python3
"""Extract likely roles and sample dialogue lines from a script.

This is a first-pass helper. Codex should still merge aliases, inspect
appearance notes, and reason about roles after reading the output.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path


INLINE_RE = re.compile(
    r"^\s*(?P<speaker>[\w .'\-\u4e00-\u9fff]{1,40})\s*(?:[:：\-—])\s*(?P<line>.+?)\s*$"
)


def clean_speaker(raw: str) -> str:
    speaker = re.sub(r"\s+", " ", raw.strip())
    speaker = speaker.strip("[]() ")
    return speaker


def looks_like_speaker_block(line: str) -> bool:
    stripped = line.strip()
    if not stripped or len(stripped) > 40:
        return False
    if any(ch in stripped for ch in ".?!。？！,，:："):
        return False
    if re.search(r"[\u4e00-\u9fff]", stripped):
        return 1 <= len(stripped) <= 12
    letters = re.sub(r"[^A-Za-z]", "", stripped)
    return bool(letters) and stripped.upper() == stripped


def extract(text: str, max_lines_per_role: int) -> dict:
    roles: dict[str, dict] = {}
    counts: defaultdict[str, int] = defaultdict(int)
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        match = INLINE_RE.match(line)
        if match:
            speaker = clean_speaker(match.group("speaker"))
            dialogue = match.group("line").strip()
            add_line(roles, counts, speaker, dialogue, max_lines_per_role)
            i += 1
            continue

        if looks_like_speaker_block(line):
            speaker = clean_speaker(line)
            dialogue_parts: list[str] = []
            j = i + 1
            while j < len(lines):
                nxt = lines[j].strip()
                if not nxt:
                    if dialogue_parts:
                        break
                    j += 1
                    continue
                if INLINE_RE.match(nxt) or looks_like_speaker_block(nxt):
                    break
                dialogue_parts.append(nxt)
                if len(" ".join(dialogue_parts)) > 240:
                    break
                j += 1
            if dialogue_parts:
                add_line(roles, counts, speaker, " ".join(dialogue_parts), max_lines_per_role)
                i = j
                continue
        i += 1

    role_items = []
    for speaker, data in sorted(roles.items(), key=lambda item: (-item[1]["line_count"], item[0])):
        role_items.append(
            {
                "role": speaker,
                "line_count": data["line_count"],
                "sample_lines": data["sample_lines"],
            }
        )
    return {"roles": role_items}


def add_line(
    roles: dict[str, dict],
    counts: defaultdict[str, int],
    speaker: str,
    dialogue: str,
    max_lines_per_role: int,
) -> None:
    if not speaker or not dialogue:
        return
    if speaker not in roles:
        roles[speaker] = {"line_count": 0, "sample_lines": []}
    roles[speaker]["line_count"] += 1
    counts[speaker] += 1
    if len(roles[speaker]["sample_lines"]) < max_lines_per_role:
        roles[speaker]["sample_lines"].append(dialogue)


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract likely speaker roles from a script.")
    parser.add_argument("script", help="Path to a UTF-8 script text file.")
    parser.add_argument("--max-lines-per-role", type=int, default=5)
    args = parser.parse_args()

    text = Path(args.script).read_text(encoding="utf-8")
    result = extract(text, max(1, args.max_lines_per_role))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
