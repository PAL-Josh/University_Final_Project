"""
modules/analytics.py  ─  Data processing, derived metrics & health scoring.

All pure-Python / pandas logic lives here so it stays decoupled from
the UI layer.  The layout and callbacks modules import from here.
"""

import math
from typing import List, Dict, Any, Optional, Tuple
import pandas as pd


# ── Health classification ──────────────────────────────────────────────────────
SOH_THRESHOLDS = {
    "Excellent":  0.90,    # ≥ 90 %
    "Good":       0.80,    # ≥ 80 %
    "Fair":       0.70,    # ≥ 70 %
    "Poor":       0.60,    # ≥ 60 %
    "Critical":   0.00,    # < 60 %
}

SOH_COLOURS = {
    "Excellent": "#00e676",
    "Good":      "#aeea00",
    "Fair":      "#ffab40",
    "Poor":      "#ff6d00",
    "Critical":  "#d50000",
}


def classify_soh(soh: float) -> str:
    """Return a human-readable health category for a State-of-Health value (0–1)."""
    if soh >= SOH_THRESHOLDS["Excellent"]:  return "Excellent"
    if soh >= SOH_THRESHOLDS["Good"]:       return "Good"
    if soh >= SOH_THRESHOLDS["Fair"]:       return "Fair"
    if soh >= SOH_THRESHOLDS["Poor"]:       return "Poor"
    return "Critical"


def soh_colour(soh: float) -> str:
    """Return a hex colour matching the health classification."""
    return SOH_COLOURS[classify_soh(soh)]


# ── Voltage stability score ────────────────────────────────────────────────────
def voltage_stability_score(voltage_oc: float, voltage_under_load: float) -> float:
    """
    Compute voltage stability 0–100.
    A smaller voltage sag (difference) means better stability.
    Calibrated so ≤ 0.10 V sag → 100, ≥ 0.80 V sag → 0.
    """
    sag = max(0.0, voltage_oc - voltage_under_load)
    score = max(0.0, 100.0 * (1.0 - sag / 0.80))
    return round(score, 1)


# ── Remaining life estimate ────────────────────────────────────────────────────
def estimate_remaining_cycles(
    current_soh: float,
    current_cycle: int,
    eol_soh: float = 0.80,
) -> Optional[int]:
    """
    Linear extrapolation of remaining cycles until End-of-Life (default 80 % SOH).
    Returns None if already at or below EOL, or if degradation rate is unknown.
    """
    if current_soh <= eol_soh:
        return 0
    if current_cycle <= 1:
        return None

    # Approximate degradation per cycle (very rough linear model)
    degradation_per_cycle = (1.0 - current_soh) / max(1, current_cycle)
    if degradation_per_cycle <= 0:
        return None

    remaining_soh_headroom = current_soh - eol_soh
    return int(remaining_soh_headroom / degradation_per_cycle)


# ── Summary statistics for one battery ────────────────────────────────────────
def compute_battery_summary(readings: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Given all readings for one battery, return a summary dict used by
    the battery icon and KPI cards.
    """
    if not readings:
        return {}

    latest = readings[-1]
    first  = readings[0]

    df = pd.DataFrame(readings)

    avg_temp     = round(df["temperature_c"].mean(), 1)
    max_temp     = round(df["temperature_c"].max(), 1)
    avg_soh      = round(df["state_of_health"].mean(), 4)
    trend_soh    = round(df["state_of_health"].iloc[-1] - df["state_of_health"].iloc[0], 4)

    vstab = voltage_stability_score(
        latest["voltage_oc"],
        latest["voltage_under_load"],
    )

    remaining = estimate_remaining_cycles(
        latest["state_of_health"],
        latest["cycle_count"],
    )

    return {
        "latest_soh":              round(latest["state_of_health"] * 100, 1),
        "health_label":            classify_soh(latest["state_of_health"]),
        "health_colour":           soh_colour(latest["state_of_health"]),
        "current_capacity_mah":    round(latest["capacity_mah"], 0),
        "cycle_count":             latest["cycle_count"],
        "voltage_oc":              latest["voltage_oc"],
        "voltage_under_load":      latest["voltage_under_load"],
        "internal_resistance_mohm": latest["internal_resistance_mohm"],
        "voltage_stability_score": vstab,
        "avg_temperature_c":       avg_temp,
        "max_temperature_c":       max_temp,
        "soh_trend":               trend_soh,
        "estimated_cycles_remaining": remaining,
        "total_readings":          len(readings),
        "first_reading_date":      first["timestamp"][:10],
        "latest_reading_date":     latest["timestamp"][:10],
    }


# ── DataFrame helpers ──────────────────────────────────────────────────────────
def readings_to_dataframe(readings: List[Dict[str, Any]]) -> pd.DataFrame:
    """Convert a list of reading dicts to a typed pandas DataFrame."""
    if not readings:
        return pd.DataFrame()

    df = pd.DataFrame(readings)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["soh_pct"]   = (df["state_of_health"] * 100).round(2)
    df["voltage_stability"] = df.apply(
        lambda r: voltage_stability_score(r["voltage_oc"], r["voltage_under_load"]),
        axis=1,
    )
    return df


def get_fleet_summary(all_readings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Group all readings by battery_id and return one summary dict per battery.
    """
    df = pd.DataFrame(all_readings)
    if df.empty:
        return []

    summaries = []
    for bat_id, group in df.groupby("battery_id"):
        rows = group.sort_values("timestamp").to_dict("records")
        summary = compute_battery_summary(rows)
        summary["battery_id"] = bat_id
        summary["label"]      = rows[0].get("label", bat_id)
        summary["chemistry"]  = rows[0].get("chemistry", "Unknown")
        summary["nominal_capacity_mah"] = rows[0].get("nominal_capacity_mah", 0)
        summaries.append(summary)

    return summaries
