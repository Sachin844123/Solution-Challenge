"""
Decision Agent - Makes final decisions based on all agent inputs
"""

import pandas as pd
from typing import Dict, List
from datetime import datetime

class DecisionAgent:
    """
    Makes decisions on optimal actions
    
    Responsibilities:
    - Synthesize all agent inputs
    - Decide on rerouting actions
    - Evaluate trade-offs
    - Execute decisions
    """
    
    def __init__(self):
        self.decisions = []
        self.decision_thresholds = {
            'reroute_risk_threshold': 0.65,  # Reroute if disruption prob > 65%
            'time_savings_threshold': 1.0,    # Reroute if saves > 1 hour
            'cost_threshold': 50,              # Reroute if saves > $50
        }
        
    def make_decision(self, 
                      shipment: Dict,
                      monitoring_status: Dict,
                      disruption_prediction: Dict,
                      optimization: Dict) -> Dict:
        """
        Make final routing decision based on all inputs
        
        Returns: {
            'shipment_id': str,
            'decision': 'MAINTAIN' | 'REROUTE' | 'HOLD',
            'action': str,
            'reasoning': List[str],
            'confidence': float,
            'expected_improvement': Dict,
            'risk_level': str
        }
        """
        shipment_id = shipment['shipment_id']
        
        # Collect input signals
        risk_score = monitoring_status.get('risk_score', 0.5)
        # PredictionAgent v2 returns probabilities as % (0-100); normalise to 0-1
        raw_prob = disruption_prediction.get('has_disruption_probability', 50)
        disruption_prob = raw_prob / 100.0 if raw_prob > 1.0 else raw_prob
        raw_conf = disruption_prediction.get('confidence', 70)
        conf_scale = raw_conf / 100.0 if raw_conf > 1.0 else raw_conf
        delay_estimate = disruption_prediction.get('delay_estimate_hours', 0)
        time_savings = optimization.get('time_saved_hours', 0)
        cost_savings = optimization.get('cost_saved_dollars', 0)
        
        # Determine decision
        decision, action, reasoning, confidence = self._evaluate_decision(
            risk_score=risk_score,
            disruption_prob=disruption_prob,
            delay_estimate=delay_estimate,
            time_savings=time_savings,
            cost_savings=cost_savings,
            monitoring_status=monitoring_status,
            pred_confidence=conf_scale
        )
        
        # Calculate expected improvement
        expected_improvement = self._calculate_improvement(
            decision=decision,
            delay_estimate=delay_estimate,
            time_savings=time_savings,
            cost_savings=cost_savings,
            disruption_prob=disruption_prob
        )
        
        result = {
            'shipment_id': shipment_id,
            'origin': shipment['origin'],
            'destination': shipment['destination'],
            'decision': decision,
            'action': action,
            'reasoning': reasoning,
            'confidence': round(confidence * 100, 1),  # store as % for dashboard
            'expected_improvement': expected_improvement,
            'risk_level': monitoring_status.get('status', 'normal'),
            'disruption_probability': round(disruption_prob, 3),
            'delay_estimate_hours': round(delay_estimate, 2),
            'optimization_details': {
                'time_savings_hours': round(time_savings, 2),
                'cost_savings_dollars': round(cost_savings, 2),
            },
            'timestamp': datetime.now().isoformat(),
            'decision_id': self._generate_decision_id(shipment_id)
        }
        
        self.decisions.append(result)
        return result
    
    def _evaluate_decision(self, risk_score: float, disruption_prob: float,
                          delay_estimate: float, time_savings: float,
                          cost_savings: float, monitoring_status: Dict,
                          pred_confidence: float = 0.7) -> tuple:
        """
        Evaluate which decision to make
        Returns: (decision, action, reasoning, confidence)
        """
        reasoning = []
        confidence = pred_confidence  # start from ML prediction confidence

        # Check if we should reroute
        should_reroute = False
        
        # Signal 1: Disruption probability high
        if disruption_prob > self.decision_thresholds['reroute_risk_threshold']:
            should_reroute = True
            reasoning.append(f"High disruption risk ({disruption_prob:.0%})")
            confidence += 0.2
        
        # Signal 2: Significant time savings
        if time_savings > self.decision_thresholds['time_savings_threshold']:
            should_reroute = True
            reasoning.append(f"Significant time savings ({time_savings:.1f} hours)")
            confidence += 0.15
        
        # Signal 3: Cost benefit
        if cost_savings > self.decision_thresholds['cost_threshold']:
            should_reroute = True
            reasoning.append(f"Cost optimization (${cost_savings:.0f} savings)")
            confidence += 0.15
        
        # Signal 4: Monitoring status
        if monitoring_status.get('status') == 'critical':
            should_reroute = True
            reasoning.append("Shipment at critical risk level")
            confidence += 0.1
        
        # Make final decision
        if should_reroute and confidence > 0.6:
            decision = 'REROUTE'
            action = "Execute alternative route immediately"
            if not reasoning:
                reasoning = ["Optimal route change detected"]
        elif disruption_prob > 0.5 and time_savings > 0:
            decision = 'CONSIDER'
            action = "Monitor closely; reroute if conditions worsen"
            reasoning = ["Elevated risk with potential optimization available"]
        else:
            decision = 'MAINTAIN'
            action = "Continue on current route"
            if not reasoning:
                reasoning = ["Current plan is optimal"]
        
        # Cap confidence
        confidence = min(max(confidence, 0.5), 0.98)
        
        return decision, action, reasoning, confidence
    
    def _calculate_improvement(self, decision: str, delay_estimate: float,
                              time_savings: float, cost_savings: float,
                              disruption_prob: float) -> Dict:
        """Calculate expected improvement from decision"""
        if decision == 'REROUTE':
            improvement = {
                'delay_avoided_hours': round(min(delay_estimate, time_savings), 2),
                'cost_saved_dollars': round(cost_savings, 2),
                'risk_reduction_percent': round((disruption_prob * 0.5) * 100, 1),
                'net_benefit': round(cost_savings - (time_savings * 10), 2)  # $10/hour operational cost
            }
        else:
            improvement = {
                'delay_avoided_hours': 0.0,
                'cost_saved_dollars': 0.0,
                'risk_reduction_percent': 0.0,
                'net_benefit': 0.0
            }
        
        return improvement
    
    def _generate_decision_id(self, shipment_id: str) -> str:
        """Generate unique decision ID"""
        import random
        return f"DEC-{shipment_id}-{random.randint(1000, 9999)}"
    
    def get_decisions_report(self, status_filter: str = None) -> pd.DataFrame:
        """
        Get report of all decisions
        
        Args:
            status_filter: 'REROUTE', 'MAINTAIN', 'CONSIDER', or None for all
        """
        if not self.decisions:
            return pd.DataFrame()
        
        df = pd.DataFrame(self.decisions)
        
        if status_filter:
            df = df[df['decision'] == status_filter]
        
        return df
    
    def get_decision_summary(self) -> Dict:
        """Get summary statistics of decisions"""
        if not self.decisions:
            return {
                'total_decisions': 0,
                'reroutes': 0,
                'maintains': 0,
                'considers': 0,
                'avg_confidence': 0,
                'total_cost_saved': 0,
                'total_time_saved': 0
            }
        
        df = pd.DataFrame(self.decisions)
        
        return {
            'total_decisions': len(self.decisions),
            'reroutes': len(df[df['decision'] == 'REROUTE']),
            'maintains': len(df[df['decision'] == 'MAINTAIN']),
            'considers': len(df[df['decision'] == 'CONSIDER']),
            'avg_confidence': round(df['confidence'].mean(), 3),
            'total_cost_saved_dollars': round(
                df['optimization_details'].apply(lambda x: x['cost_savings_dollars']).sum(), 2
            ),
            'total_time_saved_hours': round(
                df['optimization_details'].apply(lambda x: x['time_savings_hours']).sum(), 2
            ),
            'reroute_success_rate': round(
                len(df[df['decision'] == 'REROUTE']) / len(df) if len(df) > 0 else 0, 3
            )
        }

