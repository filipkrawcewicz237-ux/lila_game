from __future__ import annotations

from dataclasses import dataclass

from app.domain.board import (
    BOARD_SIZE,
    ENTRY_CELL,
    ENTRY_DICE,
    GOAL_CELL,
    STUCK_CELLS,
    Board,
)


@dataclass(frozen=True)
class MoveResult:
    dice: int
    cell_before: int
    cell_after: int
    entered_now: bool = False
    still_outside: bool = False
    won: bool = False
    stuck: bool = False
    stayed: bool = False
    arrow_from: int | None = None
    already_complete: bool = False


def resolve_move(entered: bool, current_cell: int, dice: int, board: Board) -> MoveResult:
    if not entered:
        if dice == ENTRY_DICE:
            return MoveResult(
                dice=dice,
                cell_before=0,
                cell_after=ENTRY_CELL,
                entered_now=True,
            )
        return MoveResult(
            dice=dice,
            cell_before=0,
            cell_after=0,
            still_outside=True,
            stayed=True,
        )

    if current_cell == GOAL_CELL:
        return MoveResult(
            dice=dice,
            cell_before=current_cell,
            cell_after=current_cell,
            won=True,
            already_complete=True,
            stayed=True,
        )

    if current_cell in STUCK_CELLS:
        needed = current_cell - GOAL_CELL
        if dice == needed:
            return MoveResult(
                dice=dice,
                cell_before=current_cell,
                cell_after=GOAL_CELL,
                won=True,
            )
        return MoveResult(
            dice=dice,
            cell_before=current_cell,
            cell_after=current_cell,
            stuck=True,
            stayed=True,
        )

    tentative = current_cell + dice
    if tentative > BOARD_SIZE:
        return MoveResult(
            dice=dice,
            cell_before=current_cell,
            cell_after=current_cell,
            stayed=True,
        )

    landed = tentative
    arrow_from: int | None = None
    cell = board.get(landed)
    if cell.arrow_to is not None:
        arrow_from = landed
        landed = cell.arrow_to

    return MoveResult(
        dice=dice,
        cell_before=current_cell,
        cell_after=landed,
        won=landed == GOAL_CELL,
        stuck=landed in STUCK_CELLS,
        arrow_from=arrow_from,
    )


def needed_dice_for_stuck(cell: int) -> int | None:
    if cell not in STUCK_CELLS:
        return None
    return cell - GOAL_CELL
