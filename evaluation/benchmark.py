"""Controlled experimental benchmark runner across all puzzle domains and algorithms."""

import pandas as pd

from evaluation.energy import measure_with_energy
from games.maze import MazeGame
from games.puzzle import SlidingPuzzle
from games.sudoku import SUDOKU_PRESETS, SudokuGame


def run_controlled_benchmarks(
    country_iso_code: str = "FRA",
    include_15_puzzle: bool = True,
    seed: int = 42,
) -> pd.DataFrame:
    """Run fair, reproducible experiments using identical initial states per game."""
    rows: list[dict] = []

    def append_search_row(
        game_name: str,
        experiment_group: str,
        algorithm_label: str,
        heuristic_label: str,
        solver_call,
    ) -> None:
        result, metrics, energy = measure_with_energy(
            solver_call,
            country_iso_code=country_iso_code,
        )
        rows.append(
            {
                "Game": game_name,
                "Comparison": experiment_group,
                "Algorithm": algorithm_label,
                "Heuristic": heuristic_label,
                "Solved": bool(result.found),
                "Status": result.terminated_reason,
                "Solution Cost / Steps": int(result.cost) if result.found else None,
                "Explored Nodes": int(result.explored_nodes),
                "Generated Nodes": int(result.generated_nodes),
                "Max Frontier": int(result.max_frontier_size),
                "Time (ms)": round(metrics.elapsed_seconds * 1000.0, 3),
                "Peak Memory (KB)": round(metrics.peak_memory_kb, 2),
                "CPU (%)": round(metrics.cpu_percent, 1),
                "Est. Energy (mWh)": round(energy.estimated_energy_kwh * 1_000_000.0, 6),
                "Est. CO2 (mg)": round(energy.estimated_emissions_g * 1000.0, 6),
                "Estimation Method": energy.estimation_method,
            }
        )

    # 1. 8-Puzzle: identical 12-move solvable configuration
    puzzle8 = SlidingPuzzle(size=3)
    state8 = puzzle8.generate_random_state(shuffle_moves=12, seed=seed)
    for algo, heur in [
        ("BFS", "None"),
        ("DFS", "None"),
        ("A*", "Manhattan"),
        ("A*", "Euclidean"),
    ]:
        append_search_row(
            game_name="8 Puzzle (3x3)",
            experiment_group="8-Puzzle (12-step instance)",
            algorithm_label=f"{algo} ({heur})" if algo == "A*" else algo,
            heuristic_label=heur,
            solver_call=lambda a=algo, h=heur: puzzle8.solve(
                state8, algorithm=a, heuristic=h, max_depth=35
            ),
        )

    # 2. 15-Puzzle: identical 14-move solvable configuration (with memory/node limits)
    if include_15_puzzle:
        puzzle15 = SlidingPuzzle(size=4)
        state15 = puzzle15.generate_random_state(shuffle_moves=14, seed=seed)
        for algo, heur in [
            ("BFS", "None"),
            ("DFS", "None"),
            ("A*", "Manhattan"),
            ("A*", "Euclidean"),
        ]:
            append_search_row(
                game_name="15 Puzzle (4x4)",
                experiment_group="15-Puzzle (14-step instance)",
                algorithm_label=f"{algo} ({heur})" if algo == "A*" else algo,
                heuristic_label=heur,
                solver_call=lambda a=algo, h=heur: puzzle15.solve(
                    state15,
                    algorithm=a,
                    heuristic=h,
                    max_nodes=80_000,
                    max_time=5.0,
                    max_depth=30,
                ),
            )

    # 3. Dynamic Maze: identical 21x21 maze with loops
    maze = MazeGame.generate_maze(rows=21, cols=21, extra_openings=0.18, seed=seed)
    for algo, heur in [
        ("BFS", "None"),
        ("DFS", "None"),
        ("A*", "Manhattan"),
        ("A*", "Euclidean"),
    ]:
        append_search_row(
            game_name="Dynamic Maze (21x21)",
            experiment_group="Maze (21x21 with loops)",
            algorithm_label=f"{algo} ({heur})" if algo == "A*" else algo,
            heuristic_label=heur,
            solver_call=lambda a=algo, h=heur: maze.solve(algorithm=a, heuristic=h),
        )

    # 4. Sudoku: Backtracking vs Backtracking + MRV on identical Hard grid
    for preset_name in ("Medium", "Hard (Benchmark)"):
        grid = SUDOKU_PRESETS[preset_name]
        for use_mrv, label in [(False, "Backtracking"), (True, "Backtracking + MRV")]:
            res, metrics, energy = measure_with_energy(
                lambda m=use_mrv, g=grid: SudokuGame.solve(
                    g, use_mrv=m, record_steps=False
                ),
                country_iso_code=country_iso_code,
            )
            rows.append(
                {
                    "Game": f"Sudoku ({preset_name})",
                    "Comparison": f"Sudoku ({preset_name})",
                    "Algorithm": label,
                    "Heuristic": "MRV" if use_mrv else "None",
                    "Solved": bool(res.solved),
                    "Status": "goal_reached" if res.solved else "no_solution",
                    "Solution Cost / Steps": int(res.backtracks),
                    "Explored Nodes": int(res.explored_nodes),
                    "Generated Nodes": int(res.generated_nodes),
                    "Max Frontier": 81,
                    "Time (ms)": round(metrics.elapsed_seconds * 1000.0, 3),
                    "Peak Memory (KB)": round(metrics.peak_memory_kb, 2),
                    "CPU (%)": round(metrics.cpu_percent, 1),
                    "Est. Energy (mWh)": round(energy.estimated_energy_kwh * 1_000_000.0, 6),
                    "Est. CO2 (mg)": round(energy.estimated_emissions_g * 1000.0, 6),
                    "Estimation Method": energy.estimation_method,
                }
            )

    return pd.DataFrame(rows)
