# Marketing Channel ROI & Funnel Analysis

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://marketing-roi-analysis-swethavenk79.streamlit.app)
[![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**Role this showcases:** Marketing Analyst / Product Analyst / Growth Analyst

---

## 🎯 Business Problem

A DTC brand is spending ₹50L per month across 5 marketing channels but lacks visibility into which channels actually drive profitable growth. The CMO needs clear, data-backed insights on where to reallocate budget for maximum return.

This project computes key marketing metrics (CAC, ROAS, ROI), builds an interactive dashboard, and produces a budget reallocation recommendation backed by real numbers.

---

## 📊 Live Demo

**Interactive Dashboard:** [marketing-roi-analysis-swethavenk79.streamlit.app](https://marketing-roi-analysis-swethavenk79.streamlit.app)

![ROAS by Channel](dashboard/static/roas_by_channel.png)

---

## 📈 KPIs Computed

| Metric | Formula | Business Meaning |
|--------|---------|------------------|
| **CTR** | clicks / impressions | Ad creative effectiveness |
| **Conversion Rate** | conversions / clicks | Landing page + offer fit |
| **CAC** | spend / conversions | Cost to acquire one customer |
| **ROAS** | revenue / spend | Return per ₹ spent |
| **ROI %** | (revenue − spend) / spend × 100 | True profitability |
| **Attribution Share** | channel conversions / total | Channel's contribution to total conversions |

---

## 🔑 Key Findings

1. **Email is the hidden gem:** 9% conversion rate, ₹2 average CAC, **64x ROAS** — yet only receives 0.4% of budget
2. **Influencer marketing is bleeding money:** Negative ROI (-57%) despite highest spend allocation (₹47L+ total)
3. **Paid Search delivers consistency:** 4.5% conversion rate, 2.5x ROAS, scalable with predictable returns
4. **Meta Ads drive awareness, not conversions:** 1.2% CTR, low conversion rate (2.4%) — better for top-of-funnel
5. **Organic Social shows untapped potential:** Zero spend, 2.8% conversion rate — content investment could scale this

---

## 💰 Budget Reallocation Recommendation

| Channel | Current % | Recommended % | Reason |
|---------|-----------|---------------|--------|
| Email | 0.4% | 8.0% | Highest ROI (6309%), near-zero CAC, 9% conversion rate — underinvested gem |
| Paid Search | 30.9% | 32.9% | Solid 4% conversion rate, consistent ROAS > 2x, scalable channel |
| Organic Social | 0.0% | 0.0% | Zero spend, steady conversions — maintain with content investment |
| Meta Ads | 24.6% | 20.0% | High impressions but low 1.2% CTR, awareness not conversion driver |
| Influencer | 44.0% | 33.6% | High spend, volatile results, 2 campaigns with negative ROI |

**Expected impact:** Shifting 20% of budget from low-ROI to high-ROI channels could improve overall portfolio ROAS from 1.5x to 2.5x, potentially adding ₹10-15L in monthly attributed revenue.

---

## 🚀 How to Run

```bash
# Step 1: Install dependencies
pip install -r requirements.txt

# Step 2: Generate the dataset
python data/generate_marketing_data.py

# Step 3: Run the analysis and generate charts
python src/marketing_analysis.py

# Step 4: Launch the interactive dashboard
streamlit run dashboard/streamlit_app.py
```

The dashboard will open in your browser at `http://localhost:8501`

---

## 📁 Project Structure

```
marketing-roi-analysis/
├── data/
│   ├── marketing.csv                 # Generated dataset (1,500+ rows)
│   └── generate_marketing_data.py    # Data generation script
├── src/
│   └── marketing_analysis.py         # Analysis engine
├── dashboard/
│   ├── streamlit_app.py              # Interactive dashboard
│   ├── data/
│   │   └── channel_summary.csv       # Aggregated metrics
│   └── static/
│       ├── roas_by_channel.png       # ROAS visualization
│       ├── cac_comparison.png        # CAC comparison chart
│       └── conversion_funnel.png     # Funnel analysis
├── README.md
└── requirements.txt
```

---

## 🛠️ Skills Demonstrated

| Skill | Evidence |
|-------|----------|
| **Marketing Analytics** | CAC, ROAS, CTR, conversion rate computation per channel |
| **Python / Pandas** | Data loading, validation, aggregation, metric computation |
| **Matplotlib / Seaborn** | ROAS charts, CAC comparisons, funnel visualizations |
| **Streamlit** | Interactive dashboard with filters, KPI tiles, scatter plots |
| **Attribution Modeling** | Last-click attribution with share-of-conversions analysis |
| **Business Judgment** | Budget reallocation recommendation with clear rationale |
| **Data Storytelling** | Color-coded charts, executive summary, caption annotations |
| **Input Validation** | try/except with clear error messages for missing data |

---

## 📊 Sample Output

```
======================================================================
   MARKETING CHANNEL ROI & FUNNEL ANALYSIS
   DTC Brand Marketing Performance Analysis - 2024
======================================================================

📥 STEP 1: Loading and Validating Data
----------------------------------------------------------------------
✅ Successfully loaded 1500 rows from data/marketing.csv

📊 STEP 2: Computing Per-Channel Metrics
----------------------------------------------------------------------

Metrics Summary:
                     spend  conversions  ...   roas  roi_percent
channel                                  ...                    
Email             44065.63        23904  ...  64.09      6309.21
Influencer      4776171.15        10848  ...   0.43       -56.70
Meta Ads        2672788.45        12987  ...   0.87       -12.89
Organic Social        0.00         1745  ...   0.00         0.00
Paid Search     3357755.71        33222  ...   2.54       153.60

⚠️  HIGH CAC ALERT (Avg CAC: ₹149.80, Threshold: ₹224.70)
------------------------------------------------------------
   🔴 Influencer: CAC = ₹440.28 (194% above average)

📊 STEP 3: Last-Click Attribution Analysis
----------------------------------------------------------------------

📊 LAST-CLICK ATTRIBUTION SHARE
------------------------------------------------------------
Channel               Conversions    Share %
------------------------------------------------------------
Paid Search                33,222      40.2%
Email                      23,904      28.9%
Meta Ads                   12,987      15.7%
Influencer                 10,848      13.1%
Organic Social              1,745       2.1%
------------------------------------------------------------
TOTAL                      82,706     100.0%
```

---

## 🔮 Next Steps

- **Connect real data:** Replace synthetic data with GA4 export or CRM attribution data
- **Multi-touch attribution:** Implement first-click or time-decay attribution models
- **Cohort analysis:** Add customer LTV by acquisition channel
- **A/B test tracking:** Integrate experiment data to measure campaign optimizations

---

## 📄 License

MIT License — free to use for portfolio projects and learning.
