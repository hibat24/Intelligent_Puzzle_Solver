"""Sliding Puzzle domain supporting both 8-Puzzle (3x3) and 15-Puzzle (4x4)."""

import random
from typing import Iterable

from algorithms.astar import astar_search
from algorithms.base import SearchResult
from algorithms.bfs import breadth_first_search
from algorithms.dfs import depth_first_search
from algorithms.heuristics import (
    puzzle_euclidean_distance,
    puzzle_manhattan_distance,
)


PuzzleState = tuple[int, ...]

MOVES: dict[str, tuple[int, int]] = {
    "Up": (-1, 0),
    "Down": (1, 0),
    "Left": (0, -1),
    "Right": (0, 1),
}

OPPOSITE_MOVE: dict[str, str] = {
    "Up": "Down",
    "Down": "Up",
    "Left": "Right",
    "Right": "Left",
}


class SlidingPuzzle:
    """N-Puzzle domain (size=3 for 8-Puzzle, size=4 for 15-Puzzle)."""

    def __init__(self, size: int = 3) -> None:
        if size not in (3, 4):
            raise ValueError("SlidingPuzzle supports size=3 (8-Puzzle) or size=4 (15-Puzzle).")
        self.size = size
        self.num_cells = size * size
        self.goal_state: PuzzleState = tuple(list(range(1, self.num_cells)) + [0])
        self.goal_positions: dict[int, tuple[int, int]] = {
            tile: divmod(idx, self.size)
            for idx, tile in enumerate(self.goal_state)
            if tile != 0
        }

    def validate_state(self, state: Iterable[int]) -> tuple[bool, str]:
        """Verify that state contains every integer from 0 to N^2 - 1 exactly once."""
        state_tuple = tuple(state)
        if len(state_tuple) != self.num_cells:
            return False, f"Expected {self.num_cells} tiles, got {len(state_tuple)}."
        expected = set(range(self.num_cells))
        if set(state_tuple) != expected:
            return False, f"Tiles must contain each number from 0 to {self.num_cells - 1} once."
        return True, "Valid state."

    def count_inversions(self, state: PuzzleState) -> int:
        """Count pairwise inversions among non-zero tiles."""
        tiles = [tile for tile in state if tile != 0]
        inversions = 0
        for i in range(len(tiles)):
            for j in range(i + 1, len(tiles)):
                if tiles[i] > tiles[j]:
                    inversions += 1
        return inversions

    def is_solvable(self, state: PuzzleState) -> bool:
        """Determine whether the given puzzle configuration can reach the goal state."""
        is_valid, _ = self.validate_state(state)
        if not is_valid:
            return False

        inversions = self.count_inversions(state)
        if self.size % 2 == 1:
            return inversions % 2 == 0

        blank_row_from_top = state.index(0) // self.size
        blank_row_from_bottom = self.size - blank_row_from_top
        return (inversions + blank_row_from_bottom) % 2 == 1

    def is_goal(self, state: PuzzleState) -> bool:
        """Return True when state equals the canonical ordered goal board."""
        return state == self.goal_state

    def get_neighbors(self, state: PuzzleState) -> list[tuple[PuzzleState, str, float]]:
        """Generate all legal sliding moves of the empty tile (0)."""
        blank_idx = state.index(0)
        row, col = divmod(blank_idx, self.size)
        neighbors: list[tuple[PuzzleState, str, float]] = []

        for move_name, (dr, dc) in MOVES.items():
            nr, nc = row + dr, col + dc
            if 0 <= nr < self.size and 0 <= nc < self.size:
                swap_idx = nr * self.size + nc
                mutable = list(state)
                mutable[blank_idx], mutable[swap_idx] = mutable[swap_idx], mutable[blank_idx]
                neighbors.append((tuple(mutable), move_name, 1.0))

        return neighbors

    def manhattan_heuristic(self, state: PuzzleState) -> float:
        """Compute total Manhattan distance heuristic for the current board."""
        return puzzle_manhattan_distance(state, self.goal_positions, self.size)

    def euclidean_heuristic(self, state: PuzzleState) -> float:
        """Compute total Euclidean distance heuristic for the current board."""
        return puzzle_euclidean_distance(state, self.goal_positions, self.size)

    def generate_random_state(
        self,
        shuffle_moves: int | None = None,
        seed: int | None = None,
    ) -> PuzzleState:
        """Generate a guaranteed solvable initial state (optionally via k random moves)."""
        rng = random.Random(seed)

        if shuffle_moves is not None:
            current = self.goal_state
            last_move: str | None = None
            for _ in range(max(1, shuffle_moves)):
                candidates = [
                    (next_state, move_name)
                    for next_state, move_name, _ in self.get_neighbors(current)
                    if last_move is None or move_name != OPPOSITE_MOVE[last_move]
                ]
                current, last_move = rng.choice(candidates)
            if current == self.goal_state:
                next_state, _, _ = rng.choice(self.get_neighbors(current))
                return next_state
            return current

        tiles = list(range(self.num_cells))
        while True:
            rng.shuffle(tiles)
            candidate = tuple(tiles)
            if candidate != self.goal_state and self.is_solvable(candidate):
                return candidate

    def default_limits(self, algorithm: str) -> tuple[int, float, int | None]:
        """Return safe node, time (seconds), and DFS depth limits per puzzle size."""
        if self.size == 3:
            if algorithm == "DFS":
                return 100_000, 5.0, 50
            return 200_000, 10.0, None
        # 15-Puzzle (16! / 2 ~ 10.46 trillion states): strict memory/time guardrails
        if algorithm == "DFS":
            return 100_000, 5.0, 40
        if algorithm == "BFS":
            return 120_000, 8.0, None
        return 150_000, 10.0, None

    def solve(
        self,
        initial_state: PuzzleState,
        algorithm: str = "A*",
        heuristic: str = "Manhattan",
        max_nodes: int | None = None,
        max_time: float | None = None,
        max_depth: int | None = None,
        record_explored: bool = False,
    ) -> SearchResult:
        """Solve the sliding puzzle using BFS, DFS, or A* (with Manhattan or Euclidean)."""
        valid, _ = self.validate_state(initial_state)
        if not valid:
            return SearchResult(found=False, terminated_reason="invalid_state")

        if not self.is_solvable(initial_state):
            return SearchResult(found=False, terminated_reason="unsolvable")

        default_nodes, default_time, default_depth = self.default_limits(algorithm)
        node_limit = default_nodes if max_nodes is None else max_nodes
        time_limit = default_time if max_time is None else max_time
        depth_limit = default_depth if max_depth is None else max_depth

        if algorithm == "BFS":
            return breadth_first_search(
                initial_state=initial_state,
                is_goal=self.is_goal,
                get_neighbors=self.get_neighbors,
                max_nodes=node_limit,
                max_time=time_limit,
                record_explored=record_explored,
            )

        if algorithm == "DFS":
            return depth_first_search(
                initial_state=initial_state,
                is_goal=self.is_goal,
                get_neighbors=self.get_neighbors,
                max_depth=depth_limit,
                max_nodes=node_limit,
                max_time=time_limit,
                record_explored=record_explored,
            )

        if algorithm == "A*":
            heuristic_fn = (
                self.manhattan_heuristic
                if heuristic == "Manhattan"
                else self.euclidean_heuristic
            )
            return astar_search(
                initial_state=initial_state,
                is_goal=self.is_goal,
                get_neighbors=self.get_neighbors,
                heuristic=heuristic_fn,
                max_nodes=node_limit,
                max_time=time_limit,
                record_explored=record_explored,
            )

        raise ValueError(f"Unsupported algorithm: {algorithm}")
