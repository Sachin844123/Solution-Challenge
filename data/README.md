# SCOP Data Folder Guide

## 📁 Folder Structure

```
data/
├── raw/                    # Input shipment data (yours or generated)
│   ├── shipments.csv      # [OPTIONAL] Your real shipment data
│   ├── historical_disruptions.csv  # [OPTIONAL] Past disruption patterns
│   └── network_edges.csv  # [OPTIONAL] Custom routing network
│
├── output/                # Generated reports (auto-created)
│   ├── decisions_*.csv    # Decision logs (CSV format)
│   ├── decisions_*.json   # Full agent reasoning (JSON format)
│   └── simulation_summary.txt  # Human-readable summary
│
└── README.md             # This file
```

## 🚀 Quick Start

### Default (No Data Files Needed)

```bash
python main.py
```

The system generates 15 synthetic shipments and runs all 4 agents automatically. Output goes to `data/output/`.

### With Your Own Data

1. Create `data/raw/shipments.csv` with your shipment data
2. Run: `python main.py`
3. View results in `data/output/`

---

## 📊 `data/raw/shipments.csv` Format

Place your shipment data here to process real logistics.

### Required Columns

| Column | Type | Valid Range | Example | Purpose |
|--------|------|-------------|---------|---------|
| `shipment_id` | string | - | SH-0001 | Unique identifier |
| `origin` | string | City name | Houston | Starting city |
| `destination` | string | City name | Miami | Ending city |
| `distance_miles` | float | 200-3500 | 1449.5 | Actual route distance |
| `planned_delivery_hours` | float | 2-60 | 24.1 | Expected delivery time |
| `inherent_risk` | float | 0.0-1.0 | 0.35 | Base risk factor (0=safe, 1=risky) |

### Optional Columns

| Column | Type | Notes |
|--------|------|-------|
| `weight_kg` | float | Shipment weight (affects risk) |
| `cargo_type` | string | Electronics, Food, Hazmat, etc. |
| `priority` | string | STANDARD, URGENT, CRITICAL |
| `customer` | string | Customer name or ID |

### Example CSV

```csv
shipment_id,origin,destination,distance_miles,planned_delivery_hours,inherent_risk,weight_kg,cargo_type,priority
SH-0001,Houston,Miami,1449.0,24.1,0.35,250,Electronics,STANDARD
SH-0002,NewYork,LosAngeles,2790.0,46.5,0.42,180,Food,URGENT
SH-0003,Boston,Dallas,1925.0,32.1,0.28,320,Hazmat,CRITICAL
SH-0004,Philadelphia,Chicago,790.0,13.2,0.20,150,Electronics,STANDARD
SH-0005,Atlanta,Washington,640.0,10.7,0.25,200,Food,STANDARD
```

### Valid Cities in Network

The system has a preset 10-city network:

```
US East Coast:  NewYork, Boston, Philadelphia, Washington, Atlanta, Miami
US Central:     Houston, Dallas, Chicago
US West:        LosAngeles
```

**Cities must match exactly** (case-sensitive). If you use a city not in this list, the system will use the closest available city as fallback.

---

## ⚠️ `data/raw/historical_disruptions.csv` (Optional)

Train the prediction model with historical disruption patterns.

### Format

```csv
shipment_id,disruption_type,severity,delay_hours,resolved_hours
SH-historical-001,traffic_delay,0.85,3.2,5.0
SH-historical-002,mechanical_issue,0.62,2.1,8.5
SH-historical-003,weather_delay,0.45,1.8,3.0
SH-historical-004,customs_delay,0.68,4.5,12.0
```

### Disruption Types

- `traffic_delay` - Road congestion, traffic incidents
- `mechanical_issue` - Engine failure, brake issues, tire punctures
- `weather_delay` - Snow, rain, fog, extreme heat
- `customs_delay` - Border crossing, paperwork delays

**Severity:** 0.0-1.0 scale (0.0=none, 1.0=critical)

---

## 🛣️ `data/raw/network_edges.csv` (Optional)

Define a custom routing network instead of using the preset cities.

### Format

```csv
from_city,to_city,distance_miles,base_time_hours,disruption_risk
Houston,Dallas,240,4.0,0.15
Dallas,Chicago,920,15.3,0.25
Chicago,NewYork,790,13.2,0.20
NewYork,Boston,215,3.6,0.18
Boston,Philadelphia,300,5.0,0.20
Philadelphia,Washington,140,2.3,0.15
Washington,Atlanta,650,10.8,0.22
Atlanta,Miami,660,11.0,0.30
Miami,Houston,1449,24.1,0.35
Houston,LosAngeles,1920,32.0,0.40
```

**Note:** If this file doesn't exist, the system uses the built-in 10-city network.

---

## 📁 `data/output/` - Generated Reports

After running `python main.py`, results appear here automatically.

### File Format: `decisions_YYYYMMDD_HHMMSS.csv`

Example output file: `decisions_20260322_143022.csv`

```csv
Shipment ID,Route,Distance (mi),Decision,Risk Level,Disruption Prob (%),Delay Est (h),Confidence (%)
SH-0001,Houston → Miami,1449,MAINTAIN,MEDIUM,40.5,3.9,50.0
SH-0002,Houston → Philadelphia,1569,REROUTE,HIGH,78.0,7.7,70.0
SH-0003,Philadelphia → Houston,1569,REROUTE,HIGH,82.0,8.3,70.0
SH-0004,Atlanta → Houston,789,REROUTE,HIGH,96.8,8.7,70.0
SH-0005,Dallas → Chicago,920,REROUTE,HIGH,89.5,8.9,70.0
```

**Column Meanings:**

| Column | Meaning |
|--------|---------|
| `Shipment ID` | Unique identifier |
| `Route` | Origin → Destination |
| `Distance (mi)` | Miles |
| `Decision` | REROUTE / MAINTAIN / CONSIDER |
| `Risk Level` | LOW / MEDIUM / HIGH / CRITICAL |
| `Disruption Prob (%)` | 0-100% chance of disruption |
| `Delay Est (h)` | Expected delay in hours |
| `Confidence (%)` | Decision confidence |

---

### File Format: `decisions_YYYYMMDD_HHMMSS.json`

Full machine-readable output with complete agent reasoning.

```json
[
  {
    "shipment_id": "SH-0002",
    "decision": "REROUTE",
    "confidence": 0.70,
    "action": "Execute alternative route immediately",
    "monitoring": {
      "status": "normal",
      "risk_score": 0.22,
      "anomalies_detected": ["long_distance: 1569 miles"]
    },
    "prediction": {
      "has_disruption_probability": 0.78,
      "delay_estimate_hours": 7.7,
      "risk_level": "high",
      "confidence": 0.78,
      "prediction_reason": "pattern_match"
    },
    "optimization": {
      "current_route": "Houston -> Atlanta -> Washington -> Philadelphia",
      "optimized_route": "Houston -> Chicago -> Pittsburgh -> Philadelphia",
      "time_saved_hours": 0.0,
      "cost_saved_dollars": 0.0,
      "risk_reduction": 0.39
    },
    "expected_improvement": {
      "delay_avoided_hours": 0.0,
      "cost_saved_dollars": 0.0,
      "risk_reduction_percent": 39.0
    }
  }
]
```

---

### File Format: `simulation_summary.txt`

Human-readable summary report.

```
======================================================================
SCOP MVP - SIMULATION SUMMARY REPORT
======================================================================

Total Shipments Processed: 15

🎯 DECISION BREAKDOWN:
   • Rerouted: 8 (53.3%)
   • Maintained: 7 (46.7%)
   • Under Review: 0 (0.0%)

💰 OPTIMIZATION RESULTS:
   • Total Time Saved: 0.0 hours
   • Total Cost Saved: $0.00
   • Average Risk Reduction: 39.2%
   • Average Confidence: 60.0%

⚠️  RISK ASSESSMENT:
   • Critical: 0 (0.0%)
   • At Risk: 0 (0.0%)
   • Normal: 15 (100.0%)

🔮 PREDICTION ANALYTICS:
   • Average Disruption Probability: 55.0%
   • Average Delay Estimate: 5.3 hours
   • High-Risk Predictions: 7
```

---

## 🔍 How to Analyze Results

### Python Script Example

```python
import json
import pandas as pd

# Load CSV results
df = pd.read_csv('data/output/decisions_20260322_143022.csv')

# Find rerouted shipments
reroutes = df[df['Decision'] == 'REROUTE']
print(f"Rerouted: {len(reroutes)} shipments")

# Find high-risk shipments
high_risk = df[df['Risk Level'] == 'HIGH']
print(f"High risk: {len(high_risk)} shipments")

# Calculate statistics
print(f"Avg confidence: {df['Confidence (%)'].mean():.1f}%")
print(f"Avg disruption prob: {df['Disruption Prob (%)'].mean():.1f}%")

# Load JSON for detailed reasoning
with open('data/output/decisions_20260322_143022.json') as f:
    decisions = json.load(f)
    
# Print reasoning for first reroute decision
for d in decisions:
    if d['decision'] == 'REROUTE':
        print(f"\n{d['shipment_id']} Reasoning:")
        print(f"  Disruption Probability: {d['prediction']['has_disruption_probability']:.1%}")
        print(f"  Confidence: {d['confidence']:.1%}")
        break
```

---

## 📊 Dashboard Export

The Streamlit dashboard (`streamlit run app.py`) includes export buttons for CSV and JSON in the "Export Data" section.

Click **"Download CSV"** or **"Download JSON"** to save results locally.

---

## 🎓 Example: Analyzing Your Data

### Scenario: You have 5 real shipments

1. **Create** `data/raw/shipments.csv`:
```csv
shipment_id,origin,destination,distance_miles,planned_delivery_hours,inherent_risk
REAL-001,Houston,NewYork,1596,26.6,0.30
REAL-002,Boston,LosAngeles,3360,56.0,0.45
REAL-003,Miami,Chicago,1380,23.0,0.25
REAL-004,Dallas,Philadelphia,1560,26.0,0.35
REAL-005,Washington,Houston,1440,24.0,0.28
```

2. **Run** `python main.py`

3. **Check** `data/output/decisions_*.csv` for decisions

4. **Import to Dashboard** `streamlit run app.py` → Upload → View results

---

## 💾 Data Storage Best Practices

- **Keep raw data:** Don't delete `shipments.csv` after running
- **Archive outputs:** Move old results to `data/output/archive/`
- **Version control:** Use timestamps in filenames
- **Privacy:** Remove sensitive customer data before sharing
- **Backup:** Keep copies of important decision files

---

## 🚨 Troubleshooting Data Issues

### Problem: "City not found in network"

**Solution:** Use valid cities from the 10-city network:
```
NewYork, Boston, Philadelphia, Washington, Atlanta, Miami, 
Houston, Dallas, Chicago, LosAngeles
```

### Problem: CSV encoding error

**Solution:** Save CSV as UTF-8 without BOM:
```bash
# In Excel: Save As → CSV UTF-8 (Comma delimited)
# In Python: df.to_csv('file.csv', encoding='utf-8-sig')
```

### Problem: Missing columns in CSV

**Solution:** Verify your CSV has these exact columns:
- `shipment_id`
- `origin`
- `destination`
- `distance_miles`
- `planned_delivery_hours`
- `inherent_risk`

### Problem: Output not being generated

**Solution:** Check if `data/output/` folder exists:
```bash
mkdir -p data/output
python main.py
```

---

## 📝 Summary

| Need | What to Do |
|------|-----------|
| Run with synthetic data | Just run `python main.py` |
| Use your own shipments | Create `data/raw/shipments.csv` |
| Analyze results | Check `data/output/*.csv` |
| Full agent reasoning | Open `data/output/*.json` |
| Visual dashboard | Run `streamlit run app.py` |
| Custom network | Create `data/raw/network_edges.csv` |
| Train prediction model | Add `data/raw/historical_disruptions.csv` |

---

**Need help? Check the root README.md or run: `python main.py --help`**
