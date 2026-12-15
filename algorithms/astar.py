"""A* (A-Star) Informed Search algorithm implementation from scratch."""

import heapq
import itertools
import time
from typing import Any

from algorithms.base import GoalFn, HeuristicFn, NeighborFn, SearchResult, reconstruct_path


def astar_search(
    initial_state: Any,
    is_goal: GoalFn,
    get_neighbors: NeighborFn,
    heuristic: HeuristicFn,
    max_nodes: int | None = None,
    max_time: float | None = None,
    record_explored: bool = True,
) -> SearchResult:
    """Find a lowest-cost path using F(n) = G(n) + H(n) with a min-heap frontier."""
    start_time = time.perf_counter()
    tie_breaker = itertools.count()

    initial_h = heuristic(initial_state)
    frontier: list[tuple[float, int, float, Any]] = [
        (initial_h, next(tie_breaker), 0.0, initial_state)
    ]
    came_from: dict[Any, tuple[Any, str] | None] = {initial_state: None}
    g_scores: dict[Any, float] = {initial_state: 0.0}
    closed_set: set[Any] = set()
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

        _, _, current_g, current_state = heapq.heappop(frontier)
        if current_state in closed_set:
            continue

        closed_set.add(current_state)
        explored_nodes += 1
        if record_explored:
            explored_order.append(current_state)

        if is_goal(current_state):
            path, actions = reconstruct_path(came_from, current_state)
            return SearchResult(
                found=True,
                path=path,
                actions=actions,
                cost=current_g,
                explored_nodes=explored_nodes,
                generated_nodes=generated_nodes,
                max_frontier_size=max_frontier_size,
                explored_order=explored_order,
                terminated_reason="goal_reached",
            )

        for next_state, action, step_cost in get_neighbors(current_state):
            if next_state in closed_set:
                continue
            tentative_g = current_g + step_cost
            if next_state not in g_scores or tentative_g < g_scores[next_state]:
                g_scores[next_state] = tentative_g
                came_from[next_state] = (current_state, action)
                f_score = tentative_g + heuristic(next_state)
                heapq.heappush(
                    frontier,
                    (f_score, next(tie_breaker), tentative_g, next_state),
                )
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
