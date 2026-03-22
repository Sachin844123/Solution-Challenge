"""
Simulation Tools for Supply Chain Optimization MVP
Handles data generation, routing, and disruption simulation
"""

import pandas as pd
import networkx as nx
import random
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import math

class SupplyChainSimulator:
    """Main simulator for supply chain operations"""
    
    def __init__(self):
        self.graph = self._create_network()
        self.disruptions = {}
        self.shipments_history = []
        self.decisions_log = []
        
    def _create_network(self) -> nx.Graph:
        """Create a simple road network between cities"""
        cities = {
            'NewYork': (40.7128, -74.0060),
            'Boston': (42.3601, -71.0589),
            'Philadelphia': (39.9526, -75.1652),
            'Washington': (38.9072, -77.0369),
            'Atlanta': (33.7490, -84.3880),
            'Miami': (25.7617, -80.1918),
            'Chicago': (41.8781, -87.6298),
            'Houston': (29.7604, -95.3698),
            'Dallas': (32.7767, -96.7970),
            'LosAngeles': (34.0522, -118.2437),
        }
        
        G = nx.Graph()
        for city, coords in cities.items():
            G.add_node(city, coords=coords)
        
        # Add edges (distances in miles)
        edges = [
            ('NewYork', 'Boston', 215),
            ('NewYork', 'Philadelphia', 95),
            ('Philadelphia', 'Washington', 140),
            ('Washington', 'Atlanta', 640),
            ('Atlanta', 'Miami', 660),
            ('Chicago', 'NewYork', 790),
            ('Chicago', 'Atlanta', 717),
            ('Houston', 'Atlanta', 789),
            ('Dallas', 'Houston', 240),
            ('Dallas', 'Chicago', 920),
            ('LosAngeles', 'Dallas', 1435),
            ('LosAngeles', 'Houston', 1547),
        ]
        
        for src, dst, dist in edges:
            G.add_edge(src, dst, distance=dist)
        
        return G
    
    def get_shortest_path(self, origin: str, destination: str) -> Tuple[List[str], float]:
        """Find shortest path between two cities"""
        try:
            path = nx.shortest_path(self.graph, origin, destination, weight='distance')
            distance = nx.shortest_path_length(self.graph, origin, destination, weight='distance')
            return path, distance
        except nx.NetworkXNoPath:
            return [], float('inf')
    
    def get_alternative_path(self, origin: str, destination: str, exclude_edges: List[Tuple] = None) -> Tuple[List[str], float]:
        """Find alternative path, possibly avoiding certain edges (disruptions)"""
        if exclude_edges is None:
            exclude_edges = []
        
        # Create a copy and remove disrupted edges
        G_copy = self.graph.copy()
        for src, dst in exclude_edges:
            if G_copy.has_edge(src, dst):
                G_copy.remove_edge(src, dst)
        
        try:
            path = nx.shortest_path(G_copy, origin, destination, weight='distance')
            distance = nx.shortest_path_length(G_copy, origin, destination, weight='distance')
            return path, distance
        except:
            # If no path, return original path
            return self.get_shortest_path(origin, destination)
    
    def create_disruption(self, shipment_id: str, disruption_type: str, severity: float = 0.5):
        """Create a disruption event"""
        self.disruptions[shipment_id] = {
            'type': disruption_type,
            'severity': severity,  # 0-1 scale
            'created_at': datetime.now(),
            'delay_hours': severity * 8  # 0-8 hours
        }
    
    def estimate_delivery_time(self, distance: float, base_speed: float = 60) -> float:
        """Estimate delivery time in hours"""
        return distance / base_speed
    
    def generate_shipments(self, count: int = 10) -> pd.DataFrame:
        """Generate random shipments"""
        cities = list(self.graph.nodes())
        shipments = []
        
        for i in range(count):
            origin = random.choice(cities)
            destination = random.choice([c for c in cities if c != origin])
            
            shipment_id = f"SH-{i+1:04d}"
            path, distance = self.get_shortest_path(origin, destination)
            delivery_time = self.estimate_delivery_time(distance)
            
            shipments.append({
                'shipment_id': shipment_id,
                'origin': origin,
                'destination': destination,
                'distance_miles': distance,
                'planned_delivery_hours': delivery_time,
                'status': 'in_transit',
                'risk_score': random.uniform(0.1, 0.9),
                'created_at': datetime.now(),
                'current_location': origin,
            })
        
        return pd.DataFrame(shipments)

class RoutingEngine:
    """Route optimization engine"""
    
    def __init__(self, simulator: SupplyChainSimulator):
        self.simulator = simulator
    
    def optimize_route(self, shipment_id: str, origin: str, destination: str, 
                       current_location: str, disruptions: Dict = None) -> Dict:
        """
        Optimize route given current conditions
        Returns: {original_path, alternative_path, time_saved, recommendation}
        """
        if disruptions is None:
            disruptions = {}
        
        # Get original path
        orig_path, orig_distance = self.simulator.get_shortest_path(origin, destination)
        orig_time = self.simulator.estimate_delivery_time(orig_distance)
        
        # Get alternative path
        alt_path, alt_distance = self.simulator.get_alternative_path(origin, destination)
        alt_time = self.simulator.estimate_delivery_time(alt_distance)
        
        # Calculate improvement
        time_saved = orig_time - alt_time
        cost_saved = time_saved * 50  # $50 per hour saved
        
        return {
            'shipment_id': shipment_id,
            'original_route': ' -> '.join(orig_path),
            'original_distance_miles': orig_distance,
            'original_eta_hours': orig_time,
            'alternative_route': ' -> '.join(alt_path) if alt_path else None,
            'alternative_distance_miles': alt_distance,
            'alternative_eta_hours': alt_time,
            'time_saved_hours': max(0, time_saved),
            'cost_saved_dollars': max(0, cost_saved),
            'recommendation': 'REROUTE' if time_saved > 1 else 'CONTINUE'
        }

class DisruptionGenerator:
    """Generate realistic disruptions"""
    
    DISRUPTION_TYPES = ['traffic_delay', 'weather_delay', 'mechanical_issue', 'customs_delay']
    
    @staticmethod
    def generate_disruption(probability: float = 0.3) -> Tuple[bool, str, float]:
        """
        Randomly generate disruptions
        Returns: (has_disruption, type, severity)
        """
        if random.random() > probability:
            return False, None, 0.0
        
        disruption_type = random.choice(DisruptionGenerator.DISRUPTION_TYPES)
        severity = random.uniform(0.3, 0.9)  # 0.3-0.9 scale
        
        return True, disruption_type, severity

