"""Unit tests for 9x9 Sudoku validation, Backtracking, and MRV optimization."""

from games.sudoku import SUDOKU_PRESETS, SudokuGame
from utils.validation import parse_sudoku_input


def test_sudoku_validation_detects_duplicates():
    grid = SudokuGame.copy_grid(SUDOKU_PRESETS["Easy"])
    valid, _ = SudokuGame.is_valid_grid(grid)
    assert valid is True

    # Introduce row/box duplicate
    grid[0][2] = 5
    valid_bad, msg = SudokuGame.is_valid_grid(grid)
    assert valid_bad is False
    assert "Duplicate" in msg


def test_sudoku_backtracking_and_mrv_solve_correctly():
    grid = SUDOKU_PRESETS["Medium"]
    res_plain = SudokuGame.solve(grid, use_mrv=False, record_steps=True)
    res_mrv = SudokuGame.solve(grid, use_mrv=True, record_steps=True)

    assert res_plain.solved is True and res_plain.solution is not None
    assert res_mrv.solved is True and res_mrv.solution is not None
    assert res_plain.solution == res_mrv.solution

    # Verify solution has no zeros and passes full constraint validation
    assert all(cell != 0 for row in res_mrv.solution for cell in row)
    valid_sol, _ = SudokuGame.is_valid_grid(res_mrv.solution)
    assert valid_sol is True

    # MRV should explore significantly fewer recursive nodes than naive Backtracking on Hard
    hard = SUDOKU_PRESETS["Hard (Benchmark)"]
    hard_plain = SudokuGame.solve(hard, use_mrv=False, record_steps=False)
    hard_mrv = SudokuGame.solve(hard, use_mrv=True, record_steps=False)
    assert hard_plain.solved and hard_mrv.solved
    assert hard_mrv.explored_nodes < hard_plain.explored_nodes


def test_sudoku_detects_unsolvable_grid():
    # Valid placement rules initially, but cell (0, 2) has zero valid candidates (1..9 used)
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
    res = SudokuGame.solve(unsolvable, use_mrv=True, record_steps=False)
    assert res.solved is False
    assert "No valid solution" in res.error


def test_sudoku_random_generator_and_parser():
    generated = SudokuGame.generate_random_puzzle(difficulty="easy", seed=123)
    res = SudokuGame.solve(generated, use_mrv=True, record_steps=False)
    assert res.solved is True

    text = "\n".join(" ".join(str(v) for v in row) for row in generated)
    parsed, _ = parse_sudoku_input(text)
    assert parsed == generated
