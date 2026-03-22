"""
Monitoring Agent - Real-time anomaly detection using Isolation Forest
Enhanced with multi-factor risk scoring and unsupervised ML
"""

import numpy as np
import pandas as pd
from datetime import datetime
from typing import Dict, List

from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


class MonitoringAgent:
    """
    Monitors shipments for disruptions and anomalies.

    Enhancements over v1:
    - Isolation Forest for unsupervised anomaly detection
    - Anomaly score kept as a continuous float (not just binary)
    - Multi-factor risk scoring with configurable weights
    - Alert history tracking
    """

    RISK_WEIGHTS = {
        "base_risk_score": 0.35,
        "distance_risk": 0.20,
        "time_pressure": 0.15,
        "carrier_risk": 0.15,
        "weather_risk": 0.10,
        "weight_risk": 0.05,
    }

    def __init__(self):
        self.monitored_shipments: Dict = {}
        self.alerts: List[Dict] = []
        self.anomaly_threshold: float = 0.70

        # Isolation Forest for unsupervised anomaly detection
        self.iso_forest = IsolationForest(
            n_estimators=100, contamination=0.15,
            random_state=42, n_jobs=-1
        )
        self.scaler = StandardScaler()
        self._iso_trained = False
        self._training_buffer: List[List[float]] = []

    # ──────────────────────────────────────────────
    # Isolation Forest training (lazy / incremental)
    # ──────────────────────────────────────────────

    def _maybe_train_iso(self, feature_vec: List[float]):
        """Buffer features, train once we have enough samples."""
        self._training_buffer.append(feature_vec)
        if not self._iso_trained and len(self._training_buffer) >= 10:
            X = np.array(self._training_buffer, dtype=float)
            X_scaled = self.scaler.fit_transform(X)
            self.iso_forest.fit(X_scaled)
            self._iso_trained = True

    def _get_anomaly_score(self, feature_vec: List[float]) -> float:
        """
        Returns anomaly score in [0, 1] where 1 = very abnormal.
        """
        if not self._iso_trained:
            return 0.5
        X = np.array([feature_vec], dtype=float)
        X_scaled = self.scaler.transform(X)
        # score_samples returns negative; more negative = more anomalous
        raw = float(self.iso_forest.score_samples(X_scaled)[0])
        # Map [-0.5 .. 0] → [1 .. 0] (higher = more anomalous in our convention)
        normalized = float(np.clip(1.0 - (raw + 0.5) / 0.5, 0.0, 1.0))
        return round(normalized, 3)

    # ──────────────────────────────────────────────
    # Core monitoring
    # ──────────────────────────────────────────────

    def monitor_shipment(self, shipment: Dict) -> Dict:
        """
        Monitor a shipment for anomalies.

        Returns enriched dict with:
            status, risk_score, anomaly_score, anomalies_detected, alerts
        """
        shipment_id = shipment.get("shipment_id", "UNKNOWN")
        feature_vec = self._build_feature_vec(shipment)

        # Update Isolation Forest lazily
        self._maybe_train_iso(feature_vec)
        anomaly_score = self._get_anomaly_score(feature_vec)

        # Weighted risk score
        risk_score = self._calculate_risk_score(shipment)

        # Combine ML anomaly signal with rule-based risk
        combined_risk = risk_score * 0.7 + anomaly_score * 0.3

        anomalies = self._detect_anomalies(shipment, combined_risk, anomaly_score)

        if combined_risk > 0.85:
            status = "critical"
        elif combined_risk > self.anomaly_threshold:
            status = "at_risk"
        else:
            status = "normal"

        alerts = self._generate_alerts(shipment_id, anomalies, combined_risk)

        result = {
            "shipment_id": shipment_id,
            "status": status,
            "risk_score": round(combined_risk, 3),
            "base_risk_score": round(risk_score, 3),
            "anomaly_score": round(anomaly_score, 3),
            "anomalies_detected": anomalies,
            "alerts": alerts,
            "timestamp": datetime.now().isoformat(),
        }

        self.monitored_shipments[shipment_id] = result
        return result

    # ──────────────────────────────────────────────
    # Risk & Anomaly
    # ──────────────────────────────────────────────

    def _build_feature_vec(self, s: Dict) -> List[float]:
        return [
            float(s.get("distance_miles", 0)),
            float(s.get("planned_delivery_hours", 24)),
            float(s.get("risk_score", 0.5)),
            float(s.get("cargo_weight_kg", 50)),
            float(s.get("carrier_risk", 0.4)),
            float(s.get("weather_risk", 0.3)),
        ]

    def _calculate_risk_score(self, s: Dict) -> float:
        """Weighted multi-factor risk score."""
        base = float(s.get("risk_score", 0.5))
        dist_risk = min(float(s.get("distance_miles", 0)) / 4000, 1.0)
        time_p = min(float(s.get("planned_delivery_hours", 0)) / 72, 1.0)
        carrier_r = float(s.get("carrier_risk", 0.4))
        weather_r = float(s.get("weather_risk", 0.3))
        weight_r = min(np.log1p(float(s.get("cargo_weight_kg", 50))) / 10, 1.0)

        score = (
            self.RISK_WEIGHTS["base_risk_score"] * base +
            self.RISK_WEIGHTS["distance_risk"] * dist_risk +
            self.RISK_WEIGHTS["time_pressure"] * time_p +
            self.RISK_WEIGHTS["carrier_risk"] * carrier_r +
            self.RISK_WEIGHTS["weather_risk"] * weather_r +
            self.RISK_WEIGHTS["weight_risk"] * weight_r
        )
        return round(float(np.clip(score, 0, 1)), 3)

    def _detect_anomalies(self, s: Dict, risk: float, anomaly_score: float) -> List[str]:
        anomalies = []
        if risk > 0.75:
            anomalies.append(f"high_composite_risk:{risk:.2f}")
        if anomaly_score > 0.70:
            anomalies.append(f"ml_anomaly_detected:{anomaly_score:.2f}")
        if s.get("distance_miles", 0) > 2500:
            anomalies.append(f"long_distance:{s['distance_miles']:.0f}mi")
        if s.get("status") == "delayed":
            anomalies.append("status_delay")
        if s.get("weather_risk", 0) > 0.65:
            anomalies.append("adverse_weather")
        if s.get("carrier_risk", 0) > 0.55:
            anomalies.append("high_risk_carrier")
        if s.get("cargo_weight_kg", 0) > 2000:
            anomalies.append(f"heavy_cargo:{s['cargo_weight_kg']:.0f}kg")
        return anomalies

    def _generate_alerts(self, shipment_id: str, anomalies: List[str], risk: float) -> List[str]:
        alerts = []
        if risk > 0.85:
            alerts.append(f"🚨 CRITICAL: {shipment_id} at critical risk ({risk:.0%})")
        elif risk > 0.70:
            alerts.append(f"⚠️  WARNING: {shipment_id} elevated risk ({risk:.0%})")
        if any("ml_anomaly" in a for a in anomalies):
            alerts.append(f"🤖 ML: Isolation Forest flagged {shipment_id} as anomalous")
        if len(anomalies) > 3:
            alerts.append(f"📣 ALERT: {len(anomalies)} anomalies on {shipment_id}")
        return alerts

    # ──────────────────────────────────────────────
    # Disruption reporting
    # ──────────────────────────────────────────────

    def detect_disruption(self, shipment_id: str, disruption_type: str, severity: float) -> Dict:
        alert = {
            "shipment_id": shipment_id,
            "disruption_type": disruption_type,
            "severity": severity,
            "detected_at": datetime.now().isoformat(),
            "estimated_delay_hours": severity * 12,
            "message": f"{disruption_type.replace('_', ' ').title()} — {severity*100:.0f}% severity",
        }
        self.alerts.append(alert)
        return alert

    # ──────────────────────────────────────────────
    # Reports
    # ──────────────────────────────────────────────

    def get_monitoring_report(self, shipment_ids: List[str] = None) -> pd.DataFrame:
        data = (
            [self.monitored_shipments[sid] for sid in shipment_ids
             if sid in self.monitored_shipments]
            if shipment_ids else list(self.monitored_shipments.values())
        )
        return pd.DataFrame(data) if data else pd.DataFrame()

    def get_alerts(self) -> List[Dict]:
        return self.alerts
