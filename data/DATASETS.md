# 🆓 Free Datasets for SCOP — Supply Chain Optimization

This guide lists the best **free, publicly available** datasets to upgrade the SCOP project from synthetic to real-world data.

---

## ⭐ Recommended: DataCo SMART Supply Chain (Best Fit)

| Detail | Info |
|---|---|
| **Source** | Kaggle |
| **URL** | https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis |
| **Size** | 180,519 rows × 53 columns |
| **License** | CC0 Public Domain |
| **Key column** | `Late_delivery_risk` (0/1 binary label — perfect for our ML!) |

### Why it's ideal
- Has explicit **late delivery risk label** → maps directly to our `disruption` prediction target
- Contains shipping mode, customer region, order date, product category, freight cost
- Large enough for proper ML cross-validation

### How to use
1. Go to the Kaggle URL above (free account required)
2. Download `DataCoSupplyChainDataset.csv`
3. Place it in `data/raw/DataCoSupplyChainDataset.csv`
4. Run the simulation — SCOP auto-detects it!

---

## 2. USAID Supply Chain Shipment Pricing

| Detail | Info |
|---|---|
| **Source** | Kaggle / USAID |
| **URL** | https://www.kaggle.com/datasets/divyeshardeshana/supply-chain-shipment-pricingdata |
| **Size** | ~10,000 rows |
| **License** | Public Domain (US Government) |
| **Key columns** | `Weight (Kilograms)`, `Freight Cost (USD)`, `Shipment Mode` |

### How to use
1. Download `supply_chain_shipment_pricingdata.csv`
2. Place in `data/raw/` — SCOP auto-detects USAID format

---

## 3. Olist Brazilian E-Commerce (Large Dataset)

| Detail | Info |
|---|---|
| **Source** | Kaggle |
| **URL** | https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce |
| **Size** | 100,000+ orders |
| **License** | CC BY-NC-SA 4.0 |
| **Key columns** | `order_delivered_customer_date`, `order_estimated_delivery_date`, freight value |

### Notes
- Has actual delivery vs estimated → derive `disruption = actual > estimated`
- Requires joining multiple CSVs; needs custom preprocessing

---

## 4. Global Superstore Logistics

| Detail | Info |
|---|---|
| **Source** | Kaggle |
| **URL** | https://www.kaggle.com/datasets/apoorvaappz/global-super-store-dataset |
| **Size** | ~51,000 rows |
| **License** | Public |
| **Key columns** | Ship Mode, Shipping Cost, Days to Ship, Region |

---

## 5. US Bureau of Transportation Statistics (Freight)

| Detail | Info |
|---|---|
| **Source** | US Government (BTS) |
| **URL** | https://www.bts.gov/topics/freight-transportation |
| **Size** | Varies by dataset |
| **License** | Public Domain |

- Official US freight volumes and delay statistics
- Good for understanding macro disruption patterns by region/season

---

## 📂 How SCOP Loads Datasets

```
data/
└── raw/
    ├── DataCoSupplyChainDataset.csv    ← SCOP auto-detects as "dataco"
    ├── supply_chain_shipment.csv       ← SCOP auto-detects as "usaid"
    └── any_generic.csv                 ← works if has distance_miles + risk_score
```

The `DatasetManager` in `tools/data_loader.py` automatically:
1. Scans `data/raw/` for CSVs
2. Detects dataset format from column names
3. Maps columns to SCOP's standard schema
4. Falls back to 500-sample synthetic data if no CSV is found

---

## 🏆 Quick Setup (Recommended Path)

```bash
# 1. Download DataCo dataset from Kaggle
# 2. Place CSV in project
cp ~/Downloads/DataCoSupplyChainDataset.csv data/raw/

# 3. Run enhanced simulation
streamlit run app.py

# The ML Performance tab will show:
# - Real model accuracy trained on 180k real supply chain records
# - Feature importances from actual data patterns
```
