"""Shared data structures and path reconstruction utilities for search algorithms."""

from dataclasses import dataclass, field
from typing import Any, Callable, Iterable


NeighborFn = Callable[[Any], Iterable[tuple[Any, str, float]]]
GoalFn = Callable[[Any], bool]
HeuristicFn = Callable[[Any], float]


@dataclass
class SearchResult:
    """Standardized output returned by all state-space search algorithms."""

    found: bool
    path: list[Any] = field(default_factory=list)
    actions: list[str] = field(default_factory=list)
    cost: float = 0.0
    explored_nodes: int = 0
    generated_nodes: int = 0
    max_frontier_size: int = 0
    explored_order: list[Any] = field(default_factory=list)
    terminated_reason: str = "no_solution"


def reconstruct_path(
    came_from: dict[Any, tuple[Any, str] | None],
    goal_state: Any,
) -> tuple[list[Any], list[str]]:
    """Reconstruct the state path and action sequence from start to goal."""
    states: list[Any] = []
    actions: list[str] = []
    current: Any = goal_state

    while current is not None:
        states.append(current)
        parent_entry = came_from.get(current)
        if parent_entry is None:
            break
        parent_state, action = parent_entry
        actions.append(action)
        current = parent_state

    states.reverse()
    actions.reverse()
    return states, actions
