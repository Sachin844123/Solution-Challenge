"""
Optimization Agent - Finds optimal routes and solutions
"""

import pandas as pd
from typing import Dict, List, Tuple
from datetime import datetime

class OptimizationAgent:
    """
    Optimizes routes and resource allocation
    
    Responsibilities:
    - Find alternative routes
    - Calculate cost savings
    - Recommend route changes
    - Optimize overall network
    """
    
    def __init__(self, routing_engine=None):
        self.routing_engine = routing_engine
        self.optimizations = []
        
    def optimize_shipment_route(self, shipment: Dict, 
                                delay_probability: float,
                                current_location: str = None) -> Dict:
        """
        Optimize route for a specific shipment
        
        Returns: {
            'shipment_id': str,
            'current_route': str,
            'optimized_route': str,
            'time_saved_hours': float,
            'cost_saved_dollars': float,
            'disruption_risk_reduction': float,
            'recommendation': 'REROUTE' | 'MAINTAIN'
        }
        """
        if not self.routing_engine:
            return self._get_default_optimization(shipment)
        
        shipment_id = shipment['shipment_id']
        origin = shipment['origin']
        destination = shipment['destination']
        current_loc = current_location or origin
        
        # Get optimal route
        optimization = self.routing_engine.optimize_route(
            shipment_id=shipment_id,
            origin=origin,
            destination=destination,
            current_location=current_loc
        )
        
        # Calculate disruption risk reduction
        risk_reduction = self._calculate_risk_reduction(
            original_distance=optimization['original_distance_miles'],
            optimized_distance=optimization['alternative_distance_miles'],
            current_delay_prob=delay_probability
        )
        
        result = {
            'shipment_id': shipment_id,
            'origin': origin,
            'destination': destination,
            'current_route': optimization['original_route'],
            'current_eta_hours': round(optimization['original_eta_hours'], 2),
            'optimized_route': optimization['alternative_route'],
            'optimized_eta_hours': round(optimization['alternative_eta_hours'], 2),
            'time_saved_hours': round(optimization['time_saved_hours'], 2),
            'cost_saved_dollars': round(optimization['cost_saved_dollars'], 2),
            'disruption_risk_reduction': round(risk_reduction, 3),
            'recommendation': optimization['recommendation'],
            'confidence': self._calculate_confidence(optimization),
            'timestamp': datetime.now().isoformat()
        }
        
        self.optimizations.append(result)
        return result
    
    def _get_default_optimization(self, shipment: Dict) -> Dict:
        """Default optimization when routing engine unavailable"""
        return {
            'shipment_id': shipment['shipment_id'],
            'origin': shipment['origin'],
            'destination': shipment['destination'],
            'current_route': f"{shipment['origin']} -> {shipment['destination']}",
            'current_eta_hours': shipment.get('planned_delivery_hours', 0),
            'optimized_route': f"{shipment['origin']} -> {shipment['destination']}",
            'optimized_eta_hours': shipment.get('planned_delivery_hours', 0),
            'time_saved_hours': 0.0,
            'cost_saved_dollars': 0.0,
            'disruption_risk_reduction': 0.0,
            'recommendation': 'MAINTAIN',
            'confidence': 0.0,
            'timestamp': datetime.now().isoformat()
        }
    
    def _calculate_risk_reduction(self, original_distance: float, 
                                  optimized_distance: float,
                                  current_delay_prob: float) -> float:
        """
        Calculate how much disruption risk is reduced
        Returns: 0-1 scale
        """
        if original_distance == 0:
            return 0.0
        
        distance_improvement = (original_distance - optimized_distance) / original_distance
        risk_reduction = distance_improvement * current_delay_prob
        
        return max(0, min(risk_reduction, 1.0))  # Clamp to 0-1
    
    def _calculate_confidence(self, optimization: Dict) -> float:
        """Calculate confidence in optimization recommendation"""
        # Higher confidence if significant savings
        if optimization['time_saved_hours'] > 2:
            return 0.95
        elif optimization['time_saved_hours'] > 1:
            return 0.85
        elif optimization['time_saved_hours'] > 0.5:
            return 0.75
        else:
            return 0.60
    
    def optimize_batch(self, shipments: List[Dict], 
                       predictions: List[Dict]) -> pd.DataFrame:
        """
        Optimize routes for multiple shipments
        """
        optimizations = []
        
        for shipment, prediction in zip(shipments, predictions):
            opt = self.optimize_shipment_route(
                shipment=shipment,
                delay_probability=prediction.get('has_disruption_probability', 0.5)
            )
            optimizations.append(opt)
        
        return pd.DataFrame(optimizations)
    
    def get_optimization_summary(self) -> Dict:
        """Get summary of all optimizations performed"""
        if not self.optimizations:
            return {
                'total_optimizations': 0,
                'reroutes_recommended': 0,
                'total_time_saved_hours': 0,
                'total_cost_saved_dollars': 0,
                'average_risk_reduction': 0
            }
        
        df = pd.DataFrame(self.optimizations)
        
        return {
            'total_optimizations': len(self.optimizations),
            'reroutes_recommended': len(df[df['recommendation'] == 'REROUTE']),
            'total_time_saved_hours': round(df['time_saved_hours'].sum(), 2),
            'total_cost_saved_dollars': round(df['cost_saved_dollars'].sum(), 2),
            'average_risk_reduction': round(df['disruption_risk_reduction'].mean(), 3),
            'average_confidence': round(df['confidence'].mean(), 3)
        }

