"""Execution time, tracemalloc memory, and psutil CPU performance measurement."""

from dataclasses import dataclass
import os
import time
import tracemalloc
from typing import Any, Callable

import psutil


@dataclass
class ExecutionMetrics:
    """Measured computational metrics for a single solver run."""

    elapsed_seconds: float
    current_memory_kb: float
    peak_memory_kb: float
    cpu_percent: float
    rss_memory_mb: float


def measure_execution(fn: Callable[..., Any], *args: Any, **kwargs: Any) -> tuple[Any, ExecutionMetrics]:
    """Execute fn while measuring perf_counter time, tracemalloc memory, and psutil CPU."""
    process = psutil.Process(os.getpid())
    # Prime psutil CPU interval measurement before the timed workload
    process.cpu_percent(interval=None)

    was_tracing = tracemalloc.is_tracing()
    if not was_tracing:
        tracemalloc.start()
    else:
        tracemalloc.reset_peak()

    start_time = time.perf_counter()
    try:
        result = fn(*args, **kwargs)
    finally:
        elapsed = time.perf_counter() - start_time
        current_bytes, peak_bytes = tracemalloc.get_traced_memory()
        if not was_tracing:
            tracemalloc.stop()

    cpu_pct = process.cpu_percent(interval=None)
    rss_mb = process.memory_info().rss / (1024.0 * 1024.0)

    metrics = ExecutionMetrics(
        elapsed_seconds=elapsed,
        current_memory_kb=current_bytes / 1024.0,
        peak_memory_kb=peak_bytes / 1024.0,
        cpu_percent=cpu_pct,
        rss_memory_mb=rss_mb,
    )
    return result, metrics
