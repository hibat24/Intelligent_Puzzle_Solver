"""Logical games and puzzle domains (8/15 Puzzle, Sudoku, Dynamic Maze)."""

from games.maze import DYNAMIC_OBSTACLE, FREE, WALL, MazeGame
from games.puzzle import PuzzleState, SlidingPuzzle
from games.sudoku import SUDOKU_PRESETS, SudokuGame, SudokuGrid, SudokuResult

__all__ = [
    "DYNAMIC_OBSTACLE",
    "FREE",
    "MazeGame",
    "PuzzleState",
    "SUDOKU_PRESETS",
    "SlidingPuzzle",
    "SudokuGame",
    "SudokuGrid",
    "SudokuResult",
    "WALL",
]
