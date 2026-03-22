"""
Simulation Tools for Supply Chain Optimization
Enhanced: 20 cities, carrier types, cargo weight, weather, seasonal disruptions
"""

import pandas as pd
import networkx as nx
import numpy as np
import random
from datetime import datetime, timedelta
from typing import Dict, List, Tuple

CARRIER_TYPES = ["road", "air", "rail", "sea"]
CARGO_CATEGORIES = ["electronics", "perishables", "automotive", "textiles", "chemicals", "pharmaceuticals"]

CARRIER_SPEED = {"road": 55, "air": 450, "rail": 80, "sea": 22}       # mph
CARRIER_RISK  = {"road": 0.40, "air": 0.15, "rail": 0.20, "sea": 0.60}
CARRIER_COST_PER_MILE = {"road": 0.15, "air": 1.20, "rail": 0.08, "sea": 0.04}

WEATHER_ZONES = {
    "Northeast": "snowy", "Southeast": "rainy", "Midwest": "foggy",
    "Southwest": "sunny", "West": "windy"
}
WEATHER_RISK_MAP = {
    "sunny": 0.05, "rainy": 0.35, "snowy": 0.60,
    "foggy": 0.30, "windy": 0.25, "storm_prone": 0.70
}


class SupplyChainSimulator:
    """Main simulator — expanded 20-city US network with realistic attributes."""

    def __init__(self):
        self.graph = self._create_network()
        self.disruptions: Dict = {}
        self.shipments_history: List = []
        self.decisions_log: List = []

    def _create_network(self) -> nx.Graph:
        cities = {
            # East Coast
            'NewYork':       (40.71, -74.01, "Northeast"),
            'Boston':        (42.36, -71.06, "Northeast"),
            'Philadelphia':  (39.95, -75.17, "Northeast"),
            'Washington':    (38.91, -77.04, "Northeast"),
            # Southeast
            'Atlanta':       (33.75, -84.39, "Southeast"),
            'Miami':         (25.76, -80.19, "Southeast"),
            'Charlotte':     (35.23, -80.84, "Southeast"),
            'Nashville':     (36.17, -86.78, "Southeast"),
            # Midwest
            'Chicago':       (41.88, -87.63, "Midwest"),
            'Detroit':       (42.33, -83.05, "Midwest"),
            'Columbus':      (39.96, -82.99, "Midwest"),
            'Minneapolis':   (44.98, -93.27, "Midwest"),
            # South / Southwest
            'Houston':       (29.76, -95.37, "Southwest"),
            'Dallas':        (32.78, -96.80, "Southwest"),
            'Phoenix':       (33.45, -112.07, "Southwest"),
            # Mountain / West
            'Denver':        (39.74, -104.99, "Southwest"),
            'SaltLake':      (40.76, -111.89, "Southwest"),
            'LosAngeles':    (34.05, -118.24, "West"),
            'SanFrancisco':  (37.77, -122.42, "West"),
            'Seattle':       (47.61, -122.33, "West"),
        }

        G = nx.Graph()
        for city, (lat, lon, region) in cities.items():
            G.add_node(city, lat=lat, lon=lon, region=region,
                       weather=WEATHER_RISK_MAP.get(WEATHER_ZONES.get(region, "sunny"), 0.15))

        edges = [
            # East Corridor
            ('Boston', 'NewYork', 215),
            ('NewYork', 'Philadelphia', 95),
            ('Philadelphia', 'Washington', 140),
            ('Washington', 'Charlotte', 395),
            ('Charlotte', 'Atlanta', 245),
            ('Atlanta', 'Miami', 660),
            ('Atlanta', 'Nashville', 250),
            ('Nashville', 'Charlotte', 410),
            # Midwest links
            ('NewYork', 'Columbus', 540),
            ('Philadelphia', 'Columbus', 453),
            ('Washington', 'Columbus', 400),
            ('Columbus', 'Detroit', 188),
            ('Detroit', 'Chicago', 280),
            ('Chicago', 'Minneapolis', 410),
            ('Chicago', 'Nashville', 475),
            ('Chicago', 'Dallas', 920),
            ('Minneapolis', 'Dallas', 1010),
            # Southern belt
            ('Nashville', 'Houston', 680),
            ('Atlanta', 'Houston', 790),
            ('Houston', 'Dallas', 240),
            ('Dallas', 'Denver', 1020),
            ('Dallas', 'Phoenix', 1072),
            # West
            ('Phoenix', 'LosAngeles', 370),
            ('Phoenix', 'Denver', 600),
            ('Denver', 'SaltLake', 525),
            ('SaltLake', 'LosAngeles', 690),
            ('SaltLake', 'Seattle', 840),
            ('LosAngeles', 'SanFrancisco', 380),
            ('SanFrancisco', 'Seattle', 810),
        ]

        for src, dst, dist in edges:
            G.add_edge(src, dst, distance=dist)

        return G

    def get_shortest_path(self, origin: str, destination: str) -> Tuple[List[str], float]:
        try:
            path = nx.shortest_path(self.graph, origin, destination, weight='distance')
            dist = nx.shortest_path_length(self.graph, origin, destination, weight='distance')
            return path, dist
        except nx.NetworkXNoPath:
            return [], float('inf')

    def get_alternative_path(self, origin: str, destination: str,
                             exclude_edges: List[Tuple] = None) -> Tuple[List[str], float]:
        G_copy = self.graph.copy()
        for src, dst in (exclude_edges or []):
            if G_copy.has_edge(src, dst):
                G_copy.remove_edge(src, dst)
        try:
            path = nx.shortest_path(G_copy, origin, destination, weight='distance')
            dist = nx.shortest_path_length(G_copy, origin, destination, weight='distance')
            return path, dist
        except Exception:
            return self.get_shortest_path(origin, destination)

    def estimate_delivery_time(self, distance: float, carrier: str = "road") -> float:
        speed = CARRIER_SPEED.get(carrier, 55)
        base = distance / speed
        jitter = random.uniform(-0.05, 0.1)
        return max(1.0, base * (1 + jitter))

    def generate_shipments(self, count: int = 15) -> pd.DataFrame:
        cities = list(self.graph.nodes())
        shipments = []

        for i in range(count):
            origin = random.choice(cities)
            destination = random.choice([c for c in cities if c != origin])
            carrier = random.choice(CARRIER_TYPES)
            cargo = random.choice(CARGO_CATEGORIES)

            path, distance = self.get_shortest_path(origin, destination)
            if distance == float('inf'):
                continue

            delivery_time = self.estimate_delivery_time(distance, carrier)
            weight = round(float(np.random.lognormal(4, 1.2)), 1)
            weight = max(5.0, min(weight, 4000.0))

            # Get region weather risk for origin node
            origin_region = self.graph.nodes[origin].get("region", "Midwest")
            weather_zone = WEATHER_ZONES.get(origin_region, "sunny")
            weather_risk = WEATHER_RISK_MAP.get(weather_zone, 0.2)

            # Overall risk score
            risk_score = round(
                CARRIER_RISK[carrier] * 0.35 +
                weather_risk * 0.25 +
                min(distance / 4000, 1.0) * 0.25 +
                random.uniform(0, 0.15),
                3
            )

            shipments.append({
                'shipment_id': f"SH-{i+1:04d}",
                'origin': origin,
                'destination': destination,
                'path': ' -> '.join(path),
                'distance_miles': round(distance, 1),
                'planned_delivery_hours': round(delivery_time, 1),
                'carrier_type': carrier,
                'cargo_category': cargo,
                'cargo_weight_kg': weight,
                'carrier_risk': CARRIER_RISK[carrier],
                'weather_risk': round(weather_risk, 3),
                'is_high_season': 1 if datetime.now().month in [11, 12, 1, 2] else 0,
                'risk_score': risk_score,
                'status': 'in_transit',
                'created_at': datetime.now().isoformat(),
                'current_location': origin,
            })

        return pd.DataFrame(shipments)


class RoutingEngine:
    """Route optimization engine."""

    def __init__(self, simulator: SupplyChainSimulator):
        self.simulator = simulator

    def optimize_route(self, shipment_id: str, origin: str, destination: str,
                       current_location: str, carrier: str = "road",
                       disruptions: Dict = None) -> Dict:
        orig_path, orig_dist = self.simulator.get_shortest_path(origin, destination)
        orig_time = self.simulator.estimate_delivery_time(orig_dist, carrier)
        orig_cost = orig_dist * CARRIER_COST_PER_MILE.get(carrier, 0.15)

        alt_path, alt_dist = self.simulator.get_alternative_path(origin, destination)
        alt_time = self.simulator.estimate_delivery_time(alt_dist, carrier)
        alt_cost = alt_dist * CARRIER_COST_PER_MILE.get(carrier, 0.15)

        time_saved = max(0, orig_time - alt_time)
        cost_saved = time_saved * 50  # $50/hr operational cost benefit

        return {
            'shipment_id': shipment_id,
            'original_route': ' -> '.join(orig_path),
            'original_distance_miles': orig_dist,
            'original_eta_hours': orig_time,
            'original_cost_dollars': round(orig_cost, 2),
            'alternative_route': ' -> '.join(alt_path) if alt_path else None,
            'alternative_distance_miles': alt_dist,
            'alternative_eta_hours': alt_time,
            'alternative_cost_dollars': round(alt_cost, 2),
            'time_saved_hours': round(time_saved, 2),
            'cost_saved_dollars': round(max(0, cost_saved), 2),
            'recommendation': 'REROUTE' if time_saved > 1.0 else 'CONTINUE',
        }


class DisruptionGenerator:
    """Generate realistic disruptions with seasonal and carrier-weighted probabilities."""

    DISRUPTION_TYPES = [
        'traffic_delay', 'weather_delay', 'mechanical_issue',
        'customs_delay', 'port_congestion', 'labor_strike',
        'natural_disaster', 'cyber_incident'
    ]

    CARRIER_DISRUPTION_BIAS = {
        'road': ['traffic_delay', 'mechanical_issue', 'weather_delay'],
        'air': ['weather_delay', 'customs_delay', 'mechanical_issue'],
        'rail': ['mechanical_issue', 'labor_strike', 'traffic_delay'],
        'sea': ['port_congestion', 'weather_delay', 'customs_delay', 'natural_disaster'],
    }

    @staticmethod
    def generate_disruption(probability: float = 0.3,
                            carrier: str = "road") -> Tuple[bool, str, float]:
        """
        Generate disruption event considering carrier type.
        Returns: (has_disruption, type, severity)
        """
        if random.random() > probability:
            return False, None, 0.0

        biased = DisruptionGenerator.CARRIER_DISRUPTION_BIAS.get(carrier, [])
        pool = biased * 3 + DisruptionGenerator.DISRUPTION_TYPES  # weight carrier-relevant types
        disruption_type = random.choice(pool)
        severity = random.uniform(0.2, 0.95)
        return True, disruption_type, round(severity, 3)
