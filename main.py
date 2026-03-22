"""
Smart Supply Chain Optimization Platform (SCOP) - MVP
Main orchestrator that unites all agents and runs the simulation

This MVP demonstrates:
- Multi-agent agentic collaboration
- Real-time disruption detection
- Delay prediction using ML
- Route optimizationṇ
- Autonomous decision-making

Author: AI Systems Team
Date: March 2026
"""

import sys
import pandas as pd
import numpy as np
from datetime import datetime
from typing import List, Dict

# Import agents
from agents.monitoring_agent import MonitoringAgent
from agents.prediction_agent import PredictionAgent
from agents.optimization_agent import OptimizationAgent
from agents.decision_agent import DecisionAgent

# Import tools
from tools.simulation_tools import (
    SupplyChainSimulator,
    RoutingEngine,
    DisruptionGenerator
)

class SCOPOrchestrator:
    """
    Main orchestrator for the SCOP MVP
    Coordinates all agents and manages the simulation
    """
    
    def __init__(self, disruption_probability: float = 0.3, num_shipments: int = 15):
        # Initialize simulator and routing
        self.simulator = SupplyChainSimulator()
        self.routing_engine = RoutingEngine(self.simulator)
        
        # Initialize agents
        self.monitoring_agent = MonitoringAgent()
        self.prediction_agent = PredictionAgent()
        self.optimization_agent = OptimizationAgent(self.routing_engine)
        self.decision_agent = DecisionAgent()
        
        # Configuration
        self.disruption_probability = disruption_probability
        self.num_shipments = num_shipments
        
        # Results storage
        self.simulation_results = {
            'shipments': [],
            'monitoring': [],
            'predictions': [],
            'optimizations': [],
            'decisions': [],
        }
        
        # Public attributes for dashboard access
        self.shipments = []
        self.decisions = []
        self.optimizations = []
        
    def setup_simulation(self, num_shipments: int = None):
        """Setup simulation with shipments"""
        if num_shipments is None:
            num_shipments = self.num_shipments
            
        print(f"\n{'='*70}")
        print("SCOP MVP - Supply Chain Optimization Platform")
        print(f"{'='*70}\n")
        
        print(f"📦 Generating {num_shipments} shipments...")
        shipments_df = self.simulator.generate_shipments(num_shipments)
        self.simulation_results['shipments'] = shipments_df
        self.shipments = shipments_df
        
        # Train prediction model
        print("🤖 Training disruption prediction model...")
        self.prediction_agent.train(
            shipments_df,
            disruption_rates=[np.random.random() for _ in range(len(shipments_df))]
        )
        
        return shipments_df
    
    def run_simulation(self, shipments_df: pd.DataFrame = None, disruption_probability: float = None):
        """
        Run full simulation with agentic decision-making
        """
        if shipments_df is None:
            shipments_df = self.simulation_results['shipments']
        if disruption_probability is None:
            disruption_probability = self.disruption_probability
            
        print(f"\n{'='*70}")
        print("🚀 STARTING AGENTIC SIMULATION")
        print(f"{'='*70}\n")
        
        # Create disruptions randomly
        print("⚠️  Introducing disruptions...\n")
        disruptions = {}
        
        for idx, row in shipments_df.iterrows():
            has_disruption, d_type, severity = DisruptionGenerator.generate_disruption(
                probability=disruption_probability
            )
            
            if has_disruption:
                disruptions[row['shipment_id']] = {
                    'type': d_type,
                    'severity': severity
                }
                print(f"   • {row['shipment_id']}: {d_type.replace('_', ' ').title()} (Severity: {severity:.0%})")
        
        if not disruptions:
            print("   • No major disruptions detected")
        
        # AGENT WORKFLOW - Sequential agent collaboration
        print(f"\n{'='*70}")
        print("🤝 AGENT COLLABORATION WORKFLOW")
        print(f"{'='*70}\n")
        
        decisions_summary = []
        
        for idx, shipment_row in shipments_df.iterrows():
            shipment = shipment_row.to_dict()
            shipment_id = shipment['shipment_id']
            
            print(f"\n📍 Processing: {shipment_id}")
            print(f"   Route: {shipment['origin']} → {shipment['destination']}")
            print(f"   Distance: {shipment['distance_miles']:.0f} miles | Time: {shipment['planned_delivery_hours']:.1f} hours")
            
            # STEP 1: Monitoring Agent - Detect anomalies
            print(f"\n   [1] MONITORING AGENT - Anomaly Detection")
            monitoring_result = self.monitoring_agent.monitor_shipment(shipment)
            status = monitoring_result['status']
            risk_score = monitoring_result['risk_score']
            
            print(f"       Status: {status.upper()} | Risk Score: {risk_score:.2f}")
            if monitoring_result['anomalies_detected']:
                for anomaly in monitoring_result['anomalies_detected'][:2]:
                    print(f"       - Detected: {anomaly}")
            
            # Apply disruption if exists
            has_disruption = False
            if shipment_id in disruptions:
                disruption = disruptions[shipment_id]
                alert = self.monitoring_agent.detect_disruption(
                    shipment_id, disruption['type'], disruption['severity']
                )
                print(f"       🚨 DISRUPTION: {alert['message']}")
                has_disruption = True
            
            self.simulation_results['monitoring'].append(monitoring_result)
            
            # STEP 2: Prediction Agent - Forecast delays
            print(f"\n   [2] PREDICTION AGENT - Delay Forecasting")
            prediction = self.prediction_agent.predict_disruption(shipment)
            disruption_prob = prediction['has_disruption_probability']
            delay_estimate = prediction['delay_estimate_hours']
            
            print(f"       Disruption Probability: {disruption_prob:.1%}")
            print(f"       Estimated Delay: {delay_estimate:.1f} hours")
            print(f"       Confidence: {prediction['confidence']:.1%}")
            print(f"       Risk Level: {prediction['risk_level'].upper()}")
            print(f"       Reason: {prediction['prediction_reason']}")
            
            self.simulation_results['predictions'].append(prediction)
            
            # STEP 3: Optimization Agent - Find better routes
            print(f"\n   [3] OPTIMIZATION AGENT - Route Optimization")
            optimization = self.optimization_agent.optimize_shipment_route(
                shipment=shipment,
                delay_probability=disruption_prob,
                current_location=shipment['origin']
            )
            
            old_eta = optimization['current_eta_hours']
            new_eta = optimization['optimized_eta_hours']
            time_saved = optimization['time_saved_hours']
            cost_saved = optimization['cost_saved_dollars']
            
            print(f"       Current Route: {optimization['current_route']}")
            print(f"       Current ETA: {old_eta:.1f} hours")
            
            if time_saved > 0:
                print(f"\n       ✓ OPTIMIZED ROUTE FOUND:")
                print(f"       Alternative: {optimization['optimized_route']}")
                print(f"       Optimized ETA: {new_eta:.1f} hours")
                print(f"       Time Saved: {time_saved:.1f} hours ({(time_saved/old_eta)*100:.0f}%)")
                print(f"       Cost Savings: ${cost_saved:.2f}")
                print(f"       Risk Reduction: {optimization['disruption_risk_reduction']:.1%}")
            else:
                print(f"       Current route is optimal")
            
            self.simulation_results['optimizations'].append(optimization)
            
            # STEP 4: Decision Agent - Make final decision
            print(f"\n   [4] DECISION AGENT - Autonomous Decision Making")
            decision = self.decision_agent.make_decision(
                shipment=shipment,
                monitoring_status=monitoring_result,
                disruption_prediction=prediction,
                optimization=optimization
            )
            
            final_decision = decision['decision']
            confidence = decision['confidence']
            improvement = decision['expected_improvement']
            
            print(f"       DECISION: {final_decision}")
            print(f"       Confidence: {confidence:.1%}")
            print(f"       Action: {decision['action']}")
            
            for reason in decision['reasoning'][:2]:
                print(f"       • {reason}")
            
            if final_decision == 'REROUTE':
                print(f"\n       ✓ REROUTING BENEFITS:")
                print(f"         - Delay Avoided: {improvement['delay_avoided_hours']:.1f} hours")
                print(f"         - Cost Saved: ${improvement['cost_saved_dollars']:.2f}")
                print(f"         - Risk Reduction: {improvement['risk_reduction_percent']:.1f}%")
            
            # Enrich decision with dashboard-friendly fields
            enriched_decision = dict(decision)
            enriched_decision['shipment_id'] = shipment_id
            enriched_decision['origin'] = shipment['origin']
            enriched_decision['destination'] = shipment['destination']
            enriched_decision['distance'] = shipment['distance_miles']
            enriched_decision['disruption_prob'] = disruption_prob
            enriched_decision['delay_estimate'] = delay_estimate
            enriched_decision['has_disruption'] = has_disruption
            enriched_decision['risk_reduction'] = optimization['disruption_risk_reduction'] * 100
            enriched_decision['risk_level'] = prediction['risk_level'].upper()
            
            self.simulation_results['decisions'].append(enriched_decision)
            self.decisions.append(enriched_decision)
            
            decisions_summary.append({
                'shipment_id': shipment_id,
                'decision': final_decision,
                'time_saved': time_saved,
                'disruption_prob': disruption_prob
            })
        
        self.optimizations = self.simulation_results['optimizations']
        return decisions_summary
    
    def get_summary(self):
        """Get summary statistics for dashboard"""
        decisions_df = pd.DataFrame(self.simulation_results['decisions']) if self.simulation_results['decisions'] else pd.DataFrame()
        
        summary = {
            'total_shipments': len(self.simulation_results['shipments']),
            'reroutes': len(decisions_df[decisions_df['decision'] == 'REROUTE']) if not decisions_df.empty else 0,
            'maintains': len(decisions_df[decisions_df['decision'] == 'MAINTAIN']) if not decisions_df.empty else 0,
            'avg_confidence': decisions_df['confidence'].mean() if not decisions_df.empty and 'confidence' in decisions_df.columns else 0,
        }
        
        return summary
    
    def print_summary_report(self):
        """Print comprehensive summary report"""
        print(f"\n\n{'='*70}")
        print("📊 SIMULATION SUMMARY REPORT")
        print(f"{'='*70}\n")
        
        # Overall statistics
        total_shipments = len(self.simulation_results['shipments'])
        print(f"Total Shipments Processed: {total_shipments}")
        
        # Decision breakdown
        decisions_df = pd.DataFrame(self.simulation_results['decisions'])
        if not decisions_df.empty:
            reroutes = len(decisions_df[decisions_df['decision'] == 'REROUTE'])
            maintains = len(decisions_df[decisions_df['decision'] == 'MAINTAIN'])
            considers = len(decisions_df[decisions_df['decision'] == 'CONSIDER'])
            
            print(f"\n🎯 DECISION BREAKDOWN:")
            print(f"   • Rerouted: {reroutes} ({reroutes/total_shipments*100:.1f}%)")
            print(f"   • Maintained: {maintains} ({maintains/total_shipments*100:.1f}%)")
            print(f"   • Under Review: {considers} ({considers/total_shipments*100:.1f}%)")
        
        # Optimization summary
        opt_summary = self.optimization_agent.get_optimization_summary()
        print(f"\n💰 OPTIMIZATION RESULTS:")
        print(f"   • Total Time Saved: {opt_summary['total_time_saved_hours']:.1f} hours")
        print(f"   • Total Cost Saved: ${opt_summary['total_cost_saved_dollars']:.2f}")
        print(f"   • Average Risk Reduction: {opt_summary['average_risk_reduction']:.1%}")
        print(f"   • Average Confidence: {opt_summary['average_confidence']:.1%}")
        
        # Risk assessment
        monitoring_df = pd.DataFrame(self.simulation_results['monitoring'])
        if not monitoring_df.empty:
            critical = len(monitoring_df[monitoring_df['status'] == 'critical'])
            at_risk = len(monitoring_df[monitoring_df['status'] == 'at_risk'])
            normal = len(monitoring_df[monitoring_df['status'] == 'normal'])
            
            print(f"\n⚠️  RISK ASSESSMENT:")
            print(f"   • Critical: {critical} ({critical/total_shipments*100:.1f}%)")
            print(f"   • At Risk: {at_risk} ({at_risk/total_shipments*100:.1f}%)")
            print(f"   • Normal: {normal} ({normal/total_shipments*100:.1f}%)")
        
        # Prediction performance
        pred_df = pd.DataFrame(self.simulation_results['predictions'])
        if not pred_df.empty:
            avg_disruption_prob = pred_df['has_disruption_probability'].mean()
            avg_delay = pred_df['delay_estimate_hours'].mean()
            
            print(f"\n🔮 PREDICTION ANALYTICS:")
            print(f"   • Average Disruption Probability: {avg_disruption_prob:.1%}")
            print(f"   • Average Delay Estimate: {avg_delay:.1f} hours")
            print(f"   • High-Risk Predictions: {len(pred_df[pred_df['risk_level'] == 'high'])}")
        
        print(f"\n{'='*70}\n")
    
    def print_detailed_decisions(self):
        """Print detailed decision log"""
        print(f"\n{'='*70}")
        print("📋 DETAILED DECISION LOG")
        print(f"{'='*70}\n")
        
        for idx, decision in enumerate(self.simulation_results['decisions'], 1):
            print(f"{idx}. {decision['shipment_id']}")
            print(f"   Route: {decision['origin']} → {decision['destination']}")
            print(f"   Decision: {decision['decision']}")
            print(f"   Disruption Risk: {decision['disruption_probability']:.1%}")
            print(f"   Delay Estimate: {decision['delay_estimate_hours']:.1f}h")
            
            if decision['optimization_details']['time_savings_hours'] > 0:
                print(f"   Optimization: {decision['optimization_details']['time_savings_hours']:.1f}h saved, ${decision['optimization_details']['cost_savings_dollars']:.0f} saved")
            
            print()

def main():
    """Main execution function"""
    
    # Initialize orchestrator
    orchestrator = SCOPOrchestrator()
    
    # Setup simulation with 15 shipments
    shipments = orchestrator.setup_simulation(num_shipments=15)
    
    # Run simulation with 40% disruption probability
    results = orchestrator.run_simulation(shipments, disruption_probability=0.4)
    
    # Print comprehensive reports
    orchestrator.print_summary_report()
    orchestrator.print_detailed_decisions()
    
    print(f"\n{'='*70}")
    print("✅ SIMULATION COMPLETE")
    print(f"{'='*70}\n")
    
    return orchestrator

if __name__ == "__main__":
    orchestrator = main()

