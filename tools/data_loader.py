"""
Data Loader & Dataset Manager for SCOP AI-ML Project
Supports real CSV datasets (DataCo, Olist, USAID) or synthetic fallback
"""

import pandas as pd
import numpy as np
import os
import random
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional

# ─────────────────────────────────────────────
# Column mapping for supported public datasets
# ─────────────────────────────────────────────
DATASET_SCHEMAS = {
    "dataco": {
        "required_cols": ["Days for shipping (real)", "Days for shipment (scheduled)",
                          "Benefit per order", "Sales per customer",
                          "Late_delivery_risk", "Order Region", "Shipping Mode"],
        "label_col": "Late_delivery_risk",
        "feature_map": {
            "distance_miles": "Days for shipping (real)",  # proxy
            "planned_delivery_hours": "Days for shipment (scheduled)",
            "risk_score": "Benefit per order",
        }
    },
    "usaid": {
        "required_cols": ["Weight (Kilograms)", "Freight Cost (USD)", "Line Item Quantity",
                          "Country", "Shipment Mode"],
        "label_col": None,  # No explicit label — we derive it
    },
    "generic": {
        "required_cols": ["distance_miles", "planned_delivery_hours", "risk_score"],
        "label_col": "disruption",
    }
}

CARRIER_TYPES = ["road", "air", "rail", "sea"]
CARGO_CATEGORIES = ["electronics", "perishables", "automotive", "textiles", "chemicals", "pharmaceuticals"]
WEATHER_ZONES = ["sunny", "rainy", "snowy", "foggy", "storm_prone"]
SEASONS = ["spring", "summer", "autumn", "winter"]


class DatasetManager:
    """
    Manages loading and preprocessing supply chain datasets.
    Supports:
      - DataCo SMART Supply Chain CSV  (Kaggle)
      - USAID Shipment Pricing CSV     (Kaggle)
      - Generic CSV                    (any with matching cols)
      - Synthetic fallback             (auto-generated, realistic)
    """

    def __init__(self, raw_data_dir: str = "data/raw"):
        self.raw_data_dir = raw_data_dir
        self.dataset_type: Optional[str] = None
        self.df: Optional[pd.DataFrame] = None

    # ──────────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────────

    def load(self) -> pd.DataFrame:
        """Load the best available dataset. Falls back to synthetic."""
        csv_path = self._detect_csv()
        if csv_path:
            print(f"📂 Found dataset: {csv_path}")
            df = self._load_csv(csv_path)
            if df is not None:
                self.df = df
                return df

        print("⚠️  No real dataset found — generating rich synthetic data...")
        self.df = self._generate_synthetic(n=500)
        return self.df

    def get_train_test_split(self, test_size: float = 0.2, random_state: int = 42):
        """Return (X_train, X_test, y_train, y_test) from loaded dataset."""
        if self.df is None:
            self.load()

        feature_cols = self._get_feature_cols()
        label_col = "disruption"

        X = self.df[feature_cols].fillna(0).values
        y = self.df[label_col].values

        from sklearn.model_selection import train_test_split
        return train_test_split(X, y, test_size=test_size, random_state=random_state)

    def get_feature_names(self) -> List[str]:
        return self._get_feature_cols()

    def get_df(self) -> pd.DataFrame:
        if self.df is None:
            self.load()
        return self.df

    # ──────────────────────────────────────────────
    # CSV Detection
    # ──────────────────────────────────────────────

    def _detect_csv(self) -> Optional[str]:
        """Detect any CSV in data/raw/"""
        if not os.path.isdir(self.raw_data_dir):
            return None
        for fname in os.listdir(self.raw_data_dir):
            if fname.endswith(".csv") and not fname.endswith("_SAMPLE.csv"):
                full = os.path.join(self.raw_data_dir, fname)
                if os.path.getsize(full) > 1000:  # skip tiny samples
                    return full
        return None

    def _load_csv(self, path: str) -> Optional[pd.DataFrame]:
        """Load and normalise a CSV into our standard schema."""
        try:
            raw = pd.read_csv(path, encoding="latin1", low_memory=False)
        except Exception as e:
            print(f"   ⚠️  Could not read CSV: {e}")
            return None

        cols_lower = {c.lower() for c in raw.columns}

        # ── DataCo detection ──
        if "late_delivery_risk" in cols_lower:
            return self._normalise_dataco(raw)

        # ── USAID detection ──
        if "freight cost (usd)" in cols_lower or "weight (kilograms)" in cols_lower:
            return self._normalise_usaid(raw)

        # ── Generic detection ──
        if "distance_miles" in cols_lower and "risk_score" in cols_lower:
            self.dataset_type = "generic"
            raw.columns = [c.lower().replace(" ", "_") for c in raw.columns]
            if "disruption" not in raw.columns:
                raw["disruption"] = (raw["risk_score"] > 0.5).astype(int)
            return self._add_engineered_features(raw)

        print("   ⚠️  Unrecognised CSV format — using synthetic data")
        return None

    # ──────────────────────────────────────────────
    # DataCo Normalisation
    # ──────────────────────────────────────────────

    def _normalise_dataco(self, raw: pd.DataFrame) -> pd.DataFrame:
        """Map DataCo columns → standard schema."""
        self.dataset_type = "dataco"
        col_map = {c.lower().replace(" ", "_"): c for c in raw.columns}

        def gc(key: str, default=0):
            """Get column by partial lowercase match."""
            for k, v in col_map.items():
                if key in k:
                    return raw[v]
            return pd.Series([default] * len(raw))

        df = pd.DataFrame()
        days_real = pd.to_numeric(gc("days_for_shipping_(real)"), errors="coerce").fillna(3)
        days_plan = pd.to_numeric(gc("days_for_shipment_(scheduled)"), errors="coerce").fillna(3)

        df["distance_miles"] = (days_real * 500).clip(100, 5000)
        df["planned_delivery_hours"] = days_plan * 24
        df["actual_delivery_hours"] = days_real * 24

        benefit = pd.to_numeric(gc("benefit_per_order"), errors="coerce").fillna(0)
        df["risk_score"] = ((benefit - benefit.min()) /
                            (benefit.max() - benefit.min() + 1e-6)).clip(0, 1)

        # shipping mode → carrier_type
        mode_col = gc("shipping_mode").astype(str).str.lower()
        mode_map = {"standard class": "road", "second class": "rail",
                    "first class": "air", "same day": "air"}
        df["carrier_type"] = mode_col.map(lambda x: next((v for k, v in mode_map.items() if k in x), "road"))

        df["cargo_category"] = gc("category_name").astype(str).apply(
            lambda x: "electronics" if "elec" in x.lower()
            else "textiles" if "cloth" in x.lower() or "apparel" in x.lower()
            else "perishables" if "food" in x.lower()
            else random.choice(CARGO_CATEGORIES)
        )
        df["cargo_weight_kg"] = pd.to_numeric(gc("order_item_quantity"), errors="coerce").fillna(10) * 2.5
        df["weather_risk"] = np.random.uniform(0.0, 1.0, len(df))
        df["is_high_season"] = (df["planned_delivery_hours"] > 72).astype(int)
        df["carrier_risk"] = df["carrier_type"].map(
            {"road": 0.4, "rail": 0.2, "air": 0.15, "sea": 0.6}
        ).fillna(0.4)

        # label
        late_risk = gc("late_delivery_risk")
        df["disruption"] = pd.to_numeric(late_risk, errors="coerce").fillna(0).astype(int)

        df = self._add_engineered_features(df)
        print(f"   ✓ DataCo dataset loaded: {len(df)} rows | {df['disruption'].mean():.1%} disruption rate")
        return df

    # ──────────────────────────────────────────────
    # USAID Normalisation
    # ──────────────────────────────────────────────

    def _normalise_usaid(self, raw: pd.DataFrame) -> pd.DataFrame:
        """Map USAID Shipment Pricing columns → standard schema."""
        self.dataset_type = "usaid"
        raw.columns = [c.strip() for c in raw.columns]

        df = pd.DataFrame()
        weight = pd.to_numeric(raw.get("Weight (Kilograms)", pd.Series([50] * len(raw))),
                               errors="coerce").fillna(50)
        freight = pd.to_numeric(raw.get("Freight Cost (USD)", pd.Series([500] * len(raw))),
                                errors="coerce").fillna(500)
        qty = pd.to_numeric(raw.get("Line Item Quantity", pd.Series([100] * len(raw))),
                            errors="coerce").fillna(100)

        df["distance_miles"] = (freight / 0.5).clip(100, 5000)
        df["planned_delivery_hours"] = (weight / 10 + 24).clip(12, 168)
        df["cargo_weight_kg"] = weight
        df["risk_score"] = np.random.uniform(0.1, 0.9, len(df))
        df["carrier_type"] = raw.get("Shipment Mode", pd.Series(["road"] * len(raw))).fillna("road").str.lower().apply(
            lambda x: "air" if "air" in x else "sea" if "sea" in x else "road"
        )
        df["cargo_category"] = "pharmaceuticals"
        df["weather_risk"] = np.random.uniform(0.0, 1.0, len(df))
        df["is_high_season"] = np.random.randint(0, 2, len(df))
        df["carrier_risk"] = df["carrier_type"].map(
            {"road": 0.4, "rail": 0.2, "air": 0.15, "sea": 0.6}
        ).fillna(0.4)

        # Derive label: if weight > 1000 kg OR freight > $2000 → higher disruption chance
        df["disruption"] = ((weight > 1000) | (freight > 2000)).astype(int)
        df["disruption"] = df.apply(
            lambda r: 1 if random.random() < (r["risk_score"] * 0.6 + 0.2) else r["disruption"], axis=1
        )

        df = self._add_engineered_features(df)
        print(f"   ✓ USAID dataset loaded: {len(df)} rows | {df['disruption'].mean():.1%} disruption rate")
        return df

    # ──────────────────────────────────────────────
    # Synthetic Dataset
    # ──────────────────────────────────────────────

    def _generate_synthetic(self, n: int = 500) -> pd.DataFrame:
        """Generate realistic synthetic supply chain training data."""
        np.random.seed(42)
        random.seed(42)

        start_date = datetime(2023, 1, 1)
        records = []

        for i in range(n):
            carrier = random.choice(CARRIER_TYPES)
            cargo = random.choice(CARGO_CATEGORIES)
            weather_zone = random.choice(WEATHER_ZONES)
            day_offset = random.randint(0, 364)
            ship_date = start_date + timedelta(days=day_offset)
            month = ship_date.month
            season = (
                "winter" if month in [12, 1, 2] else
                "spring" if month in [3, 4, 5] else
                "summer" if month in [6, 7, 8] else "autumn"
            )

            distance = np.random.lognormal(mean=6.5, sigma=0.8)
            distance = float(np.clip(distance, 100, 4500))

            carrier_base_speed = {"road": 55, "air": 400, "rail": 80, "sea": 20}[carrier]
            planned_hours = (distance / carrier_base_speed) + np.random.normal(0, 2)
            planned_hours = float(max(4, planned_hours))

            cargo_weight = float(np.random.lognormal(4, 1.2))
            cargo_weight = float(np.clip(cargo_weight, 5, 5000))

            carrier_risk = {"road": 0.40, "rail": 0.20, "air": 0.15, "sea": 0.60}[carrier]
            cargo_risk = {
                "electronics": 0.6, "perishables": 0.8, "automotive": 0.3,
                "textiles": 0.2, "chemicals": 0.7, "pharmaceuticals": 0.5
            }[cargo]
            weather_risk = {"sunny": 0.05, "rainy": 0.4, "snowy": 0.6, "foggy": 0.3, "storm_prone": 0.75}[weather_zone]
            season_risk = {"spring": 0.25, "summer": 0.2, "autumn": 0.3, "winter": 0.55}[season]

            raw_risk = (
                carrier_risk * 0.3 +
                cargo_risk * 0.25 +
                weather_risk * 0.25 +
                season_risk * 0.2 +
                min(distance / 5000, 1.0) * 0.1 +
                np.random.normal(0, 0.05)
            )
            risk_score = float(np.clip(raw_risk, 0.05, 0.95))
            disruption = int(random.random() < risk_score)

            records.append({
                "shipment_date": ship_date.strftime("%Y-%m-%d"),
                "distance_miles": round(distance, 1),
                "planned_delivery_hours": round(planned_hours, 1),
                "cargo_weight_kg": round(cargo_weight, 1),
                "carrier_type": carrier,
                "cargo_category": cargo,
                "weather_zone": weather_zone,
                "season": season,
                "weather_risk": round(weather_risk, 3),
                "carrier_risk": round(carrier_risk, 3),
                "is_high_season": 1 if season == "winter" else 0,
                "risk_score": round(risk_score, 3),
                "disruption": disruption,
            })

        df = pd.DataFrame(records)
        df = self._add_engineered_features(df)
        print(f"   ✓ Synthetic dataset: {len(df)} rows | {df['disruption'].mean():.1%} disruption rate")
        return df

    # ──────────────────────────────────────────────
    # Feature Engineering
    # ──────────────────────────────────────────────

    def _add_engineered_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add derived features for better ML performance."""
        df = df.copy()

        # distance bucket
        df["distance_bucket"] = pd.cut(
            df["distance_miles"].fillna(500),
            bins=[0, 300, 800, 1500, 3000, 999999],
            labels=[0, 1, 2, 3, 4]
        ).astype(float)

        # delivery time bucket
        df["delivery_time_bucket"] = pd.cut(
            df["planned_delivery_hours"].fillna(24),
            bins=[0, 12, 24, 48, 96, 999999],
            labels=[0, 1, 2, 3, 4]
        ).astype(float)

        # cargo weight log (handles skewness)
        if "cargo_weight_kg" in df.columns:
            df["log_weight"] = np.log1p(df["cargo_weight_kg"].fillna(50))
        else:
            df["log_weight"] = np.log1p(50)
            df["cargo_weight_kg"] = 50

        # carrier risk encoding (if not already present)
        if "carrier_risk" not in df.columns:
            ct = df.get("carrier_type", pd.Series(["road"] * len(df)))
            df["carrier_risk"] = ct.map(
                {"road": 0.4, "rail": 0.2, "air": 0.15, "sea": 0.6}
            ).fillna(0.4)

        if "weather_risk" not in df.columns:
            df["weather_risk"] = np.random.uniform(0.1, 0.7, len(df))

        if "is_high_season" not in df.columns:
            df["is_high_season"] = 0

        return df

    def _get_feature_cols(self) -> List[str]:
        return [
            "distance_miles", "planned_delivery_hours",
            "cargo_weight_kg", "carrier_risk", "weather_risk",
            "is_high_season", "risk_score",
            "distance_bucket", "delivery_time_bucket", "log_weight"
        ]
