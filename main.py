"""
Smart Supply Chain Optimization Platform (SCOP) - Enhanced MVP
Main orchestrator - coordinates 5 AI agents with real dataset training,
advanced ML models, and enriched simulation data.
"""

import sys
import pandas as pd
import numpy as np
from datetime import datetime
from typing import List, Dict, Optional

# Agents
from agents.monitoring_agent import MonitoringAgent
from agents.prediction_agent import PredictionAgent
from agents.optimization_agent import OptimizationAgent
from agents.decision_agent import DecisionAgent
from agents.forecasting_agent import ForecastingAgent

# Tools
from tools.simulation_tools import (
    SupplyChainSimulator,
    RoutingEngine,
    DisruptionGenerator,
)
from tools.data_loader import DatasetManager


class SCOPOrchestrator:
    """
    Main orchestrator for SCOP.
    Coordinates Monitoring, Prediction, Optimization, Decision, and Forecasting agents.
    """

    def __init__(self, disruption_probability: float = 0.35, num_shipments: int = 15,
                 data_dir: str = "data/raw"):
        self.simulator = SupplyChainSimulator()
        self.routing_engine = RoutingEngine(self.simulator)

        # Agents
        self.monitoring_agent = MonitoringAgent()
        self.prediction_agent = PredictionAgent()
        self.optimization_agent = OptimizationAgent(self.routing_engine)
        self.decision_agent = DecisionAgent()
        self.forecasting_agent = ForecastingAgent()

        # Dataset manager (real CSV or synthetic)
        self.dataset_manager = DatasetManager(raw_data_dir=data_dir)

        # Configuration
        self.disruption_probability = disruption_probability
        self.num_shipments = num_shipments

        # Results
        self.simulation_results = {
            'shipments': [],
            'monitoring': [],
            'predictions': [],
            'optimizations': [],
            'decisions': [],
        }
        self.shipments: pd.DataFrame = pd.DataFrame()
        self.decisions: List[Dict] = []
        self.optimizations: List[Dict] = []
        self.forecast: Optional[Dict] = None

    # ──────────────────────────────────────────────
    # Setup
    # ──────────────────────────────────────────────

    def setup_simulation(self, num_shipments: int = None):
        """Generate shipments and train ML models."""
        num_shipments = num_shipments or self.num_shipments

        print(f"\n{'='*70}")
        print("🚀 SCOP — Smart Supply Chain Optimization Platform (Enhanced)")
        print(f"{'='*70}\n")

        # Load dataset for training
        print("📊 Loading training dataset...")
        train_df = self.dataset_manager.load()

        # Generate shipments
        print(f"\n📦 Generating {num_shipments} shipments (20-city network)...")
        shipments_df = self.simulator.generate_shipments(num_shipments)
        self.simulation_results['shipments'] = shipments_df
        self.shipments = shipments_df
        print(f"   ✓ {len(shipments_df)} shipments across "
              f"{shipments_df['carrier_type'].nunique()} carrier types")

        # Train prediction model with real/synthetic historical data
        disruption_rates = list(np.random.random(len(shipments_df)))
        self.prediction_agent.train(
            shipments_df,
            disruption_rates=disruption_rates,
            dataset_manager=self.dataset_manager
        )

        # Seed forecasting agent
        self.forecasting_agent.update(
            volume=num_shipments,
            disruption_rate=self.disruption_probability
        )

        return shipments_df

    # ──────────────────────────────────────────────
    # Simulation
    # ──────────────────────────────────────────────

    def run_simulation(self, shipments_df: pd.DataFrame = None,
                       disruption_probability: float = None):
        """Run the 5-agent simulation pipeline."""
        if shipments_df is None:
            shipments_df = self.simulation_results['shipments']
        if disruption_probability is None:
            disruption_probability = self.disruption_probability

        print(f"\n{'='*70}")
        print("🤝 AGENT COLLABORATION WORKFLOW (5 Agents)")
        print(f"{'='*70}\n")

        # Generate disruptions
        disruptions = {}
        for _, row in shipments_df.iterrows():
            carrier = row.get('carrier_type', 'road')
            has_d, d_type, severity = DisruptionGenerator.generate_disruption(
                probability=disruption_probability, carrier=carrier
            )
            if has_d:
                disruptions[row['shipment_id']] = {'type': d_type, 'severity': severity}

        print(f"⚠️  {len(disruptions)}/{len(shipments_df)} shipments disrupted\n")

        decisions_summary = []

        for _, shipment_row in shipments_df.iterrows():
            shipment = shipment_row.to_dict()
            sid = shipment['shipment_id']
            carrier = shipment.get('carrier_type', 'road')

            print(f"📍 {sid} | {shipment['origin']} → {shipment['destination']} "
                  f"| {carrier.upper()} | {shipment['distance_miles']:.0f}mi")

            # ─── STEP 1: Monitoring ───
            mon_result = self.monitoring_agent.monitor_shipment(shipment)
            has_disruption = False
            if sid in disruptions:
                d = disruptions[sid]
                alert = self.monitoring_agent.detect_disruption(sid, d['type'], d['severity'])
                print(f"   🚨 {alert['message']}")
                has_disruption = True
            self.simulation_results['monitoring'].append(mon_result)

            # ─── STEP 2: Prediction ───
            pred = self.prediction_agent.predict_disruption(shipment)
            disruption_prob = pred['has_disruption_probability']   # now in %
            delay_estimate = pred['delay_estimate_hours']
            self.simulation_results['predictions'].append(pred)

            # ─── STEP 3: Optimization ───
            opt = self.optimization_agent.optimize_shipment_route(
                shipment=shipment,
                delay_probability=disruption_prob / 100,
                current_location=shipment['origin']
            )
            self.simulation_results['optimizations'].append(opt)

            # ─── STEP 4: Decision ───
            decision = self.decision_agent.make_decision(
                shipment=shipment,
                monitoring_status=mon_result,
                disruption_prediction=pred,
                optimization=opt
            )

            # Enrich decision for dashboard
            enriched = dict(decision)
            enriched.update({
                'shipment_id': sid,
                'origin': shipment['origin'],
                'destination': shipment['destination'],
                'distance': shipment['distance_miles'],
                'carrier_type': carrier,
                'cargo_category': shipment.get('cargo_category', 'general'),
                'disruption_prob': disruption_prob,
                'delay_estimate': delay_estimate,
                'has_disruption': has_disruption,
                'risk_reduction': opt['disruption_risk_reduction'] * 100,
                'risk_level': pred['risk_level'],
                'anomaly_score': mon_result.get('anomaly_score', 0),
            })

            self.simulation_results['decisions'].append(enriched)
            self.decisions.append(enriched)
            decisions_summary.append({
                'shipment_id': sid,
                'decision': decision['decision'],
                'time_saved': opt['time_saved_hours'],
                'disruption_prob': disruption_prob,
            })

        self.optimizations = self.simulation_results['optimizations']

        # ─── STEP 5: Forecasting ───
        print(f"\n📅 [5] FORECASTING AGENT — 7-Day Outlook")
        disruption_rate = len(disruptions) / max(len(shipments_df), 1)
        self.forecasting_agent.update(
            volume=len(shipments_df),
            disruption_rate=disruption_rate
        )
        self.forecast = self.forecasting_agent.forecast(horizon_days=7)
        print(f"   {self.forecast['summary']}")

        return decisions_summary

    # ──────────────────────────────────────────────
    # Reporting
    # ──────────────────────────────────────────────

    def get_summary(self) -> Dict:
        """Summary stats for dashboard."""
        decisions_df = (pd.DataFrame(self.simulation_results['decisions'])
                        if self.simulation_results['decisions'] else pd.DataFrame())

        return {
            'total_shipments': len(self.simulation_results['shipments']),
            'reroutes': (len(decisions_df[decisions_df['decision'] == 'REROUTE'])
                         if not decisions_df.empty else 0),
            'maintains': (len(decisions_df[decisions_df['decision'] == 'MAINTAIN'])
                          if not decisions_df.empty else 0),
            'avg_confidence': (decisions_df['confidence'].mean()
                               if not decisions_df.empty and 'confidence' in decisions_df else 0),
            'ml_metrics': self.prediction_agent.metrics,
            'feature_importance': self.prediction_agent.get_feature_importance_dict(),
        }

    def get_ml_metrics(self) -> Dict:
        return self.prediction_agent.metrics

    def get_feature_importance(self) -> Dict:
        return self.prediction_agent.get_feature_importance_dict()

    def get_forecast(self) -> Optional[Dict]:
        return self.forecast

    def print_summary_report(self):
        print(f"\n{'='*70}")
        print("📊 SIMULATION SUMMARY REPORT")
        print(f"{'='*70}\n")

        total = len(self.simulation_results['shipments'])
        print(f"Total Shipments: {total}")

        decisions_df = pd.DataFrame(self.simulation_results['decisions'])
        if not decisions_df.empty:
            reroutes = len(decisions_df[decisions_df['decision'] == 'REROUTE'])
            maintains = len(decisions_df[decisions_df['decision'] == 'MAINTAIN'])
            print(f"\n🎯 DECISION BREAKDOWN:")
            print(f"   • Rerouted:   {reroutes} ({reroutes/total*100:.1f}%)")
            print(f"   • Maintained: {maintains} ({maintains/total*100:.1f}%)")

        metrics = self.prediction_agent.metrics
        if metrics:
            print(f"\n🧠 ML MODEL PERFORMANCE:")
            print(f"   Model:     {metrics.get('model_name', 'Unknown')}")
            print(f"   Accuracy:  {metrics.get('test_accuracy', 0):.1%}")
            print(f"   Precision: {metrics.get('test_precision', 0):.1%}")
            print(f"   Recall:    {metrics.get('test_recall', 0):.1%}")
            print(f"   F1 Score:  {metrics.get('test_f1', 0):.1%}")

        opt_summary = self.optimization_agent.get_optimization_summary()
        print(f"\n💰 OPTIMIZATION:")
        print(f"   Total Time Saved:  {opt_summary['total_time_saved_hours']:.1f} hours")
        print(f"   Total Cost Saved:  ${opt_summary['total_cost_saved_dollars']:.2f}")
        print(f"   Avg Risk Reduction:{opt_summary['average_risk_reduction']:.1%}")

        if self.forecast:
            print(f"\n📅 7-DAY FORECAST:")
            print(f"   {self.forecast['summary']}")

        print(f"\n{'='*70}\n")


def main():
    orchestrator = SCOPOrchestrator()
    orchestrator.setup_simulation(num_shipments=15)
    orchestrator.run_simulation(disruption_probability=0.4)
    orchestrator.print_summary_report()
    print("✅ SIMULATION COMPLETE")
    return orchestrator


if __name__ == "__main__":
    main()
