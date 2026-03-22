"""
Prediction Agent - Predicts disruptions and delays using simple ML
"""

import pandas as pd
import numpy as np
from typing import Dict, List
from sklearn.ensemble import RandomForestClassifier
from datetime import datetime

class PredictionAgent:
    """
    Predicts disruptions and delays
    
    Uses a simple Random Forest classifier trained on historical patterns
    Responsibilities:
    - Predict delay probability
    - Estimate delay duration
    - Assess disruption likelihood
    """
    
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=50, max_depth=5, random_state=42)
        self.is_trained = False
        self.feature_names = [
            'distance_miles', 'planned_delivery_hours', 'risk_score'
        ]
        
    def train(self, shipments_df: pd.DataFrame, disruption_rates: List[float]):
        """
        Train prediction model on historical data
        
        Args:
            shipments_df: DataFrame with shipment features
            disruption_rates: List of historical disruption rates (0-1)
        """
        if len(shipments_df) < 5:
            print("Warning: Not enough training data. Using default model.")
            self.is_trained = True
            return
        
        # Prepare features
        X = shipments_df[self.feature_names].fillna(0).values
        
        # Create target based on disruption rates or use synthetic data
        if disruption_rates and len(disruption_rates) == len(shipments_df):
            y = [1 if rate > 0.5 else 0 for rate in disruption_rates]
        else:
            # Synthetic target: higher distance and risk = more likely to have disruption
            y = []
            for idx, row in shipments_df.iterrows():
                disruption_probability = (
                    row['distance_miles'] / 3000 * 0.4 +
                    row['risk_score'] * 0.6
                )
                y.append(1 if disruption_probability > 0.5 else 0)
        
        try:
            self.model.fit(X, y)
            self.is_trained = True
            print(f"✓ Prediction model trained on {len(shipments_df)} samples")
        except Exception as e:
            print(f"Training warning: {e}")
            self.is_trained = True
    
    def predict_disruption(self, shipment: Dict) -> Dict:
        """
        Predict whether a shipment will experience disruption
        
        Returns: {
            'shipment_id': str,
            'has_disruption_probability': float (0-1),
            'delay_estimate_hours': float,
            'confidence': float (0-1),
            'risk_level': 'low' | 'medium' | 'high'
        }
        """
        shipment_id = shipment['shipment_id']
        
        # Extract features
        features = self._extract_features(shipment)
        
        # Make prediction
        if self.is_trained:
            try:
                X = np.array([features])
                disruption_prob = self.model.predict_proba(X)[0][1]
                confidence = float(np.max(self.model.predict_proba(X)[0]))
            except:
                disruption_prob = 0.5
                confidence = 0.5
        else:
            disruption_prob = 0.5
            confidence = 0.5
        
        # Estimate delay
        delay_estimate = self._estimate_delay_hours(shipment, disruption_prob)
        
        # Determine risk level
        if disruption_prob > 0.7:
            risk_level = 'high'
        elif disruption_prob > 0.4:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        result = {
            'shipment_id': shipment_id,
            'has_disruption_probability': round(disruption_prob, 3),
            'delay_estimate_hours': round(delay_estimate, 2),
            'confidence': round(confidence, 3),
            'risk_level': risk_level,
            'timestamp': datetime.now().isoformat(),
            'prediction_reason': self._generate_reason(shipment, disruption_prob)
        }
        
        return result
    
    def _extract_features(self, shipment: Dict) -> List[float]:
        """Extract features for prediction"""
        distance = shipment.get('distance_miles', 0)
        delivery_hours = shipment.get('planned_delivery_hours', 0)
        risk_score = shipment.get('risk_score', 0.5)
        
        return [distance, delivery_hours, risk_score]
    
    def _estimate_delay_hours(self, shipment: Dict, disruption_prob: float) -> float:
        """Estimate expected delay in hours"""
        base_delay = disruption_prob * 8  # 0-8 hours
        
        # Adjust based on shipment characteristics
        distance_factor = min(shipment.get('distance_miles', 0) / 3000, 1.0)
        risk_factor = shipment.get('risk_score', 0.5)
        
        adjusted_delay = base_delay * (1 + distance_factor * 0.3 + risk_factor * 0.2)
        
        return min(adjusted_delay, 24)  # Cap at 24 hours
    
    def _generate_reason(self, shipment: Dict, disruption_prob: float) -> str:
        """Generate human-readable reason for prediction"""
        reasons = []
        
        if shipment.get('distance_miles', 0) > 2000:
            reasons.append("long_distance")
        
        if shipment.get('risk_score', 0) > 0.7:
            reasons.append("high_risk_score")
        
        if disruption_prob > 0.7:
            reasons.append("pattern_match")
        
        if not reasons:
            reasons.append("routine_monitoring")
        
        return " | ".join(reasons)
    
    def predict_batch(self, shipments_df: pd.DataFrame) -> pd.DataFrame:
        """Predict disruptions for multiple shipments"""
        predictions = []
        
        for idx, row in shipments_df.iterrows():
            pred = self.predict_disruption(row.to_dict())
            predictions.append(pred)
        
        return pd.DataFrame(predictions)

