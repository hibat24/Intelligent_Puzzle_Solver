"""Dynamic 2D Maze generation, pathfinding, and dynamic obstacle re-planning."""

import random
from typing import Iterable

from algorithms.astar import astar_search
from algorithms.base import SearchResult
from algorithms.bfs import breadth_first_search
from algorithms.dfs import depth_first_search
from algorithms.heuristics import euclidean_distance, manhattan_distance


Coord = tuple[int, int]

# Cell values: 0 = free path, 1 = static wall, 2 = dynamic obstacle
FREE = 0
WALL = 1
DYNAMIC_OBSTACLE = 2

MAZE_MOVES: dict[str, Coord] = {
    "Up": (-1, 0),
    "Right": (0, 1),
    "Down": (1, 0),
    "Left": (0, -1),
}


class MazeGame:
    """2D Grid Maze supporting BFS, DFS, A*, and dynamic obstacle updates."""

    def __init__(
        self,
        grid: list[list[int]],
        start: Coord = (1, 1),
        goal: Coord | None = None,
    ) -> None:
        if not grid or not grid[0]:
            raise ValueError("Maze grid cannot be empty.")
        self.grid = [row[:] for row in grid]
        self.rows = len(self.grid)
        self.cols = len(self.grid[0])
        self.start = start
        self.goal = goal if goal is not None else (self.rows - 2, self.cols - 2)
        self.grid[self.start[0]][self.start[1]] = FREE
        self.grid[self.goal[0]][self.goal[1]] = FREE

    @classmethod
    def generate_maze(
        cls,
        rows: int = 15,
        cols: int = 15,
        extra_openings: float = 0.12,
        seed: int | None = None,
    ) -> "MazeGame":
        """Generate a solvable maze (odd dimensions) with optional loops for path comparison."""
        rows = max(5, rows if rows % 2 == 1 else rows + 1)
        cols = max(5, cols if cols % 2 == 1 else cols + 1)
        rng = random.Random(seed)

        grid = [[WALL for _ in range(cols)] for _ in range(rows)]
        start = (1, 1)
        goal = (rows - 2, cols - 2)

        # Randomized DFS maze carving on odd coordinates
        stack: list[Coord] = [start]
        grid[start[0]][start[1]] = FREE
        directions = [(-2, 0), (2, 0), (0, -2), (0, 2)]

        while stack:
            r, c = stack[-1]
            neighbors: list[tuple[int, int, int, int]] = []
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if 1 <= nr < rows - 1 and 1 <= nc < cols - 1 and grid[nr][nc] == WALL:
                    neighbors.append((nr, nc, r + dr // 2, c + dc // 2))
            if neighbors:
                nr, nc, wr, wc = rng.choice(neighbors)
                grid[wr][wc] = FREE
                grid[nr][nc] = FREE
                stack.append((nr, nc))
            else:
                stack.pop()

        # Carve extra openings so multiple routes exist (demonstrates BFS/A* optimality vs DFS)
        if extra_openings > 0:
            interior_walls = [
                (r, c)
                for r in range(1, rows - 1)
                for c in range(1, cols - 1)
                if grid[r][c] == WALL
                and (
                    (grid[r - 1][c] == FREE and grid[r + 1][c] == FREE)
                    or (grid[r][c - 1] == FREE and grid[r][c + 1] == FREE)
                )
            ]
            num_to_open = int(len(interior_walls) * min(1.0, extra_openings))
            for r, c in rng.sample(interior_walls, num_to_open):
                grid[r][c] = FREE

        return cls(grid=grid, start=start, goal=goal)

    def copy(self) -> "MazeGame":
        """Return a deep copy of the current maze instance."""
        return MazeGame(grid=self.grid, start=self.start, goal=self.goal)

    def is_in_bounds(self, pos: Coord) -> bool:
        """Check whether (row, col) lies inside the maze grid."""
        r, c = pos
        return 0 <= r < self.rows and 0 <= c < self.cols

    def is_walkable(self, pos: Coord) -> bool:
        """Check whether (row, col) is inside bounds and free of obstacles."""
        r, c = pos
        return self.is_in_bounds(pos) and self.grid[r][c] == FREE

    def set_cell(self, pos: Coord, cell_type: int) -> bool:
        """Update a cell unless it is start or goal; returns True if modified."""
        if pos == self.start or pos == self.goal or not self.is_in_bounds(pos):
            return False
        self.grid[pos[0]][pos[1]] = cell_type
        return True

    def toggle_dynamic_obstacle(self, pos: Coord) -> bool:
        """Toggle a dynamic obstacle on a non-start, non-goal cell."""
        if pos == self.start or pos == self.goal or not self.is_in_bounds(pos):
            return False
        r, c = pos
        self.grid[r][c] = FREE if self.grid[r][c] != FREE else DYNAMIC_OBSTACLE
        return True

    def clear_dynamic_obstacles(self) -> None:
        """Remove all dynamic obstacles (cell value 2) while keeping static walls."""
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] == DYNAMIC_OBSTACLE:
                    self.grid[r][c] = FREE

    def is_goal(self, pos: Coord) -> bool:
        """Return True when pos reaches the maze destination."""
        return pos == self.goal

    def get_neighbors(self, pos: Coord) -> list[tuple[Coord, str, float]]:
        """Return 4-directional walkable neighboring cells."""
        r, c = pos
        neighbors: list[tuple[Coord, str, float]] = []
        for action, (dr, dc) in MAZE_MOVES.items():
            nxt = (r + dr, c + dc)
            if self.is_walkable(nxt):
                neighbors.append((nxt, action, 1.0))
        return neighbors

    def solve(
        self,
        algorithm: str = "A*",
        heuristic: str = "Manhattan",
        start_override: Coord | None = None,
        max_nodes: int | None = None,
        max_time: float | None = None,
    ) -> SearchResult:
        """Find a path from start (or start_override) to goal using BFS, DFS, or A*."""
        origin = start_override if start_override is not None else self.start
        if not self.is_walkable(origin) or not self.is_walkable(self.goal):
            return SearchResult(found=False, terminated_reason="blocked_endpoint")

        if algorithm == "BFS":
            return breadth_first_search(
                initial_state=origin,
                is_goal=self.is_goal,
                get_neighbors=self.get_neighbors,
                max_nodes=max_nodes,
                max_time=max_time,
                record_explored=True,
            )

        if algorithm == "DFS":
            return depth_first_search(
                initial_state=origin,
                is_goal=self.is_goal,
                get_neighbors=self.get_neighbors,
                max_nodes=max_nodes,
                max_time=max_time,
                record_explored=True,
            )

        if algorithm == "A*":
            h_fn = (
                (lambda pos: manhattan_distance(pos, self.goal))
                if heuristic == "Manhattan"
                else (lambda pos: euclidean_distance(pos, self.goal))
            )
            return astar_search(
                initial_state=origin,
                is_goal=self.is_goal,
                get_neighbors=self.get_neighbors,
                heuristic=h_fn,
                max_nodes=max_nodes,
                max_time=max_time,
                record_explored=True,
            )

        raise ValueError(f"Unsupported algorithm: {algorithm}")

    def replan_with_dynamic_obstacles(
        self,
        current_pos: Coord,
        new_obstacles: Iterable[Coord],
        algorithm: str = "A*",
        heuristic: str = "Manhattan",
    ) -> SearchResult:
        """Insert new dynamic obstacles and re-run pathfinding from current_pos."""
        for obs in new_obstacles:
            if obs != current_pos:
                self.set_cell(obs, DYNAMIC_OBSTACLE)
        return self.solve(
            algorithm=algorithm,
            heuristic=heuristic,
            start_override=current_pos,
        )
