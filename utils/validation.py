"""Input validation and parsing helpers for Puzzle, Sudoku, and Maze configurations."""

import re

from games.maze import Coord
from games.puzzle import PuzzleState, SlidingPuzzle
from games.sudoku import SudokuGame, SudokuGrid


def parse_puzzle_input(raw_text: str, size: int) -> tuple[PuzzleState | None, str]:
    """Parse user-entered integers into a validated 8-Puzzle or 15-Puzzle state."""
    tokens = [tok for tok in re.split(r"[\s,;]+", raw_text.strip()) if tok]
    expected_len = size * size
    if len(tokens) != expected_len:
        return None, f"Please enter exactly {expected_len} integers (got {len(tokens)})."

    try:
        values = tuple(int(tok) for tok in tokens)
    except ValueError:
        return None, "All tile entries must be valid integers."

    puzzle = SlidingPuzzle(size=size)
    valid, msg = puzzle.validate_state(values)
    if not valid:
        return None, msg

    return values, "Valid puzzle configuration."


def parse_sudoku_input(raw_text: str) -> tuple[SudokuGrid | None, str]:
    """Parse an 81-character or 9-line Sudoku string (0 or . for blanks) into a 9x9 grid."""
    cleaned = raw_text.strip()
    if not cleaned:
        return None, "Sudoku input cannot be empty."

    lines = [line.strip() for line in cleaned.splitlines() if line.strip()]
    grid: SudokuGrid = []

    if len(lines) == 1 and len(lines[0].replace(" ", "")) == 81:
        compact = lines[0].replace(" ", "").replace(".", "0")
        if not compact.isdigit():
            return None, "Compact 81-character Sudoku must contain only digits 0-9 or '.'."
        digits = [int(ch) for ch in compact]
        grid = [digits[r * 9 : (r + 1) * 9] for r in range(9)]
    elif len(lines) == 9:
        for row_idx, line in enumerate(lines):
            line_norm = line.replace(".", "0")
            parts = [p for p in re.split(r"[\s,|]+", line_norm) if p]
            if len(parts) == 1 and len(parts[0]) == 9 and parts[0].isdigit():
                row = [int(ch) for ch in parts[0]]
            elif len(parts) == 9:
                try:
                    row = [int(p) for p in parts]
                except ValueError:
                    return None, f"Row {row_idx + 1} contains non-integer values."
            else:
                return None, f"Row {row_idx + 1} must have 9 values (got {len(parts)})."
            grid.append(row)
    else:
        return None, "Provide either 9 rows of 9 digits or a single 81-character string."

    valid, msg = SudokuGame.is_valid_grid(grid)
    if not valid:
        return None, msg

    return grid, "Valid Sudoku grid."


def validate_maze_coords(
    rows: int,
    cols: int,
    start: Coord,
    goal: Coord,
) -> tuple[bool, str]:
    """Validate maze start and goal coordinates against grid dimensions."""
    sr, sc = start
    gr, gc = goal
    if not (0 <= sr < rows and 0 <= sc < cols):
        return False, f"Start {start} is outside maze bounds ({rows}x{cols})."
    if not (0 <= gr < rows and 0 <= gc < cols):
        return False, f"Goal {goal} is outside maze bounds ({rows}x{cols})."
    if start == goal:
        return False, "Start and Goal coordinates must be different."
    return True, "Valid maze coordinates."
