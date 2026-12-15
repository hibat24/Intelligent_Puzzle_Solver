"""Unit tests for 8-Puzzle (3x3) and 15-Puzzle (4x4) domain and solvers."""

from games.puzzle import SlidingPuzzle
from utils.validation import parse_puzzle_input


def test_8_puzzle_solvability_detection():
    puzzle = SlidingPuzzle(size=3)
    assert puzzle.is_solvable((1, 2, 3, 4, 5, 6, 7, 8, 0)) is True
    assert puzzle.is_solvable((1, 2, 3, 4, 5, 6, 0, 7, 8)) is True
    # Swapping 7 and 8 flips inversion parity -> unsolvable
    assert puzzle.is_solvable((1, 2, 3, 4, 5, 6, 8, 7, 0)) is False


def test_15_puzzle_solvability_detection():
    puzzle = SlidingPuzzle(size=4)
    assert puzzle.is_solvable(puzzle.goal_state) is True
    # Classic Sam Loyd impossible 15-puzzle (14 and 15 swapped)
    impossible = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 14, 0)
    assert puzzle.is_solvable(impossible) is False
    # Moving 12 down keeps solvability
    moved_12 = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 0, 13, 14, 15, 12)
    assert puzzle.is_solvable(moved_12) is True


def test_8_puzzle_bfs_astar_and_manhattan_dominance():
    puzzle = SlidingPuzzle(size=3)
    state = puzzle.generate_random_state(shuffle_moves=10, seed=7)

    bfs_res = puzzle.solve(state, algorithm="BFS")
    manh_res = puzzle.solve(state, algorithm="A*", heuristic="Manhattan")
    eucl_res = puzzle.solve(state, algorithm="A*", heuristic="Euclidean")

    assert bfs_res.found and manh_res.found and eucl_res.found
    assert bfs_res.cost == manh_res.cost == eucl_res.cost
    assert manh_res.explored_nodes <= eucl_res.explored_nodes
    assert manh_res.explored_nodes <= bfs_res.explored_nodes


def test_15_puzzle_solves_and_respects_guardrails():
    puzzle = SlidingPuzzle(size=4)
    state = puzzle.generate_random_state(shuffle_moves=10, seed=11)
    res = puzzle.solve(state, algorithm="A*", heuristic="Manhattan")
    assert res.found is True
    assert res.path[-1] == puzzle.goal_state

    # Verify guardrail stops cleanly before excessive memory consumption
    hard_state = puzzle.generate_random_state(shuffle_moves=25, seed=99)
    capped = puzzle.solve(hard_state, algorithm="BFS", max_nodes=200)
    assert capped.explored_nodes <= 200
    assert capped.terminated_reason in ("goal_reached", "max_nodes_exceeded")


def test_parse_puzzle_input_validation():
    state, msg = parse_puzzle_input("1 2 3 4 5 6 7 8 0", size=3)
    assert state == (1, 2, 3, 4, 5, 6, 7, 8, 0)
    bad_state, _ = parse_puzzle_input("1 2 3 4 5 6 7 8 8", size=3)
    assert bad_state is None
