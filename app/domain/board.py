from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

BOARD_PATH = Path(__file__).resolve().parents[2] / "data" / "board_data.json"
GOAL_CELL = 68
ENTRY_CELL = 1
ENTRY_DICE = 6
BOARD_SIZE = 72
STUCK_CELLS = frozenset({69, 70, 71, 72})
LEVELS = 8
CELLS_PER_LEVEL = 9


@dataclass(frozen=True)
class Cell:
    id: int
    level: int
    title: str
    short_meaning: str
    reflection_question: str
    arrow_to: int | None


class Board:
    def __init__(self, cells: dict[int, Cell]) -> None:
        if len(cells) != BOARD_SIZE:
            raise ValueError(f"Board must have {BOARD_SIZE} cells, got {len(cells)}")
        self._cells = cells

    @classmethod
    def load(cls, path: Path | str | None = None) -> Board:
        file_path = Path(path) if path else BOARD_PATH
        raw = json.loads(file_path.read_text(encoding="utf-8"))
        cells: dict[int, Cell] = {}
        for item in raw:
            cells[int(item["id"])] = Cell(
                id=int(item["id"]),
                level=int(item["level"]),
                title=str(item["title"]),
                short_meaning=str(item["short_meaning"]),
                reflection_question=str(item["reflection_question"]),
                arrow_to=item.get("arrow_to"),
            )
        return cls(cells)

    def get(self, cell_id: int) -> Cell:
        return self._cells[cell_id]

    def level_range(self, level: int) -> tuple[int, int]:
        start = (level - 1) * CELLS_PER_LEVEL + 1
        return start, start + CELLS_PER_LEVEL - 1
