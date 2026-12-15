# Intelligent Puzzle Solver – AI-Based Logical Games Resolution System

An interactive Artificial Intelligence application built in Python and Streamlit that solves four logical games (**8 Puzzle**, **15 Puzzle**, **9×9 Sudoku**, and **Dynamic Maze**) using search algorithms implemented from scratch, while profiling execution time, memory allocation, CPU usage, and estimated energy/CO₂ emissions.

---

## 1. Project Architecture

```text
Intelligent_Puzzle_Solver/
├── app.py                   # Multi-page Streamlit entry point & interactive UI
├── requirements.txt         # Project dependencies
├── README.md                # Documentation, experimental results & report outline
├── algorithms/              # Pure-Python domain-agnostic search engines
│   ├── __init__.py
│   ├── base.py              # SearchResult dataclass & shared path reconstruction
│   ├── bfs.py               # Breadth-First Search (FIFO queue, optimal for unit cost)
│   ├── dfs.py               # Depth-First Search (iterative LIFO stack, cycle-safe)
│   ├── astar.py             # A* Search (min-heap F(n) = G(n) + H(n))
│   └── heuristics.py        # Manhattan & Euclidean heuristics + admissibility notes
├── games/                   # Puzzle state spaces, rules & validation
│   ├── __init__.py
│   ├── puzzle.py            # 8-Puzzle (3x3) & 15-Puzzle (4x4) + solvability parity check
│   ├── sudoku.py            # 9x9 Sudoku validation, Backtracking & Backtracking+MRV
│   └── maze.py              # Maze generator, 4-dir pathfinding & dynamic re-planning
├── evaluation/              # Performance & sustainability measurement
│   ├── __init__.py
│   ├── metrics.py           # time.perf_counter, tracemalloc, psutil CPU & RSS memory
│   ├── energy.py            # CodeCarbon OfflineEmissionsTracker software estimation
│   └── benchmark.py         # Controlled experiment runner on identical initial states
├── ui/                      # Presentation helpers & styling
│   ├── __init__.py
│   ├── styles.py            # Custom CSS for puzzle tiles, Sudoku grids & headers
│   └── components.py        # HTML grid renderers & Matplotlib comparison charts
├── utils/                   # Input parsing & formatting
│   ├── __init__.py
│   ├── validation.py        # User input validators for Puzzle, Sudoku & Maze
│   └── helpers.py           # Time, memory, energy & board formatting helpers
└── tests/                   # Automated pytest verification suite (20 tests)
    ├── __init__.py
    ├── test_algorithms.py
    ├── test_puzzle.py
    ├── test_sudoku.py
    ├── test_maze.py
    └── test_evaluation.py
```

### Module Communication
1. **`app.py` + `ui/`** collect user configurations and render interactive visualizations.
2. **`utils/validation.py`** parses and validates custom inputs before running any search.
3. **`games/`** defines each domain's state representation, legal transitions, goal test, and solvability checks, delegating search to **`algorithms/`**.
4. **`evaluation/`** wraps solver executions to record `perf_counter` duration, `tracemalloc` peak memory, `psutil` CPU/RSS, and `CodeCarbon` estimated energy/CO₂.

---

## 2. Installation & Execution Instructions (Windows PowerShell)

1. **Create and activate the virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   *(If `python` is not on your `PATH`, invoke your Python executable directly, e.g. `& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -m venv .venv`.)*

2. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Run the automated test suite:**
   ```powershell
   pytest -v
   ```

4. **Launch the Streamlit application:**
   ```powershell
   streamlit run app.py
   ```

---

## 3. Implemented AI Algorithms & Heuristics

| Strategy | Data Structure | Optimal (Unit Cost) | Complete | Key Trade-off |
| :--- | :--- | :---: | :---: | :--- |
| **BFS** | FIFO `deque` | Yes | Yes | High memory usage $O(b^d)$ |
| **DFS** | LIFO `list` stack | **No** | With depth/cycle limits | Low frontier memory, can find suboptimal paths or hit limits |
| **A\*** | Min-heap `heapq` | Yes (with admissible $H$) | Yes | Balances $G(n) + H(n)$ to prune search space |
| **Backtracking** | Recursion + row-major selection | Finds valid solution | Yes | Explores many dead ends on sparse/hard Sudoku grids |
| **Backtracking + MRV** | Recursion + Minimum Remaining Values | Finds valid solution | Yes | Drastically cuts backtracks; scanning overhead depends on domain caching |

### Heuristics (`algorithms/heuristics.py`)
* **Manhattan Distance ($L_1$):** $H(n) = \sum |x - x_{\text{goal}}| + |y - y_{\text{goal}}|$
* **Euclidean Distance ($L_2$):** $H(n) = \sum \sqrt{(x - x_{\text{goal}})^2 + (y - y_{\text{goal}})^2}$
* **Admissibility & Consistency:** For 4-directional movement (cost = 1 per move, no diagonals), both heuristics are admissible and consistent ($H_{\text{Euclidean}}(n) \le H_{\text{Manhattan}}(n) \le h^*(n)$). Manhattan dominates Euclidean as a tighter lower bound.

---

## 4. Actual Controlled Benchmark Results (`seed=42`, CodeCarbon `FRA`)

All values below were collected from actual execution via `evaluation/benchmark.py` using identical initial states per game. Energy and CO₂ values are **software estimates** produced by `CodeCarbon OfflineEmissionsTracker` (TDP/hardware model), **not** direct physical wattmeter measurements.

| Game | Algorithm | Solved | Cost / Steps | Explored Nodes | Generated Nodes | Time (ms) | Peak Memory (KB) | Est. Energy (mWh) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **8 Puzzle (12-step)** | BFS | Yes | 12 | 1,490 | 2,388 | 61.781 | 531.99 | 0.282572 |
| **8 Puzzle (12-step)** | DFS | Yes | 24 | 848 | 866 | 29.334 | 90.61 | 0.003471 |
| **8 Puzzle (12-step)** | A\* (Manhattan) | Yes | 12 | 16 | 28 | 0.670 | 5.34 | 0.003018 |
| **8 Puzzle (12-step)** | A\* (Euclidean) | Yes | 12 | 16 | 28 | 0.575 | 4.56 | 0.002362 |
| **15 Puzzle (14-step)** | BFS | Yes | 14 | 59,188 | 117,035 | 3,111.462 | 35,667.94 | 11.907409 |
| **15 Puzzle (14-step)** | DFS | No (`max_nodes`) | — | 80,000 | 80,022 | 1,650.900 | 19,633.33 | 5.786505 |
| **15 Puzzle (14-step)** | A\* (Manhattan) | Yes | 14 | 26 | 52 | 1.135 | 10.31 | 0.002956 |
| **15 Puzzle (14-step)** | A\* (Euclidean) | Yes | 14 | 26 | 52 | 1.015 | 8.64 | 0.002772 |
| **Dynamic Maze (21×21)** | BFS | Yes | 48 | 178 | 184 | 2.227 | 16.38 | 0.002890 |
| **Dynamic Maze (21×21)** | DFS | Yes | 78 | 85 | 100 | 1.223 | 8.98 | 0.002791 |
| **Dynamic Maze (21×21)** | A\* (Manhattan) | Yes | 48 | 111 | 119 | 3.218 | 21.72 | 0.004031 |
| **Dynamic Maze (21×21)** | A\* (Euclidean) | Yes | 48 | 113 | 127 | 1.628 | 21.78 | 0.003052 |
| **Sudoku (Medium)** | Backtracking | Yes | 9 backtracks | 55 | 58 | 3.505 | 6.50 | 0.002552 |
| **Sudoku (Medium)** | Backtracking + MRV | Yes | 0 backtracks | 46 | 104 | 3.784 | 6.31 | 0.002805 |
| **Sudoku (Hard)** | Backtracking | Yes | 49,498 backtracks | 49,559 | 49,584 | 2,694.895 | 10.51 | 9.482288 |
| **Sudoku (Hard)** | Backtracking + MRV | Yes | 13,750 backtracks | 13,811 | 443,150 | 7,207.130 | 9.98 | 29.113205 |

### Key Experimental Takeaways
* **BFS vs. DFS:** On the 8-Puzzle and 21×21 Maze, BFS guaranteed optimal solutions (12 moves, 48 steps) while DFS found suboptimal paths (24 moves, 78 steps) and failed within the 80,000-node guardrail on the 15-Puzzle.
* **BFS vs. A\*:** On the 15-Puzzle, A\* reduced explored nodes by **>2,200×** (26 vs. 59,188), peak memory from **35.6 MB to ~10 KB**, and estimated energy from **11.91 mWh to ~0.003 mWh**, while still returning the exact 14-step optimal solution.
* **Manhattan vs. Euclidean:** Both are admissible on 4-directional grids; on the 21×21 Maze, Manhattan explored fewer cells (111 vs. 113).
* **Sudoku Backtracking vs. MRV:** MRV eliminated all backtracks on the Medium grid (0 vs. 9) and reduced recursive states/backtracks by **3.6×** on the Hard benchmark (13,750 vs. 49,498). However, because `get_candidates()` re-scans all remaining empty cells at every recursion step without incremental domain caching, MRV checked 443,150 candidates vs. 49,584—illustrating an important Green AI lesson: reducing search-tree nodes only saves energy when per-node heuristic overhead stays low!

---

## 5. Technical Project Report Structure

1. **Introduction & Motivation:** Classical AI state-space search and computational sustainability (Green AI).
2. **Theoretical Foundations:** Formal state-space definitions, BFS/DFS/A\*, admissibility & consistency proofs, CSP Backtracking & MRV.
3. **System Architecture:** Modular separation (`algorithms/`, `games/`, `evaluation/`, `ui/`, `utils/`, `tests/`).
4. **Domain Implementations:** 8/15-Puzzle parity solvability, Sudoku constraints, Dynamic Maze re-planning.
5. **Experimental Methodology & Ethics:** Controlled identical-state benchmarks, `perf_counter`, `tracemalloc`, `psutil`, and CodeCarbon software estimation vs. physical power metering.
6. **Results Analysis & Trade-offs:** Empirical tables, charts, and optimization insights.
7. **Conclusion & Future Work:** Bitmask/AC-3 propagation for Sudoku, IDA\* for deep 15-Puzzle instances.

---

## 6. Final Presentation Structure (10–12 Slides)

1. **Title & Objectives** — Intelligent Puzzle Solver & Green AI perspective
2. **State-Space Search Fundamentals** — States, transitions, frontier vs. explored set
3. **Uninformed Search (BFS vs. DFS)** — Completeness, optimality, memory complexity
4. **Informed Search (A\*) & Heuristics** — $F(n) = G(n) + H(n)$, Manhattan vs. Euclidean
5. **Architecture & Tech Stack** — Python, Streamlit, NumPy, Pandas, Matplotlib, psutil, CodeCarbon
6. **Sliding Puzzles (8 & 15 Puzzle)** — Inversion parity & memory guardrails
7. **Sudoku CSP** — Backtracking vs. MRV heuristic
8. **Dynamic Maze** — Exploration visualization & obstacle re-planning
9. **Live Demo** — Interactive Streamlit walkthrough
10. **Controlled Benchmark Results** — Time, memory, nodes & estimated energy charts
11. **Ethical & Sustainability Analysis** — Software estimation vs. hardware measurement, algorithmic energy trade-offs
12. **Conclusion & Q&A**
