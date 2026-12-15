"""Main Streamlit application for Intelligent Puzzle Solver."""

import time

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from algorithms.heuristics import HEURISTIC_NOTES
from evaluation.benchmark import run_controlled_benchmarks
from evaluation.energy import measure_with_energy
from games.maze import MazeGame
from games.puzzle import SlidingPuzzle
from games.sudoku import SUDOKU_PRESETS, SudokuGame
from ui.components import (
    render_benchmark_charts,
    render_maze_figure,
    render_metrics_summary,
    render_puzzle_board,
    render_sudoku_board,
)
from ui.styles import inject_custom_css
from utils.helpers import format_puzzle_text
from utils.validation import parse_puzzle_input, parse_sudoku_input


st.set_page_config(
    page_title="Intelligent Puzzle Solver",
    page_icon="🧠",
    layout="wide",
)
inject_custom_css()


def render_header() -> None:
    """Render the top banner shared across pages."""
    st.markdown(
        """
        <div class="main-header">
            <h1>🧠 Intelligent Puzzle Solver</h1>
            <p>AI-Based Logical Games Resolution System — State-Space Search, Heuristics & Computational Sustainability</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_overview_page() -> None:
    """Render the Project Overview, Architecture, and AI Theory page."""
    st.header("Project Overview & Search Algorithm Theory")
    st.write(
        "This system solves four classic logical domains (**8 Puzzle**, **15 Puzzle**, "
        "**9×9 Sudoku**, and **Dynamic Maze**) using search algorithms implemented from scratch "
        "in Python, while profiling execution time, memory allocation, CPU usage, and estimated "
        "energy consumption."
    )

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Uninformed Search Strategies")
        st.markdown(
            """
            * **Breadth-First Search (BFS):** Uses a FIFO queue (`collections.deque`) to expand states
              level by level. Guaranteed to find the **shortest (optimal)** path when all actions have
              equal unit cost, at the expense of $O(b^d)$ memory.
            * **Depth-First Search (DFS):** Uses a LIFO stack to explore one branch deeply before
              backtracking. Uses $O(b \\cdot m)$ memory along the active path, **does not guarantee
              optimality**, and requires cycle detection plus depth/node limits on large puzzle spaces.
            """
        )

    with col2:
        st.subheader("Informed Search (A*) & Heuristics")
        st.latex(r"F(n) = G(n) + H(n)")
        st.markdown(
            """
            * **$G(n)$:** Exact cost from the initial state to node $n$.
            * **$H(n)$:** Heuristic estimate from node $n$ to the goal.
            * **Admissibility & Consistency:** If $H(n) \\le h^*(n)$ (never overestimates) and
              satisfies $H(n) \\le c(n, n') + H(n')$, A\\* is guaranteed optimal.
            """
        )

    st.subheader("Manhattan vs. Euclidean Distance Comparison")
    h_rows = []
    for name, info in HEURISTIC_NOTES.items():
        h_rows.append(
            {
                "Heuristic": name,
                "Admissible (4-dir / Sliding)": info["admissible"],
                "Consistent": info["consistent"],
                "Search Impact": info["comparison"],
            }
        )
    st.dataframe(pd.DataFrame(h_rows), width="stretch", hide_index=True)

    st.subheader("Modular System Architecture")
    st.markdown(
        """
        * `algorithms/` — Pure Python `bfs.py`, `dfs.py`, `astar.py`, `heuristics.py`, and shared `base.py`
        * `games/` — `puzzle.py` (8 & 15 Puzzle), `sudoku.py` (Backtracking & MRV), `maze.py` (Dynamic Maze)
        * `evaluation/` — `metrics.py` (`perf_counter`, `tracemalloc`, `psutil`), `energy.py` (`CodeCarbon`), `benchmark.py`
        * `utils/` — `validation.py` and `helpers.py`
        * `ui/` & `app.py` — Custom CSS, interactive visualizers, and Performance Dashboard
        """
    )


def render_sliding_puzzle_page(size: int, country_iso: str) -> None:
    """Render the interactive 8-Puzzle (size=3) or 15-Puzzle (size=4) page."""
    title = "8 Puzzle (3×3)" if size == 3 else "15 Puzzle (4×4)"
    st.header(f"🧩 {title} Solver")

    puzzle = SlidingPuzzle(size=size)
    prefix = f"puzzle_{size}"
    default_shuffles = 10 if size == 3 else 12

    if f"{prefix}_state" not in st.session_state:
        st.session_state[f"{prefix}_state"] = puzzle.generate_random_state(
            shuffle_moves=default_shuffles, seed=42
        )
    if f"{prefix}_text" not in st.session_state:
        st.session_state[f"{prefix}_text"] = format_puzzle_text(
            st.session_state[f"{prefix}_state"], size
        )

    left, right = st.columns([1.05, 1.2])

    with left:
        st.subheader("1. Initial Configuration")
        if size == 3:
            shuffle_depth = st.slider("Random scramble steps (8-Puzzle)", 4, 30, 12, key=f"{prefix}_shuf")
        else:
            shuffle_depth = st.slider(
                "Random scramble steps (15-Puzzle, keeps memory safe)",
                4,
                25,
                12,
                key=f"{prefix}_shuf",
            )

        btn_c1, btn_c2, btn_c3 = st.columns(3)
        if btn_c1.button("🎲 Random Solvable", key=f"{prefix}_rand"):
            new_state = puzzle.generate_random_state(shuffle_moves=shuffle_depth)
            st.session_state[f"{prefix}_state"] = new_state
            st.session_state[f"{prefix}_text"] = format_puzzle_text(new_state, size)
            st.session_state.pop(f"{prefix}_run", None)

        if btn_c2.button("🔄 Reset to Goal", key=f"{prefix}_reset"):
            st.session_state[f"{prefix}_state"] = puzzle.goal_state
            st.session_state[f"{prefix}_text"] = format_puzzle_text(puzzle.goal_state, size)
            st.session_state.pop(f"{prefix}_run", None)

        if size == 3 and btn_c3.button("⚠️ Unsolvable Sample", key=f"{prefix}_unsolv"):
            unsolvable_state = (1, 2, 3, 4, 5, 6, 8, 7, 0)
            st.session_state[f"{prefix}_state"] = unsolvable_state
            st.session_state[f"{prefix}_text"] = format_puzzle_text(unsolvable_state, size)
            st.session_state.pop(f"{prefix}_run", None)
        elif size == 4 and btn_c3.button("⚠️ Unsolvable Sample", key=f"{prefix}_unsolv"):
            unsolvable_state = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 14, 0)
            st.session_state[f"{prefix}_state"] = unsolvable_state
            st.session_state[f"{prefix}_text"] = format_puzzle_text(unsolvable_state, size)
            st.session_state.pop(f"{prefix}_run", None)

        raw_text = st.text_area(
            "Enter tiles (0 represents the empty space):",
            key=f"{prefix}_text",
            height=115 if size == 3 else 135,
        )

        parsed_state, parse_msg = parse_puzzle_input(raw_text, size)
        if parsed_state is None:
            st.error(parse_msg)
            return

        st.session_state[f"{prefix}_state"] = parsed_state
        solvable = puzzle.is_solvable(parsed_state)
        inversions = puzzle.count_inversions(parsed_state)
        if solvable:
            st.success(f"Solvable configuration (inversions: {inversions}).")
        else:
            st.error(f"Unsolvable configuration detected (inversions: {inversions}).")

        st.subheader("2. Algorithm & Guardrails")
        alg_c1, alg_c2 = st.columns(2)
        algorithm = alg_c1.selectbox("Search Algorithm", ["A*", "BFS", "DFS"], key=f"{prefix}_algo")
        heuristic = alg_c2.selectbox(
            "Heuristic",
            ["Manhattan", "Euclidean"],
            disabled=(algorithm != "A*"),
            key=f"{prefix}_heur",
        )

        lim_c1, lim_c2 = st.columns(2)
        default_max_nodes = 150_000 if size == 3 else 100_000
        max_nodes = lim_c1.number_input(
            "Max Explored Nodes",
            min_value=1_000,
            max_value=500_000,
            value=default_max_nodes,
            step=10_000,
            key=f"{prefix}_maxnodes",
        )
        max_depth = lim_c2.number_input(
            "DFS Max Depth",
            min_value=10,
            max_value=100,
            value=45 if size == 3 else 35,
            step=5,
            disabled=(algorithm != "DFS"),
            key=f"{prefix}_maxdepth",
        )

        if st.button("🚀 Solve Puzzle", type="primary", key=f"{prefix}_solve"):
            res, metrics, energy = measure_with_energy(
                lambda: puzzle.solve(
                    initial_state=parsed_state,
                    algorithm=algorithm,
                    heuristic=heuristic,
                    max_nodes=int(max_nodes),
                    max_time=8.0,
                    max_depth=int(max_depth),
                ),
                country_iso_code=country_iso,
            )
            st.session_state[f"{prefix}_run"] = (res, metrics, energy)

    with right:
        st.subheader("3. Board & Step-by-Step Visualization")
        run_data = st.session_state.get(f"{prefix}_run")

        if run_data is None:
            render_puzzle_board(parsed_state, puzzle.goal_state, size)
            st.info("Configure the initial board and click **Solve Puzzle** to visualize the solution.")
            return

        res, metrics, energy = run_data
        if res.found:
            st.success(
                f"Solution found in **{len(res.actions)} moves**! "
                f"Actions: `{' → '.join(res.actions) if res.actions else 'Already at goal'}`"
            )
            step_idx = 0
            if len(res.path) > 1:
                step_idx = st.slider(
                    "Step through solution:",
                    0,
                    len(res.path) - 1,
                    0,
                    key=f"{prefix}_step_slider",
                )
            board_slot = st.empty()
            with board_slot.container():
                render_puzzle_board(res.path[step_idx], puzzle.goal_state, size)
                if step_idx > 0:
                    st.caption(f"Step {step_idx}/{len(res.actions)}: Move blank **{res.actions[step_idx - 1]}**")

            if len(res.path) > 1 and st.button("▶️ Animate Solution", key=f"{prefix}_anim"):
                for idx, state_step in enumerate(res.path):
                    with board_slot.container():
                        render_puzzle_board(state_step, puzzle.goal_state, size)
                        move_label = "Initial State" if idx == 0 else f"Step {idx}/{len(res.actions)}: {res.actions[idx - 1]}"
                        st.caption(move_label)
                    time.sleep(0.28)
        else:
            render_puzzle_board(parsed_state, puzzle.goal_state, size)
            st.warning(f"Solver did not reach goal (`status: {res.terminated_reason}`).")

    if f"{prefix}_run" in st.session_state:
        res, metrics, energy = st.session_state[f"{prefix}_run"]
        st.divider()
        render_metrics_summary(
            metrics=metrics,
            energy=energy,
            explored_nodes=res.explored_nodes,
            generated_nodes=res.generated_nodes,
            solution_steps=len(res.actions) if res.found else None,
        )


def render_sudoku_page(country_iso: str) -> None:
    """Render the interactive 9x9 Sudoku Solver page."""
    st.header("🔢 9×9 Sudoku Solver (Backtracking vs. MRV)")

    if "sudoku_grid" not in st.session_state:
        st.session_state["sudoku_grid"] = SudokuGame.copy_grid(SUDOKU_PRESETS["Medium"])
    if "sudoku_text" not in st.session_state:
        st.session_state["sudoku_text"] = "\n".join(
            " ".join(str(v) for v in row) for row in st.session_state["sudoku_grid"]
        )

    left, right = st.columns([1.05, 1.2])

    with left:
        st.subheader("1. Configure Sudoku Grid")
        preset_choice = st.selectbox("Preset / Difficulty", list(SUDOKU_PRESETS.keys()))
        b1, b2, b3 = st.columns(3)
        if b1.button("📥 Load Preset"):
            loaded = SudokuGame.copy_grid(SUDOKU_PRESETS[preset_choice])
            st.session_state["sudoku_grid"] = loaded
            st.session_state["sudoku_text"] = "\n".join(
                " ".join(str(v) for v in row) for row in loaded
            )
            st.session_state.pop("sudoku_run", None)

        if b2.button("🎲 Generate Random"):
            diff = "easy" if "Easy" in preset_choice else ("hard" if "Hard" in preset_choice else "medium")
            generated = SudokuGame.generate_random_puzzle(difficulty=diff)
            st.session_state["sudoku_grid"] = generated
            st.session_state["sudoku_text"] = "\n".join(
                " ".join(str(v) for v in row) for row in generated
            )
            st.session_state.pop("sudoku_run", None)

        if b3.button("🔄 Reset Empty"):
            empty = [[0 for _ in range(9)] for _ in range(9)]
            st.session_state["sudoku_grid"] = empty
            st.session_state["sudoku_text"] = "\n".join(" ".join("0" for _ in range(9)) for _ in range(9))
            st.session_state.pop("sudoku_run", None)

        raw_sudoku = st.text_area(
            "Edit grid (9 rows of 9 digits, 0 = blank):",
            key="sudoku_text",
            height=230,
        )

        parsed_grid, msg = parse_sudoku_input(raw_sudoku)
        if parsed_grid is None:
            st.error(msg)
            return

        st.session_state["sudoku_grid"] = parsed_grid
        st.success(msg)

        solver_mode = st.radio(
            "Select Solver Strategy:",
            ["Backtracking + MRV (Optimized)", "Standard Backtracking"],
            horizontal=True,
        )
        use_mrv = "MRV" in solver_mode

        if st.button("🚀 Solve Sudoku", type="primary"):
            res, metrics, energy = measure_with_energy(
                lambda: SudokuGame.solve(parsed_grid, use_mrv=use_mrv, record_steps=True),
                country_iso_code=country_iso,
            )
            st.session_state["sudoku_run"] = (res, metrics, energy, parsed_grid)

    with right:
        st.subheader("2. Step-by-Step Solving Visualization")
        run_data = st.session_state.get("sudoku_run")
        if run_data is None:
            render_sudoku_board(parsed_grid, parsed_grid)
            st.info("Load or edit a Sudoku grid and click **Solve Sudoku**.")
            return

        res, metrics, energy, initial_grid = run_data
        if res.solved and res.solution is not None:
            st.success(
                f"Solved! Recursive states explored: **{res.explored_nodes:,}** | "
                f"Backtracks: **{res.backtracks:,}**"
            )

            view_mode = st.radio(
                "View Mode:",
                ["Final Solution", "Step-by-Step Replay"],
                horizontal=True,
            )

            board_placeholder = st.empty()
            if view_mode == "Final Solution":
                with board_placeholder.container():
                    render_sudoku_board(res.solution, initial_grid)
            else:
                total_steps = len(res.steps)
                if total_steps == 0:
                    render_sudoku_board(res.solution, initial_grid)
                else:
                    step_num = st.slider("Replay step:", 0, total_steps, total_steps)
                    replay_grid = SudokuGame.copy_grid(initial_grid)
                    last_hl = None
                    for r, c, val, ev in res.steps[:step_num]:
                        replay_grid[r][c] = val
                        last_hl = (r, c, ev)
                    with board_placeholder.container():
                        render_sudoku_board(replay_grid, initial_grid, highlight=last_hl)
                        if last_hl:
                            st.caption(
                                f"Step {step_num}/{total_steps}: {last_hl[2].upper()} at "
                                f"row {last_hl[0] + 1}, col {last_hl[1] + 1}"
                            )
        else:
            render_sudoku_board(initial_grid, initial_grid)
            st.error(res.error or "This Sudoku configuration is unsolvable.")

    if "sudoku_run" in st.session_state:
        res, metrics, energy, _ = st.session_state["sudoku_run"]
        st.divider()
        render_metrics_summary(
            metrics=metrics,
            energy=energy,
            explored_nodes=res.explored_nodes,
            generated_nodes=res.generated_nodes,
            solution_steps=res.backtracks,
        )


def render_maze_page(country_iso: str) -> None:
    """Render the interactive Dynamic Maze Solver page."""
    st.header("🗺️ Dynamic Maze Solver")

    if "maze_obj" not in st.session_state:
        st.session_state["maze_obj"] = MazeGame.generate_maze(rows=15, cols=15, extra_openings=0.15, seed=42)

    maze: MazeGame = st.session_state["maze_obj"]
    left, right = st.columns([1.0, 1.3])

    with left:
        st.subheader("1. Maze Generation & Dynamic Obstacles")
        maze_size = st.slider("Maze Size (odd grid)", 9, 27, maze.rows, step=2)
        loop_ratio = st.slider("Extra Openings (multiple paths)", 0.0, 0.35, 0.15, step=0.05)

        mc1, mc2 = st.columns(2)
        if mc1.button("🎲 Generate New Maze"):
            st.session_state["maze_obj"] = MazeGame.generate_maze(
                rows=maze_size, cols=maze_size, extra_openings=loop_ratio
            )
            st.session_state.pop("maze_run", None)
            maze = st.session_state["maze_obj"]

        if mc2.button("🧹 Clear Dynamic Obstacles"):
            maze.clear_dynamic_obstacles()
            st.session_state.pop("maze_run", None)

        st.subheader("2. Algorithm Settings")
        algorithm = st.selectbox("Search Algorithm", ["A*", "BFS", "DFS"], key="maze_algo")
        heuristic = st.selectbox(
            "Heuristic",
            ["Manhattan", "Euclidean"],
            disabled=(algorithm != "A*"),
            key="maze_heur",
        )

        if st.button("🚀 Solve Maze", type="primary"):
            res, metrics, energy = measure_with_energy(
                lambda: maze.solve(algorithm=algorithm, heuristic=heuristic),
                country_iso_code=country_iso,
            )
            st.session_state["maze_run"] = (res, metrics, energy, maze.start)

        st.subheader("3. Dynamic Obstacle Re-planning")
        obs_c1, obs_c2 = st.columns(2)
        obs_r = obs_c1.number_input("Obstacle Row", 0, maze.rows - 1, maze.rows // 2)
        obs_c = obs_c2.number_input("Obstacle Col", 0, maze.cols - 1, maze.cols // 2)

        dc1, dc2 = st.columns(2)
        if dc1.button("🚧 Toggle Obstacle at (R, C)"):
            if maze.toggle_dynamic_obstacle((int(obs_r), int(obs_c))):
                res, metrics, energy = measure_with_energy(
                    lambda: maze.solve(algorithm=algorithm, heuristic=heuristic),
                    country_iso_code=country_iso,
                )
                st.session_state["maze_run"] = (res, metrics, energy, maze.start)
            else:
                st.warning("Cannot place an obstacle on Start or Goal.")

        if dc2.button("⚡ Block Mid-Path & Re-plan"):
            prev = st.session_state.get("maze_run")
            if prev is not None and prev[0].found and len(prev[0].path) > 3:
                path_cells = prev[0].path
                agent_idx = max(1, len(path_cells) // 3)
                block_idx = min(len(path_cells) - 2, agent_idx + 1)
                agent_pos = path_cells[agent_idx]
                block_pos = path_cells[block_idx]
                res, metrics, energy = measure_with_energy(
                    lambda: maze.replan_with_dynamic_obstacles(
                        current_pos=agent_pos,
                        new_obstacles=[block_pos],
                        algorithm=algorithm,
                        heuristic=heuristic,
                    ),
                    country_iso_code=country_iso,
                )
                st.session_state["maze_run"] = (res, metrics, energy, agent_pos)
            else:
                st.info("Solve the maze first so there is an active path to interrupt.")

    with right:
        st.subheader("4. Exploration & Path Visualization")
        run_data = st.session_state.get("maze_run")
        if run_data is None:
            fig = render_maze_figure(maze, title=f"Maze ({maze.rows}×{maze.cols}) — Ready")
            st.pyplot(fig)
            plt.close(fig)
        else:
            res, metrics, energy, origin_pos = run_data
            if res.found:
                st.success(
                    f"Path found! Length: **{len(res.path) - 1} steps** | "
                    f"Explored cells: **{res.explored_nodes:,}**"
                )
            else:
                st.error(f"No path available (`{res.terminated_reason}`).")

            fig = render_maze_figure(
                maze,
                explored=res.explored_order,
                path=res.path if res.found else (),
                agent_pos=origin_pos if origin_pos != maze.start else None,
                title=f"{algorithm} ({heuristic if algorithm == 'A*' else 'Uninformed'})",
            )
            st.pyplot(fig)
            plt.close(fig)

    if "maze_run" in st.session_state:
        res, metrics, energy, _ = st.session_state["maze_run"]
        st.divider()
        render_metrics_summary(
            metrics=metrics,
            energy=energy,
            explored_nodes=res.explored_nodes,
            generated_nodes=res.generated_nodes,
            solution_steps=len(res.path) - 1 if res.found else None,
        )


def render_performance_dashboard(country_iso: str) -> None:
    """Render controlled benchmarks, comparison tables, charts, and ethical analysis."""
    st.header("📊 Performance & Computational Energy Dashboard")
    st.write(
        "Run controlled experiments on **identical initial states** across all four games to "
        "compare execution time, memory allocation (`tracemalloc`), explored nodes, CPU usage "
        "(`psutil`), and estimated energy/carbon impact (`CodeCarbon`)."
    )

    c1, c2, c3 = st.columns([1, 1, 1])
    seed = c1.number_input("Reproducible Random Seed", min_value=1, max_value=9999, value=42)
    include_15 = c2.checkbox("Include 15-Puzzle (4×4)", value=True)
    if c3.button("🧪 Run Controlled Experiments", type="primary"):
        with st.spinner("Running controlled benchmarks and CodeCarbon energy estimation..."):
            df = run_controlled_benchmarks(
                country_iso_code=country_iso,
                include_15_puzzle=include_15,
                seed=int(seed),
            )
            st.session_state["benchmark_df"] = df

    df: pd.DataFrame | None = st.session_state.get("benchmark_df")
    if df is None:
        st.info("Click **Run Controlled Experiments** to generate live experimental data on this machine.")
        return

    st.subheader("1. Experimental Results Table (Actual Measurements)")
    st.dataframe(df, width="stretch", hide_index=True)

    st.subheader("2. Visual Comparison by Benchmark Group")
    groups = df["Comparison"].unique().tolist()
    selected_group = st.selectbox("Select benchmark comparison to plot:", groups)
    fig = render_benchmark_charts(df, selected_group)
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("3. Ethical & Computational Sustainability Analysis")
    st.markdown(
        """
        * **Estimated vs. Directly Measured Energy:** CodeCarbon operates here in **software estimation mode**
          (`OfflineEmissionsTracker` using hardware TDP/CPU/RAM power models and regional grid carbon
          intensity), rather than a physical inline hardware wattmeter.
        * **Algorithmic Efficiency = Energy Efficiency:** Informed search (A\\* with Manhattan heuristic)
          and constraint propagation (Sudoku MRV) drastically reduce explored states compared to
          uninformed BFS/DFS or naive Backtracking—saving both wall-clock time and CPU energy.
        * **Optimality vs. Resource Trade-off:** On the 15-Puzzle, uninformed BFS hits memory limits
          quickly due to exponential frontier growth, whereas A\\* with an admissible heuristic
          preserves optimality while staying within tight memory and energy budgets.
        """
    )


def main() -> None:
    """Application entry point with sidebar navigation."""
    render_header()

    with st.sidebar:
        st.header("Navigation")
        page = st.radio(
            "Select Module",
            [
                "Overview & Theory",
                "8 Puzzle (3×3)",
                "15 Puzzle (4×4)",
                "Sudoku Solver (9×9)",
                "Dynamic Maze Solver",
                "Performance & Energy Dashboard",
            ],
        )
        st.divider()
        country_iso = st.selectbox(
            "CodeCarbon Grid Region (ISO)",
            ["FRA", "USA", "DEU", "GBR", "MAR", "CAN", "JPN"],
            index=0,
            help="Regional electricity carbon intensity used for CodeCarbon CO2eq estimates.",
        )

    if page == "Overview & Theory":
        render_overview_page()
    elif page == "8 Puzzle (3×3)":
        render_sliding_puzzle_page(3, country_iso)
    elif page == "15 Puzzle (4×4)":
        render_sliding_puzzle_page(4, country_iso)
    elif page == "Sudoku Solver (9×9)":
        render_sudoku_page(country_iso)
    elif page == "Dynamic Maze Solver":
        render_maze_page(country_iso)
    else:
        render_performance_dashboard(country_iso)


if __name__ == "__main__":
    main()
