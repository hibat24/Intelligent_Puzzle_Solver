"""Streamlit UI styling and reusable visualization components."""

from ui.components import (
    render_benchmark_charts,
    render_maze_figure,
    render_metrics_summary,
    render_puzzle_board,
    render_sudoku_board,
)
from ui.styles import inject_custom_css

__all__ = [
    "inject_custom_css",
    "render_benchmark_charts",
    "render_maze_figure",
    "render_metrics_summary",
    "render_puzzle_board",
    "render_sudoku_board",
]
