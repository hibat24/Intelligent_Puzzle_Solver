"""Admissible heuristic functions for grid pathfinding and sliding puzzles."""

import math
from typing import Mapping


HEURISTIC_NOTES: dict[str, dict[str, str]] = {
    "Manhattan": {
        "formula": r"H(n) = \sum |x - x_{\text{goal}}| + |y - y_{\text{goal}}|",
        "admissible": "Yes (for 4-directional unit-cost grids and sliding puzzles).",
        "consistent": "Yes (satisfies triangle inequality H(n) <= c(n, n') + H(n')).",
        "comparison": (
            "Matches exact grid geometry when diagonal moves are forbidden, "
            "producing a tighter lower bound than Euclidean distance and expanding fewer nodes."
        ),
    },
    "Euclidean": {
        "formula": r"H(n) = \sum \sqrt{(x - x_{\text{goal}})^2 + (y - y_{\text{goal}})^2}",
        "admissible": "Yes (straight-line distance never exceeds orthogonal path length).",
        "consistent": "Yes (straight-line distance satisfies the triangle inequality).",
        "comparison": (
            "Underestimates orthogonal step distances whenever both dx and dy are non-zero, "
            "making it less informed than Manhattan on 4-neighbor grids."
        ),
    },
}


def manhattan_distance(
    pos: tuple[int, int],
    goal: tuple[int, int],
) -> float:
    """Compute 2D Manhattan (L1) distance between two grid coordinates."""
    return float(abs(pos[0] - goal[0]) + abs(pos[1] - goal[1]))


def euclidean_distance(
    pos: tuple[int, int],
    goal: tuple[int, int],
) -> float:
    """Compute 2D Euclidean (L2) straight-line distance between two coordinates."""
    return math.hypot(pos[0] - goal[0], pos[1] - goal[1])


def puzzle_manhattan_distance(
    state: tuple[int, ...],
    goal_positions: Mapping[int, tuple[int, int]],
    size: int,
) -> float:
    """Sum Manhattan distances of all numbered tiles (excluding blank 0) to their goal cells."""
    total = 0.0
    for idx, tile in enumerate(state):
        if tile == 0:
            continue
        row, col = divmod(idx, size)
        goal_row, goal_col = goal_positions[tile]
        total += abs(row - goal_row) + abs(col - goal_col)
    return total


def puzzle_euclidean_distance(
    state: tuple[int, ...],
    goal_positions: Mapping[int, tuple[int, int]],
    size: int,
) -> float:
    """Sum Euclidean distances of all numbered tiles (excluding blank 0) to their goal cells."""
    total = 0.0
    for idx, tile in enumerate(state):
        if tile == 0:
            continue
        row, col = divmod(idx, size)
        goal_row, goal_col = goal_positions[tile]
        total += math.hypot(row - goal_row, col - goal_col)
    return total
