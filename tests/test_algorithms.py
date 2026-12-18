
"""Unit tests for BFS, A*, and Manhattan/Euclidean heuristics."""

import math

from algorithms.astar import astar_search
from algorithms.bfs import breadth_first_search
from algorithms.heuristics import euclidean_distance, manhattan_distance


def _sample_graph():
    """Simple directed graph used to test BFS and A*."""
    adj = {
        "S": [("A", "S->A", 1.0), ("B", "S->B", 1.0)],
        "A": [("C", "A->C", 1.0)],
        "C": [("D", "C->D", 1.0)],
        "D": [("G", "D->G", 1.0)],
        "B": [("G", "B->G", 1.0)],
        "G": [],
    }

    coords = {
        "S": (0, 0),
        "A": (0, 1),
        "C": (0, 2),
        "D": (0, 3),
        "B": (1, 0),
        "G": (1, 1),
    }

    return adj, coords


def test_heuristics_values_and_dominance():
    p1 = (1, 2)
    p2 = (4, 6)

    manh = manhattan_distance(p1, p2)
    eucl = euclidean_distance(p1, p2)

    assert manh == 7.0
    assert math.isclose(eucl, 5.0)
    assert eucl <= manh


def test_bfs_finds_optimal_path():
    adj, _ = _sample_graph()

    res = breadth_first_search(
        initial_state="S",
        is_goal=lambda s: s == "G",
        get_neighbors=lambda s: adj[s],
    )

    assert res.found is True
    assert res.path == ["S", "B", "G"]
    assert res.cost == 2.0


def test_astar_optimal_with_manhattan_and_euclidean():
    adj, coords = _sample_graph()

    heuristics = [
        lambda s: manhattan_distance(coords[s], coords["G"]),
        lambda s: euclidean_distance(coords[s], coords["G"]),
    ]

    for heuristic_fn in heuristics:
        res = astar_search(
            initial_state="S",
            is_goal=lambda s: s == "G",
            get_neighbors=lambda s: adj[s],
            heuristic=heuristic_fn,
        )

        assert res.found is True
        assert res.path == ["S", "B", "G"]
        assert res.cost == 2.0


def test_search_handles_unreachable_and_node_limits():
    adj = {
        "S": [("A", "S->A", 1.0)],
        "A": [],
        "G": [],
    }

    bfs_res = breadth_first_search(
        "S",
        lambda s: s == "G",
        lambda s: adj[s],
    )

    assert bfs_res.found is False
    assert bfs_res.terminated_reason == "no_solution"

    limit_res = breadth_first_search(
        "S",
        lambda s: s == "G",
        lambda s: adj[s],
        max_nodes=1,
    )

    assert limit_res.found is False
    assert limit_res.terminated_reason == "max_nodes_exceeded"
