from __future__ import annotations

from app.domain.board import Board, Cell
from app.domain.game import MoveResult
from app.llm.base import CellData, RollRecord


def classify_event(cell_before: int, dice: int, cell_after: int) -> str:
    if cell_before == 0:
        return "entry" if cell_after else "none"
    if cell_after == cell_before:
        return "stay"
    if cell_before >= 69 and cell_after == 68:
        return "stuck"
    expected = cell_before + dice
    if cell_after == expected:
        return "none"
    if cell_after > expected:
        return "arrow"
    return "trap"


def cell_to_data(cell: Cell) -> CellData:
    return CellData(
        id=cell.id,
        level=cell.level,
        title=cell.title,
        short_meaning=cell.short_meaning,
    )


def history_to_records(
    board: Board,
    rows: list[tuple[int, int, int]],
) -> list[RollRecord]:
    records: list[RollRecord] = []
    for cell_before, dice_value, cell_after in rows:
        if cell_after <= 0:
            continue
        cell = board.get(cell_after)
        records.append(
            RollRecord(
                cell=cell.id,
                title=cell.title,
                dice_value=dice_value,
                event=classify_event(cell_before, dice_value, cell_after),
            )
        )
    return records


def should_interpret(result: MoveResult) -> bool:
    if result.still_outside or result.already_complete:
        return False
    return result.cell_after > 0
