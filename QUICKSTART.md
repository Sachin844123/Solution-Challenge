# 🚀 SCOP MVP - Quick Start Guide

## For Non-Technical Users

This guide walks you through running the **interactive SCOP dashboard** in 5 minutes, with NO coding knowledge required!

---

## ✅ Prerequisites

### Step 1: Install Python

Download and install Python 3.8+ from https://www.python.org/downloads/

**Important:** Check "Add Python to PATH" during installation!

ℹ️ **Have Python already?** Run this in your terminal/PowerShell to verify:
```
python --version
```

Should show: `Python 3.8.x` or higher

---

### Step 2: Navigate to Project Folder

Open **PowerShell** or **Command Prompt** and go to the project:

```
cd "e:\Codes\solution challenge\scop_mvp"
```

You should see:
```
📂 scop_mvp/
   ├─ agents/
   ├─ tools/
   ├─ data/
   ├─ app.py
   ├─ main.py
   └─ requirements.txt
```

---

## 🎬 Running the Dashboard

### Step 1: Install Dependencies (One-time only)

```
pip install -r requirements.txt
```

⏱️ Takes ~2 minutes (downloads: pandas, streamlit, scikit-learn, etc.)

---

### Step 2: Launch Dashboard

```
streamlit run app.py
```

📝 **What you should see:**

```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://127.0.0.1:8501
```

---

### Step 3: Open in Browser

Click the link or manually open your browser and go to:

```
http://localhost:8501
```

**Dashboard should load!** 🎉

---

## 🎮 Using the Dashboard

### Left Sidebar (⚙️ Control Panel)

**Run Simulation** button
- Click to generate new results
- ~5 seconds to complete

**Number of Shipments**
- Choose 5-50 shipments to analyze
- Default: 15

**Disruption Probability (%)**
- Set chance of disruptions: 10-100%
- Default: 40%

---

### Main Dashboard View

After clicking **"🚀 Run Simulation"**, you'll see:

#### 📊 Key Metrics (Top Row)

```
Total Shipments     Rerouted (%)      Maintained (%)    High Risk        Avg Confidence
     15                   8                    7           3              60.1%
```

#### 🎯 Decision Breakdown (Left Chart)

- **Red pie slice:** Rerouted shipments (53.3%)
- **Green pie slice:** Maintained shipments (46.7%)
- Hover over to see counts

#### ⚠️ Risk Assessment (Right Chart)

- **Low Risk:** Green bars
- **Medium Risk:** Yellow bars
- **High Risk:** Orange bars
- **Critical:** Red bars

#### 📋 Detailed Table (Middle)

```
Shipment ID  Route              Distance  Decision   Risk Level  Disruption Prob
SH-0001      Houston → Miami    1449      MAINTAIN   MEDIUM      40.5%
SH-0002      Houston → Philly   1569      REROUTE    HIGH         78.0%
...
```

Click column headers to sort!

#### 🔍 Agent Insights (Bottom Tabs)

**Monitoring Tab:**
- What disruptions were detected?
- Which shipments had high risk?

**Prediction Tab:**
- ML predictions for each shipment
- Delay time estimates
- Confidence levels

**Optimization Tab:**
- Route recommendations
- Potential time/cost savings

---

## 💾 Exporting Results

At the bottom of the dashboard, find **"Export Data"** section:

### Download CSV
```
Click: 📥 Download CSV
```
- Opens file: `scop_decisions_YYYYMMDD_HHMMSS.csv`
- Open in **Excel** to analyze
- Can copy/paste, create charts, filter

### Download JSON
```
Click: 📥 Download JSON
```
- Technical format with full agent reasoning
- For developers/data scientists

---

## 📝 Example Workflow

### Scenario 1: Run Default Simulation

1. Open Dashboard
2. Click **"🚀 Run Simulation"** (keep defaults)
3. Wait 5 seconds ⏳
4. **Results appear instantly!**
5. Explore the charts and table
6. Click **"📥 Download CSV"** to save

### Scenario 2: Test with More Shipments

1. Set "Number of Shipments" to 30
2. Set "Disruption Probability (%)" to 60%
3. Click **"🚀 Run Simulation"**
4. Wait 10 seconds ⏳
5. Compare results with 15-shipment run

### Scenario 3: Analyze Using Excel

1. Run simulation, download CSV
2. Open in **Microsoft Excel**
3. Create your own charts
4. Sort by "Decision" or "Risk Level"
5. Filter to see only high-risk shipments

---

## 🛑 Stopping the Dashboard

### Method 1: Close Browser Tab
- Just close the tab, dashboard stops

### Method 2: Stop Terminal
- In PowerShell/Command Prompt: Press **Ctrl + C**
- Shows: `Stopping...` then stops

### Restart
```
streamlit run app.py
```

---

## ❌ Troubleshooting

### Problem: "Command not found: streamlit"

**Solution:**
```
pip install streamlit plotly
```

### Problem: Port 8501 already in use

**Solution:**
```
streamlit run app.py --server.port 8502
```

Then visit: `http://localhost:8502`

### Problem: Dashboard won't load

**Solution:**
1. Close browser tab
2. Stop terminal (Ctrl+C)
3. Run again: `streamlit run app.py`

### Problem: Charts not showing

**Solution:**
```
pip install --upgrade plotly
streamlit run app.py
```

---

## 📚 Next Steps

### Want to Use Your Own Data?

1. Create file: `data/raw/shipments.csv`
2. Add your shipments in CSV format
3. Run simulation - system auto-loads your data!

See [data/README.md](data/README.md) for format details.

### Want to Run Command-Line Version?

```
python main.py
```

Shows detailed agent reasoning in terminal (no UI).

### Want to Understand How It Works?

Read [README.md](README.md) for:
- 🤖 Agent explanations
- 🏗️ System architecture
- 💡 Decision-making logic

---

## 🆘 Need Help?

| Issue | File To Read |
|-------|--------------|
| Dashboard won't open | This file (you're here!) |
| Want to use your data | `data/README.md` |
| Want to understand MVP | `README.md` |
| Want to modify code | `agents/*.py` |

---

## 🎉 You're Ready!

```
cd "e:\Codes\solution challenge\scop_mvp"
streamlit run app.py
```

**Then open:** http://localhost:8501

**Enjoy exploring AI-powered supply chain optimization!** 🚀

---

**Questions or feedback?** Check the main README.md or explore the agent code!
