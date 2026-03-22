from dataclasses import dataclass, field
from typing import Any


@dataclass
class MemoryEntry:
    tool: str
    input: str
    output: Any


class Memory:
    def __init__(self):
        self.entries: list[MemoryEntry] = []
        self.professor_pool: list[dict] = []

    def add(self, tool: str, input: str, output: Any):
        self.entries.append(MemoryEntry(tool=tool, input=input, output=output))
        if tool in ("scrape", "search_scholar") and isinstance(output, list):
            self.professor_pool.extend(output)

    def get_history_str(self) -> str:
        lines = []
        for e in self.entries:
            lines.append(f"Tool: {e.tool} | Input: {e.input} | Result: {str(e.output)[:200]}")
        return "\n".join(lines) if lines else "None"

    def get_professors(self) -> list[dict]:
        seen = set()
        unique = []
        for p in self.professor_pool:
            key = p.get("name", "") + p.get("email", "")
            if key not in seen:
                seen.add(key)
                unique.append(p)
        return unique

    def clear(self):
        self.entries = []
        self.professor_pool = []
