"""Search algorithms package (BFS, DFS, A*, and heuristic functions)."""

from algorithms.astar import astar_search
from algorithms.base import SearchResult, reconstruct_path
from algorithms.bfs import breadth_first_search
from algorithms.dfs import depth_first_search
from algorithms.heuristics import (
    HEURISTIC_NOTES,
    euclidean_distance,
    manhattan_distance,
    puzzle_euclidean_distance,
    puzzle_manhattan_distance,
)

__all__ = [
    "HEURISTIC_NOTES",
    "SearchResult",
    "astar_search",
    "breadth_first_search",
    "depth_first_search",
    "euclidean_distance",
    "manhattan_distance",
    "puzzle_euclidean_distance",
    "puzzle_manhattan_distance",
    "reconstruct_path",
]
