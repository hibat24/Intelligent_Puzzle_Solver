"""Reusable Streamlit UI rendering components and Matplotlib charts."""

import html
from typing import Iterable

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from evaluation.energy import EnergyReport
from evaluation.metrics import ExecutionMetrics
from games.maze import DYNAMIC_OBSTACLE, FREE, WALL, Coord, MazeGame
from games.puzzle import PuzzleState
from games.sudoku import SudokuGrid
from utils.helpers import format_duration, format_energy_kwh, format_memory_kb


def render_metrics_summary(
    metrics: ExecutionMetrics,
    energy: EnergyReport,
    explored_nodes: int,
    generated_nodes: int,
    solution_steps: int | None = None,
) -> None:
    """Display standardized performance and estimated energy KPIs."""
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Execution Time", format_duration(metrics.elapsed_seconds))
    c2.metric("Explored Nodes", f"{explored_nodes:,}")
    c3.metric("Generated Nodes", f"{generated_nodes:,}")
    c4.metric("Peak Memory", format_memory_kb(metrics.peak_memory_kb))
    c5.metric("Process CPU", f"{metrics.cpu_percent:.1f}%")
    c6.metric("Est. Energy", format_energy_kwh(energy.estimated_energy_kwh))

    details = [
        f"**Estimated CO₂:** {energy.estimated_emissions_g * 1000:.6f} mgCO₂eq",
        f"**Method:** {energy.estimation_method}",
    ]
    if solution_steps is not None:
        details.insert(0, f"**Solution Cost / Steps:** {solution_steps}")
    st.caption(" | ".join(details))


def render_puzzle_board(
    state: PuzzleState,
    goal_state: PuzzleState,
    size: int,
) -> None:
    """Render an 8-Puzzle or 15-Puzzle board as a styled HTML grid."""
    tile_size = 64 if size == 3 else 56
    cells_html = []
    for idx, val in enumerate(state):
        if val == 0:
            cells_html.append(
                f'<div class="puzzle-tile blank" style="width:{tile_size}px;height:{tile_size}px;">0</div>'
            )
        else:
            cls = "puzzle-tile correct" if val == goal_state[idx] else "puzzle-tile"
            cells_html.append(
                f'<div class="{cls}" style="width:{tile_size}px;height:{tile_size}px;">{val}</div>'
            )

    grid_html = (
        f'<div class="puzzle-grid" style="grid-template-columns: repeat({size}, {tile_size}px);">'
        + "".join(cells_html)
        + "</div>"
    )
    st.markdown(grid_html, unsafe_allow_html=True)


def render_sudoku_board(
    grid: SudokuGrid,
    initial_grid: SudokuGrid,
    highlight: tuple[int, int, str] | None = None,
) -> None:
    """Render a 9x9 Sudoku grid with 3x3 subgrid borders and optional active step highlight."""
    rows_html = []
    for r in range(9):
        cells = []
        for c in range(9):
            val = grid[r][c]
            classes = ["sudoku-cell"]
            if initial_grid[r][c] != 0:
                classes.append("given")
            elif val != 0:
                classes.append("solved")

            if highlight is not None and (r, c) == (highlight[0], highlight[1]):
                classes.append(
                    "active-assign" if highlight[2] == "assign" else "active-backtrack"
                )
            if c in (2, 5):
                classes.append("border-right")
            if r in (2, 5):
                classes.append("border-bottom")

            label = str(val) if val != 0 else "&nbsp;"
            cells.append(f'<td class="{" ".join(classes)}">{label}</td>')
        rows_html.append("<tr>" + "".join(cells) + "</tr>")

    table_html = '<table class="sudoku-table">' + "".join(rows_html) + "</table>"
    st.markdown(table_html, unsafe_allow_html=True)


def render_maze_figure(
    maze: MazeGame,
    explored: Iterable[Coord] = (),
    path: Iterable[Coord] = (),
    agent_pos: Coord | None = None,
    title: str = "Maze Exploration & Pathfinding",
) -> plt.Figure:
    """Create a Matplotlib figure visualizing walls, dynamic obstacles, explored cells, and path."""
    # Code map: 0=free, 1=wall, 2=dynamic obstacle, 3=explored, 4=path, 5=start, 6=goal, 7=agent
    canvas = np.zeros((maze.rows, maze.cols), dtype=int)
    for r in range(maze.rows):
        for c in range(maze.cols):
            if maze.grid[r][c] == WALL:
                canvas[r, c] = 1
            elif maze.grid[r][c] == DYNAMIC_OBSTACLE:
                canvas[r, c] = 2

    for r, c in explored:
        if canvas[r, c] == FREE:
            canvas[r, c] = 3

    for r, c in path:
        if maze.is_in_bounds((r, c)) and maze.grid[r][c] == FREE:
            canvas[r, c] = 4

    sr, sc = maze.start
    gr, gc = maze.goal
    canvas[sr, sc] = 5
    canvas[gr, gc] = 6
    if agent_pos is not None and agent_pos not in (maze.start, maze.goal):
        canvas[agent_pos[0], agent_pos[1]] = 7

    cmap = mcolors.ListedColormap(
        [
            "#f8fafc",  # 0: free
            "#0f172a",  # 1: wall
            "#ef4444",  # 2: dynamic obstacle
            "#bae6fd",  # 3: explored
            "#10b981",  # 4: final path
            "#2563eb",  # 5: start
            "#f59e0b",  # 6: goal
            "#a855f7",  # 7: current agent
        ]
    )
    norm = mcolors.BoundaryNorm([-0.5, 0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5], cmap.N)

    fig, ax = plt.subplots(figsize=(6.2, 6.2))
    ax.imshow(canvas, cmap=cmap, norm=norm)
    ax.set_xticks(range(maze.cols))
    ax.set_yticks(range(maze.rows))
    ax.tick_params(axis="both", labelsize=7)
    ax.set_xticks(np.arange(-0.5, maze.cols, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, maze.rows, 1), minor=True)
    ax.grid(which="minor", color="#cbd5e1", linestyle="-", linewidth=0.5)
    ax.tick_params(which="minor", bottom=False, left=False)
    ax.set_title(html.unescape(title), fontsize=11, fontweight="bold", pad=10)

    ax.text(sc, sr, "S", ha="center", va="center", color="white", fontweight="bold", fontsize=9)
    ax.text(gc, gr, "G", ha="center", va="center", color="black", fontweight="bold", fontsize=9)
    if agent_pos is not None and agent_pos not in (maze.start, maze.goal):
        ax.text(
            agent_pos[1],
            agent_pos[0],
            "A",
            ha="center",
            va="center",
            color="white",
            fontweight="bold",
            fontsize=9,
        )

    fig.tight_layout()
    return fig


def render_benchmark_charts(df: pd.DataFrame, comparison_group: str) -> plt.Figure:
    """Plot 2x2 comparison charts (Time, Memory, Explored Nodes, Est. Energy) for a game."""
    subset = df[df["Comparison"] == comparison_group]
    labels = subset["Algorithm"].tolist()
    x = np.arange(len(labels))

    fig, axes = plt.subplots(2, 2, figsize=(11, 7.2))
    metrics_spec = [
        ("Time (ms)", "Execution Time (ms)", "#2563eb"),
        ("Peak Memory (KB)", "Peak Traced Memory (KB)", "#7c3aed"),
        ("Explored Nodes", "Explored Nodes", "#0d9488"),
        ("Est. Energy (mWh)", "Estimated Energy (mWh)", "#d97706"),
    ]

    for ax, (col_name, title, color) in zip(axes.flat, metrics_spec):
        values = subset[col_name].tolist()
        bars = ax.bar(x, values, color=color, alpha=0.88, width=0.55)
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=15, ha="right", fontsize=8.5)
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        for bar, val in zip(bars, values):
            fmt = f"{val:,.2f}" if isinstance(val, float) and val < 100 else f"{val:,.0f}"
            if col_name == "Est. Energy (mWh)":
                fmt = f"{val:.4f}"
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                bar.get_height(),
                fmt,
                ha="center",
                va="bottom",
                fontsize=7.5,
            )

    fig.suptitle(f"Controlled Benchmark — {comparison_group}", fontsize=12, fontweight="bold")
    fig.tight_layout()
    return fig
