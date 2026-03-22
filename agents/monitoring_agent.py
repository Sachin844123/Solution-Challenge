"""
Monitoring Agent - Detects disruptions and anomalies in supply chain
"""

import pandas as pd
from datetime import datetime
from typing import Dict, List, Tuple

class MonitoringAgent:
    """
    Monitors shipments for disruptions and anomalies
    
    Responsibilities:
    - Track shipment status
    - Detect anomalies (delays, deviations)
    - Identify risk factors
    - Alert on critical issues
    """
    
    def __init__(self):
        self.monitored_shipments = {}
        self.alerts = []
        self.anomaly_threshold = 0.7  # Risk score threshold
        
    def monitor_shipment(self, shipment: Dict) -> Dict:
        """
        Monitor a shipment for anomalies
        
        Returns: {
            'shipment_id': str,
            'status': 'normal' | 'at_risk' | 'critical',
            'risk_score': float (0-1),
            'anomalies_detected': List[str],
            'alerts': List[str]
        }
        """
        shipment_id = shipment['shipment_id']
        
        # Calculate composite risk score
        risk_score = self._calculate_risk_score(shipment)
        
        # Detect anomalies
        anomalies = self._detect_anomalies(shipment, risk_score)
        
        # Determine status
        if risk_score > 0.8:
            status = 'critical'
        elif risk_score > self.anomaly_threshold:
            status = 'at_risk'
        else:
            status = 'normal'
        
        # Generate alerts
        alerts = self._generate_alerts(shipment, anomalies, risk_score)
        
        result = {
            'shipment_id': shipment_id,
            'status': status,
            'risk_score': risk_score,
            'anomalies_detected': anomalies,
            'alerts': alerts,
            'timestamp': datetime.now().isoformat()
        }
        
        # Store for history
        self.monitored_shipments[shipment_id] = result
        
        return result
    
    def _calculate_risk_score(self, shipment: Dict) -> float:
        """
        Calculate risk score based on multiple factors
        Returns: 0-1 scale
        """
        factors = []
        
        # Factor 1: Direct risk score from shipment
        if 'risk_score' in shipment:
            factors.append(shipment['risk_score'])
        
        # Factor 2: Distance risk (longer distances = higher risk)
        if 'distance_miles' in shipment:
            distance_risk = min(shipment['distance_miles'] / 3000, 1.0)
            factors.append(distance_risk * 0.3)
        
        # Factor 3: Delivery time pressure
        if 'planned_delivery_hours' in shipment:
            time_pressure = min(shipment['planned_delivery_hours'] / 48, 1.0)
            factors.append(time_pressure * 0.2)
        
        # Calculate weighted average
        if factors:
            return sum(factors) / len(factors)
        return 0.5
    
    def _detect_anomalies(self, shipment: Dict, risk_score: float) -> List[str]:
        """Detect anomalies in shipment data"""
        anomalies = []
        
        # Anomaly 1: High inherent risk
        if risk_score > 0.7:
            anomalies.append(f"high_risk_score:{risk_score:.2f}")
        
        # Anomaly 2: Long distance
        if 'distance_miles' in shipment and shipment['distance_miles'] > 2000:
            anomalies.append(f"long_distance:{shipment['distance_miles']:.0f}_miles")
        
        # Anomaly 3: Status change
        if shipment.get('status') == 'delayed':
            anomalies.append("status_delay_detected")
        
        # Anomaly 4: Unusual route
        origin = shipment.get('origin', '')
        destination = shipment.get('destination', '')
        if origin and destination:
            distance = shipment.get('distance_miles', 0)
            if distance > 2500 and distance < 500:
                anomalies.append("unusual_route_distance")
        
        return anomalies
    
    def _generate_alerts(self, shipment: Dict, anomalies: List[str], risk_score: float) -> List[str]:
        """Generate alerts based on conditions"""
        alerts = []
        
        if risk_score > 0.8:
            alerts.append(f"CRITICAL: Shipment {shipment['shipment_id']} at critical risk level")
        
        if risk_score > 0.7:
            alerts.append(f"WARNING: Shipment {shipment['shipment_id']} requires monitoring")
        
        if len(anomalies) > 2:
            alerts.append(f"ALERT: Multiple anomalies detected for {shipment['shipment_id']}: {', '.join(anomalies[:2])}")
        
        return alerts
    
    def get_monitoring_report(self, shipment_ids: List[str] = None) -> pd.DataFrame:
        """Get monitoring report for shipments"""
        if not shipment_ids:
            data = list(self.monitored_shipments.values())
        else:
            data = [self.monitored_shipments[sid] for sid in shipment_ids if sid in self.monitored_shipments]
        
        if not data:
            return pd.DataFrame()
        
        return pd.DataFrame(data)
    
    def detect_disruption(self, shipment_id: str, disruption_type: str, severity: float) -> Dict:
        """
        Report a disruption event
        """
        alert = {
            'shipment_id': shipment_id,
            'disruption_type': disruption_type,
            'severity': severity,
            'detected_at': datetime.now().isoformat(),
            'estimated_delay_hours': severity * 8,
            'message': f"{disruption_type.replace('_', ' ').title()} detected - {severity*100:.0f}% severity"
        }
        
        self.alerts.append(alert)
        return alert
    
    def get_alerts(self) -> List[Dict]:
        """Get all alerts"""
        return self.alerts

