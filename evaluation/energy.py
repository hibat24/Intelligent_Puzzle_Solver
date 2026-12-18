"""Estimated energy consumption and carbon emissions tracking using CodeCarbon."""

from dataclasses import dataclass
from typing import Any, Callable

from codecarbon import OfflineEmissionsTracker

from evaluation.metrics import ExecutionMetrics, measure_execution


@dataclass
class EnergyReport:
    """Estimated energy and CO2 emissions report (distinct from direct hardware metering)."""

    estimated_energy_kwh: float
    estimated_cpu_energy_kwh: float
    estimated_ram_energy_kwh: float
    estimated_emissions_kg: float
    estimated_emissions_g: float
    tracking_mode: str
    estimation_method: str


def measure_with_energy(
    fn: Callable[..., Any],
    *args: Any,
    country_iso_code: str = "MAR",
    **kwargs: Any,
) -> tuple[Any, ExecutionMetrics, EnergyReport]:
    """Run fn while measuring computational metrics and CodeCarbon estimated energy/CO2."""
    tracker = None
    tracking_error = ""

    try:
        tracker = OfflineEmissionsTracker(
            country_iso_code=country_iso_code,
            output_methods=[],
            allow_multiple_runs=True,
            log_level="critical",
            measure_power_secs=1,
        )
        tracker.start()
    except Exception as exc:
        tracker = None
        tracking_error = str(exc)

    result, metrics = measure_execution(fn, *args, **kwargs)

    if tracker is not None:
        try:
            emissions_kg = tracker.stop()
            data = tracker.final_emissions_data
            total_kwh = float(getattr(data, "energy_consumed", 0.0) or 0.0)
            cpu_kwh = float(getattr(data, "cpu_energy", 0.0) or 0.0)
            ram_kwh = float(getattr(data, "ram_energy", 0.0) or 0.0)
            co2_kg = float(emissions_kg or 0.0)
            mode = str(getattr(data, "tracking_mode", "machine"))
            report = EnergyReport(
                estimated_energy_kwh=total_kwh,
                estimated_cpu_energy_kwh=cpu_kwh,
                estimated_ram_energy_kwh=ram_kwh,
                estimated_emissions_kg=co2_kg,
                estimated_emissions_g=co2_kg * 1000.0,
                tracking_mode=mode,
                estimation_method=(
                    f"CodeCarbon Offline ({country_iso_code}, {mode} TDP/hardware model; "
                    "software estimate, not direct physical wattmeter measurement)"
                ),
            )
            return result, metrics, report
        except Exception as exc:
            tracking_error = str(exc)

    fallback_note = f"Estimation unavailable ({tracking_error})" if tracking_error else "Estimation unavailable"
    return (
        result,
        metrics,
        EnergyReport(
            estimated_energy_kwh=0.0,
            estimated_cpu_energy_kwh=0.0,
            estimated_ram_energy_kwh=0.0,
            estimated_emissions_kg=0.0,
            estimated_emissions_g=0.0,
            tracking_mode="unavailable",
            estimation_method=fallback_note,
        ),
    )
