
"""Unit tests for Dynamic Maze generation, pathfinding, and dynamic re-planning."""

from games.maze import DYNAMIC_OBSTACLE, FREE, WALL, MazeGame


def test_maze_bfs_astar_find_valid_paths():
    maze = MazeGame.generate_maze(
        rows=15,
        cols=15,
        extra_openings=0.2,
        seed=21,
    )

    bfs_res = maze.solve(algorithm="BFS")
    astar_manh = maze.solve(
        algorithm="A*",
        heuristic="Manhattan",
    )
    astar_eucl = maze.solve(
        algorithm="A*",
        heuristic="Euclidean",
    )

    assert bfs_res.found
    assert astar_manh.found
    assert astar_eucl.found

    # All algorithms should find an optimal path.
    assert bfs_res.cost == astar_manh.cost
    assert bfs_res.cost == astar_eucl.cost

    # A* with Manhattan should explore no more nodes than BFS.
    assert astar_manh.explored_nodes <= bfs_res.explored_nodes


def test_maze_dynamic_obstacle_replanning():
    # Open 5x5 grid with an alternative route.
    grid = [[FREE for _ in range(5)] for _ in range(5)]

    maze = MazeGame(
        grid=grid,
        start=(0, 0),
        goal=(4, 4),
    )

    initial_res = maze.solve(
        algorithm="A*",
        heuristic="Manhattan",
    )

    assert initial_res.found is True
    assert len(initial_res.path) == 9

    # Block a cell along the initial path.
    agent_pos = (1, 0)
    blocked = initial_res.path[2]

    replanned = maze.replan_with_dynamic_obstacles(
        current_pos=agent_pos,
        new_obstacles=[blocked],
        algorithm="A*",
        heuristic="Manhattan",
    )

    assert replanned.found is True
    assert blocked not in replanned.path
    assert maze.grid[blocked[0]][blocked[1]] == DYNAMIC_OBSTACLE


def test_maze_detects_completely_blocked_goal():
    grid = [[FREE for _ in range(5)] for _ in range(5)]

    grid[3][4] = WALL
    grid[4][3] = WALL

    maze = MazeGame(
        grid=grid,
        start=(0, 0),
        goal=(4, 4),
    )

    res = maze.solve(
        algorithm="A*",
        heuristic="Manhattan",
    )

    assert res.found is False
    assert res.terminated_reason == "no_solution"
