"""Integration tests for evaluation metrics, CodeCarbon wrapper, benchmarks, and Streamlit app."""

from pathlib import Path
from streamlit.testing.v1 import AppTest

from evaluation.benchmark import run_controlled_benchmarks
from evaluation.energy import measure_with_energy
from games.puzzle import SlidingPuzzle


APP_PATH = Path(__file__).resolve().parent.parent / "app.py"


def test_measure_with_energy_returns_metrics_and_estimate():
    puzzle = SlidingPuzzle(size=3)
    state = puzzle.generate_random_state(shuffle_moves=8, seed=3)
    res, metrics, energy = measure_with_energy(
        lambda: puzzle.solve(state, algorithm="A*", heuristic="Manhattan")
    )
    assert res.found is True
    assert metrics.elapsed_seconds > 0.0
    assert metrics.peak_memory_kb > 0.0
    assert "CodeCarbon" in energy.estimation_method or "unavailable" in energy.estimation_method.lower()


def test_controlled_benchmark_produces_all_comparisons():
    df = run_controlled_benchmarks(include_15_puzzle=True, seed=42)
    assert not df.empty
    comparisons = set(df["Comparison"].unique())
    assert "8-Puzzle (12-step instance)" in comparisons
    assert "15-Puzzle (14-step instance)" in comparisons
    assert "Maze (21x21 with loops)" in comparisons
    assert "Sudoku (Hard (Benchmark))" in comparisons


def test_streamlit_app_renders_all_pages_without_exception():
    at = AppTest.from_file(str(APP_PATH)).run(timeout=30)
    assert not at.exception, at.exception
    for page_name in [
        "8 Puzzle (3×3)",
        "15 Puzzle (4×4)",
        "Sudoku Solver (9×9)",
        "Dynamic Maze Solver",
        "Performance & Energy Dashboard",
    ]:
        at.sidebar.radio[0].set_value(page_name).run(timeout=30)
        assert not at.exception, f"Exception on page {page_name}: {at.exception}"

    # Verify solving an 8-puzzle via the Streamlit UI button
    at.sidebar.radio[0].set_value("8 Puzzle (3×3)").run(timeout=30)
    solve_btn = next(b for b in at.button if "Solve Puzzle" in b.label)
    solve_btn.click().run(timeout=30)
    assert not at.exception, at.exception
    assert len(at.success) >= 1
