"""
Forecasting Agent - 7-Day Demand & Disruption Outlook
Uses rolling averages, trend analysis, and seasonal adjustments
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional


class ForecastingAgent:
    """
    Predicts near-term supply chain demand and disruption outlook.

    Responsibilities:
    - Forecast shipment volume for next 7 days
    - Estimate expected disruption rate per day
    - Identify peak risk windows
    - Compute confidence intervals
    """

    # Seasonal disruption multipliers
    SEASONAL_FACTORS = {
        1: 1.4, 2: 1.3, 3: 1.0, 4: 0.9,
        5: 0.85, 6: 0.8, 7: 0.75, 8: 0.8,
        9: 0.9, 10: 1.0, 11: 1.2, 12: 1.5
    }

    # Day-of-week volume factors (0=Mon → 6=Sun)
    DOW_FACTORS = {0: 1.1, 1: 1.2, 2: 1.15, 3: 1.0,
                   4: 1.05, 5: 0.7, 6: 0.5}

    def __init__(self):
        self.history: List[Dict] = []
        self.baseline_volume: float = 15.0
        self.baseline_disruption_rate: float = 0.35
        self.trained: bool = False

    # ──────────────────────────────────────────────
    # Training
    # ──────────────────────────────────────────────

    def fit(self, simulation_history: List[Dict]):
        """
        Fit the forecaster from past simulation runs.

        Args:
            simulation_history: list of dicts, each with:
                'date' (str/datetime), 'volume' (int), 'disruption_rate' (float)
        """
        if not simulation_history:
            return

        vols = [h.get("volume", self.baseline_volume) for h in simulation_history]
        rates = [h.get("disruption_rate", self.baseline_disruption_rate) for h in simulation_history]

        self.baseline_volume = float(np.mean(vols))
        self.baseline_disruption_rate = float(np.mean(rates))
        self.history = simulation_history
        self.trained = True

    def update(self, volume: int, disruption_rate: float):
        """Add a new data point from the latest simulation run."""
        self.history.append({
            "date": datetime.now().strftime("%Y-%m-%d"),
            "volume": volume,
            "disruption_rate": disruption_rate
        })
        self.fit(self.history)

    # ──────────────────────────────────────────────
    # Forecasting
    # ──────────────────────────────────────────────

    def forecast(self, horizon_days: int = 7) -> Dict:
        """
        Generate horizon_days forecast.

        Returns:
            {
                'forecast': List[Dict],   per-day predictions
                'peak_risk_day': str,
                'avg_volume': float,
                'avg_disruption_rate': float,
                'high_risk_days': List[str],
                'summary': str
            }
        """
        today = datetime.now()
        forecast_days = []

        rolling_vol = self._compute_rolling(metric="volume", window=7)
        rolling_rate = self._compute_rolling(metric="disruption_rate", window=7)

        for i in range(1, horizon_days + 1):
            target_date = today + timedelta(days=i)
            month = target_date.month
            dow = target_date.weekday()

            seasonal_mult = self.SEASONAL_FACTORS.get(month, 1.0)
            dow_mult = self.DOW_FACTORS.get(dow, 1.0)

            # Volume forecast
            trend = self._compute_trend()
            pred_volume = rolling_vol * dow_mult * (1 + trend * 0.01)
            pred_volume = max(1, round(pred_volume))

            # Disruption rate forecast
            pred_rate = rolling_rate * seasonal_mult + np.random.normal(0, 0.02)
            pred_rate = float(np.clip(pred_rate, 0.05, 0.95))

            # Confidence interval  (±σ based on history variance)
            vol_std = self._compute_std(metric="volume") or (pred_volume * 0.2)
            rate_std = self._compute_std(metric="disruption_rate") or 0.05
            ci_vol = round(vol_std * 1.96, 1)
            ci_rate = round(rate_std * 1.96, 3)

            risk_level = (
                "HIGH" if pred_rate > 0.6 else
                "MEDIUM" if pred_rate > 0.4 else
                "LOW"
            )

            forecast_days.append({
                "date": target_date.strftime("%Y-%m-%d"),
                "day_name": target_date.strftime("%A"),
                "predicted_volume": pred_volume,
                "volume_ci_95": ci_vol,
                "disruption_rate": round(pred_rate * 100, 1),
                "rate_ci_95": round(ci_rate * 100, 1),
                "risk_level": risk_level,
                "seasonal_factor": round(seasonal_mult, 2),
            })

        avg_vol = np.mean([d["predicted_volume"] for d in forecast_days])
        avg_rate = np.mean([d["disruption_rate"] for d in forecast_days])
        peak = max(forecast_days, key=lambda x: x["disruption_rate"])
        high_risk_days = [d["date"] for d in forecast_days if d["risk_level"] == "HIGH"]

        summary = (
            f"Next {horizon_days} days: avg {avg_vol:.0f} shipments/day, "
            f"{avg_rate:.1f}% disruption rate. "
            f"Peak risk on {peak['day_name']} ({peak['disruption_rate']:.1f}%)."
        )

        return {
            "forecast": forecast_days,
            "peak_risk_day": peak["date"],
            "peak_risk_day_name": peak["day_name"],
            "avg_predicted_volume": round(avg_vol, 1),
            "avg_disruption_rate": round(avg_rate, 1),
            "high_risk_days": high_risk_days,
            "horizon_days": horizon_days,
            "summary": summary,
            "generated_at": datetime.now().isoformat()
        }

    # ──────────────────────────────────────────────
    # Helpers
    # ──────────────────────────────────────────────

    def _compute_rolling(self, metric: str, window: int) -> float:
        if not self.history:
            return self.baseline_volume if metric == "volume" else self.baseline_disruption_rate
        vals = [h.get(metric, 0) for h in self.history[-window:]]
        return float(np.mean(vals)) if vals else (
            self.baseline_volume if metric == "volume" else self.baseline_disruption_rate
        )

    def _compute_std(self, metric: str) -> float:
        if len(self.history) < 3:
            return 0.0
        vals = [h.get(metric, 0) for h in self.history]
        return float(np.std(vals))

    def _compute_trend(self) -> float:
        """Returns % change trend per period (positive = growing volume)."""
        if len(self.history) < 4:
            return 0.0
        vols = [h.get("volume", self.baseline_volume) for h in self.history[-6:]]
        if len(vols) < 2:
            return 0.0
        x = np.arange(len(vols), dtype=float)
        slope = np.polyfit(x, vols, 1)[0]
        return float(np.clip(slope / (np.mean(vols) + 1e-6) * 100, -20, 20))
