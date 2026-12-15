"""Formatting and display helper utilities."""

from games.puzzle import PuzzleState


def format_duration(seconds: float) -> str:
    """Format an elapsed duration in ms or s for readable UI display."""
    if seconds < 1.0:
        return f"{seconds * 1000.0:.2f} ms"
    return f"{seconds:.3f} s"


def format_memory_kb(kb: float) -> str:
    """Format a memory footprint in KB or MB."""
    if kb < 1024.0:
        return f"{kb:.2f} KB"
    return f"{kb / 1024.0:.2f} MB"


def format_energy_kwh(kwh: float) -> str:
    """Format estimated energy consumption in uWh, mWh, or Wh."""
    wh = kwh * 1000.0
    if wh < 0.001:
        return f"{wh * 1_000_000.0:.3f} µWh"
    if wh < 1.0:
        return f"{wh * 1000.0:.4f} mWh"
    return f"{wh:.4f} Wh"


def format_puzzle_text(state: PuzzleState, size: int) -> str:
    """Format a tuple puzzle state as multi-line space-separated rows."""
    rows = []
    for r in range(size):
        row_vals = state[r * size : (r + 1) * size]
        rows.append(" ".join(str(v) for v in row_vals))
    return "\n".join(rows)
