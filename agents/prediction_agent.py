"""
Prediction Agent - Enhanced ML with GradientBoosting, cross-validation, and model persistence
"""

import os
import joblib
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime

from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.pipeline import Pipeline


MODEL_SAVE_PATH = "data/models/prediction_model.joblib"


class PredictionAgent:
    """
    Predicts disruptions and delays using ML.

    Upgrades over v1:
    - GradientBoosting as default (better accuracy on tabular data)
    - 5-fold cross-validation for model selection
    - 10-feature engineering (vs. 3 before)
    - Feature importance tracking
    - Model save/load with joblib
    - Performance metrics (accuracy, precision, recall, F1)
    """

    FEATURE_NAMES = [
        "distance_miles", "planned_delivery_hours",
        "cargo_weight_kg", "carrier_risk", "weather_risk",
        "is_high_season", "risk_score",
        "distance_bucket", "delivery_time_bucket", "log_weight"
    ]

    def __init__(self, model_path: Optional[str] = MODEL_SAVE_PATH):
        self.model_path = model_path
        self.pipeline: Optional[Pipeline] = None
        self.is_trained = False
        self.feature_importance_: np.ndarray = np.zeros(len(self.FEATURE_NAMES))
        self.metrics: Dict = {}
        self.selected_model_name: str = "GradientBoosting"

        # Try loading persisted model
        if model_path and os.path.exists(model_path):
            try:
                self._load_model()
                print(f"✓ Loaded persisted model from {model_path}")
            except Exception as e:
                print(f"⚠️  Could not load saved model ({e}) — will retrain")

    # ──────────────────────────────────────────────
    # Training
    # ──────────────────────────────────────────────

    def train(self, shipments_df: pd.DataFrame, disruption_rates: Optional[List[float]] = None,
              dataset_manager=None):
        """
        Train prediction model. Uses DatasetManager if available, otherwise falls
        back to feature-engineering the current shipments.

        Args:
            shipments_df: DataFrame with current simulation shipments
            disruption_rates: optional list of labels (0/1)
            dataset_manager: optional DatasetManager instance with real data
        """
        print("\n🤖 Training disruption prediction model...")

        # ── Prefer real/historical dataset if available ──
        if dataset_manager is not None:
            try:
                X_train, X_test, y_train, y_test = dataset_manager.get_train_test_split()
                if len(X_train) >= 50:
                    self._train_and_select(X_train, X_test, y_train, y_test)
                    self._save_model()
                    return
            except Exception as e:
                print(f"   ⚠️  DatasetManager training failed ({e}), falling back...")

        # ── Fallback: use simulation shipments with engineered features ──
        X, y = self._prepare_from_simulation(shipments_df, disruption_rates)
        if len(X) < 5:
            print("   ⚠️  Not enough training data — using untrained defaults")
            self.is_trained = True
            return

        from sklearn.model_selection import train_test_split
        if len(X) >= 20:
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
        else:
            X_train, X_test, y_train, y_test = X, X, y, y

        self._train_and_select(X_train, X_test, y_train, y_test)
        self._save_model()

    def _train_and_select(self, X_train, X_test, y_train, y_test):
        """Train candidate models and pick the best via CV."""
        candidates = {
            "GradientBoosting": GradientBoostingClassifier(
                n_estimators=150, learning_rate=0.05,
                max_depth=4, subsample=0.8,
                min_samples_leaf=5, random_state=42
            ),
            "RandomForest": RandomForestClassifier(
                n_estimators=100, max_depth=6,
                min_samples_leaf=3, random_state=42
            ),
            "LogisticRegression": LogisticRegression(
                C=1.0, max_iter=500, random_state=42
            ),
        }

        cv = StratifiedKFold(n_splits=min(5, max(2, len(y_train) // 4)), shuffle=True, random_state=42)
        best_score, best_name, best_model = -1, None, None

        for name, clf in candidates.items():
            try:
                pipeline = Pipeline([
                    ("scaler", StandardScaler()),
                    ("clf", clf)
                ])
                scores = cross_val_score(pipeline, X_train, y_train, cv=cv,
                                         scoring="f1_weighted", error_score=0.0)
                mean_score = float(np.mean(scores))
                print(f"   {name}: CV F1={mean_score:.3f} (±{np.std(scores):.3f})")
                if mean_score > best_score:
                    best_score, best_name, best_model = mean_score, name, pipeline
            except Exception as e:
                print(f"   ⚠️  {name} failed: {e}")

        if best_model is None:
            print("   ⚠️  All models failed — using default RandomForest")
            best_model = Pipeline([("scaler", StandardScaler()),
                                   ("clf", RandomForestClassifier(n_estimators=50, random_state=42))])
            best_name = "RandomForest"

        best_model.fit(X_train, y_train)
        self.pipeline = best_model
        self.selected_model_name = best_name
        self.is_trained = True

        # Compute metrics on held-out test set
        y_pred = best_model.predict(X_test)
        self.metrics = {
            "model_name": best_name,
            "cv_f1_score": round(best_score, 4),
            "test_accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
            "test_precision": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
            "test_recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
            "test_f1": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
            "training_samples": len(X_train),
            "trained_at": datetime.now().isoformat(),
        }

        # Feature importance
        try:
            inner_clf = best_model.named_steps["clf"]
            if hasattr(inner_clf, "feature_importances_"):
                self.feature_importance_ = inner_clf.feature_importances_
            elif hasattr(inner_clf, "coef_"):
                self.feature_importance_ = np.abs(inner_clf.coef_[0])
        except Exception:
            pass

        print(f"\n   ✓ Selected: {best_name}")
        print(f"   Accuracy: {self.metrics['test_accuracy']:.1%} | "
              f"Precision: {self.metrics['test_precision']:.1%} | "
              f"Recall: {self.metrics['test_recall']:.1%} | "
              f"F1: {self.metrics['test_f1']:.1%}")

    # ──────────────────────────────────────────────
    # Prediction
    # ──────────────────────────────────────────────

    def predict_disruption(self, shipment: Dict) -> Dict:
        """
        Predict disruption for a single shipment.

        Returns:
            has_disruption_probability, delay_estimate_hours,
            confidence, risk_level, prediction_reason
        """
        features = self._extract_features(shipment)

        if self.is_trained and self.pipeline:
            try:
                X = np.array([features])
                probs = self.pipeline.predict_proba(X)[0]
                disruption_prob = float(probs[1])
                confidence = float(np.max(probs))
            except Exception:
                disruption_prob, confidence = 0.5, 0.5
        else:
            disruption_prob, confidence = 0.5, 0.5

        delay_estimate = self._estimate_delay_hours(shipment, disruption_prob)

        risk_level = (
            "CRITICAL" if disruption_prob > 0.85 else
            "HIGH" if disruption_prob > 0.65 else
            "MEDIUM" if disruption_prob > 0.40 else
            "LOW"
        )

        return {
            "shipment_id": shipment.get("shipment_id", "UNKNOWN"),
            "has_disruption_probability": round(disruption_prob * 100, 1),  # ← % now
            "delay_estimate_hours": round(delay_estimate, 2),
            "confidence": round(confidence * 100, 1),  # ← % now
            "risk_level": risk_level,
            "timestamp": datetime.now().isoformat(),
            "prediction_reason": self._generate_reason(shipment, disruption_prob),
            "model_used": self.selected_model_name,
        }

    def predict_batch(self, shipments_df: pd.DataFrame) -> pd.DataFrame:
        """Predict disruptions for multiple shipments."""
        return pd.DataFrame([
            self.predict_disruption(row.to_dict())
            for _, row in shipments_df.iterrows()
        ])

    # ──────────────────────────────────────────────
    # Feature Extraction
    # ──────────────────────────────────────────────

    def _extract_features(self, shipment: Dict) -> List[float]:
        distance = float(shipment.get("distance_miles", 500))
        delivery_hours = float(shipment.get("planned_delivery_hours", 24))
        weight = float(shipment.get("cargo_weight_kg", 50))
        carrier_risk = float(shipment.get("carrier_risk", 0.4))
        weather_risk = float(shipment.get("weather_risk", 0.3))
        is_high_season = float(shipment.get("is_high_season", 0))
        risk_score = float(shipment.get("risk_score", 0.5))

        # Engineered
        distance_bucket = min(int(distance // 600), 4)
        delivery_bucket = min(int(delivery_hours // 24), 4)
        log_weight = float(np.log1p(weight))

        return [distance, delivery_hours, weight,
                carrier_risk, weather_risk, is_high_season,
                risk_score, distance_bucket, delivery_bucket, log_weight]

    def _estimate_delay_hours(self, shipment: Dict, prob: float) -> float:
        """Estimate expected delay in hours."""
        base = prob * 12
        dist_f = min(shipment.get("distance_miles", 0) / 4000, 1.0)
        risk_f = shipment.get("risk_score", 0.5)
        carrier_f = shipment.get("carrier_risk", 0.4)
        adjusted = base * (1 + dist_f * 0.4 + risk_f * 0.3 + carrier_f * 0.2)
        return round(min(adjusted, 48), 1)

    def _generate_reason(self, shipment: Dict, prob: float) -> str:
        reasons = []
        if shipment.get("distance_miles", 0) > 2000:
            reasons.append("long_distance_route")
        if shipment.get("risk_score", 0) > 0.7:
            reasons.append("high_risk_score")
        if shipment.get("weather_risk", 0) > 0.6:
            reasons.append("adverse_weather_zone")
        if shipment.get("carrier_risk", 0) > 0.5:
            reasons.append("high_risk_carrier_type")
        if shipment.get("is_high_season", 0):
            reasons.append("peak_season")
        if prob > 0.7:
            reasons.append("ml_pattern_match")
        return " | ".join(reasons) if reasons else "routine_monitoring"

    # ──────────────────────────────────────────────
    # Helpers
    # ──────────────────────────────────────────────

    def _prepare_from_simulation(self, df: pd.DataFrame,
                                  disruption_rates: Optional[List[float]]) -> Tuple:
        feature_rows = []
        for _, row in df.iterrows():
            feature_rows.append(self._extract_features(row.to_dict()))

        X = np.array(feature_rows, dtype=float)
        if disruption_rates and len(disruption_rates) == len(df):
            y = np.array([1 if r > 0.5 else 0 for r in disruption_rates])
        else:
            y = np.array([
                1 if (row.get("risk_score", 0.5) > 0.5) else 0
                for _, row in df.iterrows()
            ])
        return X, y

    def get_feature_importance_dict(self) -> Dict[str, float]:
        return {
            name: round(float(imp), 4)
            for name, imp in zip(self.FEATURE_NAMES, self.feature_importance_)
        }

    def _save_model(self):
        """Persist trained pipeline to disk."""
        if not self.pipeline:
            return
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump({
            "pipeline": self.pipeline,
            "metrics": self.metrics,
            "feature_importance": self.feature_importance_,
            "model_name": self.selected_model_name,
        }, self.model_path)

    def _load_model(self):
        data = joblib.load(self.model_path)
        self.pipeline = data["pipeline"]
        self.metrics = data.get("metrics", {})
        self.feature_importance_ = data.get("feature_importance", np.zeros(len(self.FEATURE_NAMES)))
        self.selected_model_name = data.get("model_name", "Unknown")
        self.is_trained = True
