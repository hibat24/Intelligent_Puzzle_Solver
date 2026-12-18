
"""Unit tests for Sudoku validation and Backtracking."""

from games.sudoku import SUDOKU_PRESETS, SudokuGame
from utils.validation import parse_sudoku_input


def test_sudoku_validation_detects_duplicates():
    grid = SudokuGame.copy_grid(SUDOKU_PRESETS["Easy"])

    valid, _ = SudokuGame.is_valid_grid(grid)
    assert valid is True

    grid[0][2] = 5

    valid_bad, msg = SudokuGame.is_valid_grid(grid)

    assert valid_bad is False
    assert "Duplicate" in msg


def test_sudoku_backtracking_solves_correctly():
    grid = SUDOKU_PRESETS["Medium"]

    result = SudokuGame.solve(
        grid,
        record_steps=True,
    )

    assert result.solved is True
    assert result.solution is not None

    # Check that no empty cells remain
    assert all(
        cell != 0
        for row in result.solution
        for cell in row
    )

    # Validate the final solution
    valid, _ = SudokuGame.is_valid_grid(result.solution)
    assert valid is True

    # Check that solving steps were recorded
    assert len(result.steps) > 0


def test_sudoku_detects_unsolvable_grid():
    unsolvable = [
        [1, 2, 0, 4, 5, 6, 7, 8, 9],
        [0, 0, 3, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
    ]

    result = SudokuGame.solve(
        unsolvable,
        record_steps=False,
    )

    assert result.solved is False
    assert "No valid solution" in result.error


def test_sudoku_random_generator_and_parser():
    generated = SudokuGame.generate_random_puzzle(
        difficulty="easy",
        seed=123,
    )

    result = SudokuGame.solve(
        generated,
        record_steps=False,
    )

    assert result.solved is True

    text = "\n".join(
        " ".join(str(value) for value in row)
        for row in generated
    )

    parsed, _ = parse_sudoku_input(text)

    assert parsed == generated
