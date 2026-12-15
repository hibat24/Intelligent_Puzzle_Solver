"""9x9 Sudoku domain with validation, Backtracking, and MRV optimization."""

from dataclasses import dataclass, field
import random
from typing import Literal


SudokuGrid = list[list[int]]
SudokuStep = tuple[int, int, int, Literal["assign", "backtrack"]]


SUDOKU_PRESETS: dict[str, SudokuGrid] = {
    "Easy": [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ],
    "Medium": [
        [0, 0, 0, 2, 6, 0, 7, 0, 1],
        [6, 8, 0, 0, 7, 0, 0, 9, 0],
        [1, 9, 0, 0, 0, 4, 5, 0, 0],
        [8, 2, 0, 1, 0, 0, 0, 4, 0],
        [0, 0, 4, 6, 0, 2, 9, 0, 0],
        [0, 5, 0, 0, 0, 3, 0, 2, 8],
        [0, 0, 9, 3, 0, 0, 0, 7, 4],
        [0, 4, 0, 0, 5, 0, 0, 3, 6],
        [7, 0, 3, 0, 1, 8, 0, 0, 0],
    ],
    "Hard (Benchmark)": [
        [8, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 3, 6, 0, 0, 0, 0, 0],
        [0, 7, 0, 0, 9, 0, 2, 0, 0],
        [0, 5, 0, 0, 0, 7, 0, 0, 0],
        [0, 0, 0, 0, 4, 5, 7, 0, 0],
        [0, 0, 0, 1, 0, 0, 0, 3, 0],
        [0, 0, 1, 0, 0, 0, 0, 6, 8],
        [0, 0, 8, 5, 0, 0, 0, 1, 0],
        [0, 9, 0, 0, 0, 0, 4, 0, 0],
    ],
}


@dataclass
class SudokuResult:
    """Result returned by Sudoku Backtracking and Backtracking+MRV solvers."""

    solved: bool
    solution: SudokuGrid | None = None
    explored_nodes: int = 0
    generated_nodes: int = 0
    backtracks: int = 0
    steps: list[SudokuStep] = field(default_factory=list)
    error: str = ""


class SudokuGame:
    """Standard 9x9 Sudoku solver with constraint validation and MRV heuristic."""

    SIZE = 9
    BOX = 3

    @staticmethod
    def copy_grid(grid: SudokuGrid) -> SudokuGrid:
        """Return a deep copy of a 9x9 Sudoku grid."""
        return [row[:] for row in grid]

    @classmethod
    def is_valid_grid(cls, grid: SudokuGrid) -> tuple[bool, str]:
        """Validate dimensions (9x9), cell bounds (0..9), and row/col/3x3 uniqueness."""
        if len(grid) != cls.SIZE or any(len(row) != cls.SIZE for row in grid):
            return False, "Sudoku grid must be 9x9."

        for r in range(cls.SIZE):
            for c in range(cls.SIZE):
                val = grid[r][c]
                if not isinstance(val, int) or not (0 <= val <= 9):
                    return False, f"Invalid value {val!r} at row {r + 1}, col {c + 1}."

        # Rows & Columns
        for idx in range(cls.SIZE):
            row_vals = [v for v in grid[idx] if v != 0]
            if len(row_vals) != len(set(row_vals)):
                return False, f"Duplicate number found in row {idx + 1}."

            col_vals = [grid[r][idx] for r in range(cls.SIZE) if grid[r][idx] != 0]
            if len(col_vals) != len(set(col_vals)):
                return False, f"Duplicate number found in column {idx + 1}."

        # 3x3 Subgrids
        for br in range(0, cls.SIZE, cls.BOX):
            for bc in range(0, cls.SIZE, cls.BOX):
                box_vals = [
                    grid[r][c]
                    for r in range(br, br + cls.BOX)
                    for c in range(bc, bc + cls.BOX)
                    if grid[r][c] != 0
                ]
                if len(box_vals) != len(set(box_vals)):
                    return False, f"Duplicate number found in 3x3 subgrid ({br // 3 + 1}, {bc // 3 + 1})."

        return True, "Valid Sudoku grid."

    @classmethod
    def is_valid_move(cls, grid: SudokuGrid, row: int, col: int, num: int) -> bool:
        """Check whether placing num at (row, col) preserves Sudoku constraints."""
        if any(grid[row][c] == num for c in range(cls.SIZE)):
            return False
        if any(grid[r][col] == num for r in range(cls.SIZE)):
            return False

        box_row = (row // cls.BOX) * cls.BOX
        box_col = (col // cls.BOX) * cls.BOX
        for r in range(box_row, box_row + cls.BOX):
            for c in range(box_col, box_col + cls.BOX):
                if grid[r][c] == num:
                    return False
        return True

    @classmethod
    def get_candidates(cls, grid: SudokuGrid, row: int, col: int) -> list[int]:
        """Return all valid digits (1..9) that can legally be placed at (row, col)."""
        used = set(grid[row])
        used.update(grid[r][col] for r in range(cls.SIZE))
        box_row = (row // cls.BOX) * cls.BOX
        box_col = (col // cls.BOX) * cls.BOX
        for r in range(box_row, box_row + cls.BOX):
            for c in range(box_col, box_col + cls.BOX):
                used.add(grid[r][c])
        return [d for d in range(1, 10) if d not in used]

    @classmethod
    def generate_random_puzzle(
        cls,
        difficulty: Literal["easy", "medium", "hard"] = "medium",
        seed: int | None = None,
    ) -> SudokuGrid:
        """Generate a valid solvable 9x9 Sudoku puzzle using Latin band permutations."""
        rng = random.Random(seed)
        base = 3
        side = base * base

        def pattern(r: int, c: int) -> int:
            return (base * (r % base) + r // base + c) % side

        def shuffled(seq: list[int]) -> list[int]:
            return rng.sample(seq, len(seq))

        r_base = range(base)
        rows = [g * base + r for g in shuffled(list(r_base)) for r in shuffled(list(r_base))]
        cols = [g * base + c for g in shuffled(list(r_base)) for c in shuffled(list(r_base))]
        nums = shuffled(list(range(1, side + 1)))

        board = [[nums[pattern(r, c)] for c in cols] for r in rows]

        remove_counts = {"easy": 40, "medium": 50, "hard": 57}
        empties = remove_counts.get(difficulty, 50)
        positions = [(r, c) for r in range(side) for c in range(side)]
        for r, c in rng.sample(positions, empties):
            board[r][c] = 0

        return board

    @classmethod
    def solve(
        cls,
        grid: SudokuGrid,
        use_mrv: bool = False,
        record_steps: bool = True,
        max_recorded_steps: int = 5000,
    ) -> SudokuResult:
        """Solve a 9x9 Sudoku using plain Backtracking or Backtracking with MRV."""
        valid, message = cls.is_valid_grid(grid)
        if not valid:
            return SudokuResult(solved=False, error=message)

        board = cls.copy_grid(grid)
        steps: list[SudokuStep] = []
        stats = {"explored": 0, "generated": 0, "backtracks": 0}

        def find_next_cell() -> tuple[int, int, list[int]] | None:
            if not use_mrv:
                for r in range(cls.SIZE):
                    for c in range(cls.SIZE):
                        if board[r][c] == 0:
                            candidates = cls.get_candidates(board, r, c)
                            stats["generated"] += len(candidates)
                            return r, c, candidates
                return None

            best_cell: tuple[int, int, list[int]] | None = None
            best_len = 10
            for r in range(cls.SIZE):
                for c in range(cls.SIZE):
                    if board[r][c] == 0:
                        candidates = cls.get_candidates(board, r, c)
                        stats["generated"] += len(candidates)
                        if len(candidates) < best_len:
                            best_len = len(candidates)
                            best_cell = (r, c, candidates)
                            if best_len <= 1:
                                return best_cell
            return best_cell

        def backtrack() -> bool:
            stats["explored"] += 1
            selection = find_next_cell()
            if selection is None:
                return True

            row, col, candidates = selection
            if not candidates:
                return False

            for value in candidates:
                board[row][col] = value
                if record_steps and len(steps) < max_recorded_steps:
                    steps.append((row, col, value, "assign"))

                if backtrack():
                    return True

                board[row][col] = 0
                stats["backtracks"] += 1
                if record_steps and len(steps) < max_recorded_steps:
                    steps.append((row, col, 0, "backtrack"))

            return False

        solved = backtrack()
        if not solved:
            return SudokuResult(
                solved=False,
                explored_nodes=stats["explored"],
                generated_nodes=stats["generated"],
                backtracks=stats["backtracks"],
                steps=steps,
                error="No valid solution exists for this Sudoku grid.",
            )

        return SudokuResult(
            solved=True,
            solution=board,
            explored_nodes=stats["explored"],
            generated_nodes=stats["generated"],
            backtracks=stats["backtracks"],
            steps=steps,
        )
