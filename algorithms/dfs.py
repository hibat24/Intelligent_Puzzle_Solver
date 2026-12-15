"""Depth-First Search (DFS) implementation from scratch (iterative stack)."""

import time
from typing import Any

from algorithms.base import GoalFn, NeighborFn, SearchResult, reconstruct_path


def depth_first_search(
    initial_state: Any,
    is_goal: GoalFn,
    get_neighbors: NeighborFn,
    max_depth: int | None = None,
    max_nodes: int | None = None,
    max_time: float | None = None,
    record_explored: bool = True,
) -> SearchResult:
    """Explore one branch deeply using a LIFO stack; does not guarantee optimality."""
    start_time = time.perf_counter()
    frontier: list[tuple[Any, int, float]] = [(initial_state, 0, 0.0)]
    came_from: dict[Any, tuple[Any, str] | None] = {initial_state: None}
    explored_order: list[Any] = []

    explored_nodes = 0
    generated_nodes = 1
    max_frontier_size = 1

    while frontier:
        if max_time is not None and (time.perf_counter() - start_time) > max_time:
            return SearchResult(
                found=False,
                explored_nodes=explored_nodes,
                generated_nodes=generated_nodes,
                max_frontier_size=max_frontier_size,
                explored_order=explored_order,
                terminated_reason="timeout",
            )

        if max_nodes is not None and explored_nodes >= max_nodes:
            return SearchResult(
                found=False,
                explored_nodes=explored_nodes,
                generated_nodes=generated_nodes,
                max_frontier_size=max_frontier_size,
                explored_order=explored_order,
                terminated_reason="max_nodes_exceeded",
            )

        current_state, depth, current_cost = frontier.pop()
        explored_nodes += 1
        if record_explored:
            explored_order.append(current_state)

        if is_goal(current_state):
            path, actions = reconstruct_path(came_from, current_state)
            return SearchResult(
                found=True,
                path=path,
                actions=actions,
                cost=current_cost,
                explored_nodes=explored_nodes,
                generated_nodes=generated_nodes,
                max_frontier_size=max_frontier_size,
                explored_order=explored_order,
                terminated_reason="goal_reached",
            )

        if max_depth is not None and depth >= max_depth:
            continue

        neighbors = list(get_neighbors(current_state))
        for next_state, action, step_cost in reversed(neighbors):
            if next_state in came_from:
                continue
            came_from[next_state] = (current_state, action)
            frontier.append((next_state, depth + 1, current_cost + step_cost))
            generated_nodes += 1
            if len(frontier) > max_frontier_size:
                max_frontier_size = len(frontier)

    return SearchResult(
        found=False,
        explored_nodes=explored_nodes,
        generated_nodes=generated_nodes,
        max_frontier_size=max_frontier_size,
        explored_order=explored_order,
        terminated_reason="no_solution",
    )
