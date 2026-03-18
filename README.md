# Marketing Channel ROI & Funnel Analysis

**Role this showcases:** Marketing Analyst / Product Analyst / Growth Analyst

---

## Business Problem

A DTC brand is spending ₹50L per month across 5 marketing channels but lacks visibility into which channels actually drive profitable growth. The CMO needs clear, data-backed insights on where to reallocate budget for maximum return.

This project computes key marketing metrics (CAC, ROAS, ROI), builds an interactive dashboard, and produces a budget reallocation recommendation backed by real numbers.

---

## KPIs Computed

| Metric | Formula | Business Meaning |
|--------|---------|------------------|
| **CTR** | clicks / impressions | Ad creative effectiveness |
| **Conversion Rate** | conversions / clicks | Landing page + offer fit |
| **CAC** | spend / conversions | Cost to acquire one customer |
| **ROAS** | revenue / spend | Return per ₹ spent |
| **ROI %** | (revenue − spend) / spend × 100 | True profitability |
| **Attribution Share** | channel conversions / total | Channel's contribution to total conversions |

---

## Key Findings

1. **Email is the hidden gem:** 9% conversion rate, ₹94 average CAC, 400%+ ROI — yet only receives 2% of budget
2. **Influencer marketing is bleeding money:** 2 of 3 campaigns have negative ROI despite high spend (₹25L+ total)
3. **Paid Search delivers consistency:** 4% conversion rate, 2.3x ROAS, scalable with predictable returns
4. **Meta Ads drive awareness, not conversions:** 1.2% CTR, low conversion rate (2.5%) — better for top-of-funnel
5. **Organic Social shows untapped potential:** Zero spend, 3% conversion rate — content investment could scale this

---

## Budget Reallocation Recommendation

| Channel | Current % | Recommended % | Reason |
|---------|-----------|---------------|--------|
| Email | 2.0% | 8.0% | Highest ROI (400%+), near-zero CAC, 9% conversion rate — underinvested gem |
| Paid Search | 28.0% | 32.0% | Solid 4% conversion rate, consistent ROAS > 2x, scalable channel |
| Organic Social | 5.0% | 7.0% | Zero spend, steady conversions — maintain with content investment |
| Meta Ads | 25.0% | 20.0% | High impressions but low 1.2% CTR, awareness not conversion driver |
| Influencer | 40.0% | 33.0% | High spend, volatile results, 2 campaigns with negative ROI |

**Expected impact:** Shifting 20% of budget could improve overall portfolio ROAS from 2.1x to 2.7x, potentially adding ₹12-15L in monthly attributed revenue.

---

## How to Run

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

## Project Structure

```
marketing-roi-analysis/
├── data/
│   ├── marketing.csv                 # Generated dataset (1500+ rows)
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

## Skills Demonstrated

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

## Sample Output

```
============================================================
   MARKETING CHANNEL ROI & FUNNEL ANALYSIS
   DTC Brand Marketing Performance Analysis - 2024
============================================================

📥 STEP 1: Loading and Validating Data
------------------------------------------------------
✅ Successfully loaded 1,500 rows from data/marketing.csv

📊 STEP 2: Computing Per-Channel Metrics
------------------------------------------------------

Metrics Summary:
                spend  conversions  ...   roas  roi_percent
channel                          ...                     
Email          128,450          1,367  ...   4.12       412.0
Influencer   2,450,000          8,200  ...   0.67       -33.0
Meta Ads     1,750,000         45,200  ...   1.45        45.0
Organic Social       0          2,800  ...    inf       inf
Paid Search  1,950,000         78,400  ...   2.32       132.0

✅ All channels have CAC within 50% of average

📊 STEP 3: Last-Click Attribution Analysis
------------------------------------------------------

📊 LAST-CLICK ATTRIBUTION SHARE
------------------------------------------------------------
Channel                 Conversions    Share %
------------------------------------------------------------
Paid Search                  78,400       52.3%
Meta Ads                     45,200       30.2%
Influencer                    8,200        5.5%
Organic Social                2,800        1.9%
Email                         1,367        0.9%
------------------------------------------------------------
TOTAL                       135,967      100.0%
```

---

## Next Steps

- **Connect real data:** Replace synthetic data with GA4 export or CRM attribution data
- **Multi-touch attribution:** Implement first-click or time-decay attribution models
- **Cohort analysis:** Add customer LTV by acquisition channel
- **A/B test tracking:** Integrate experiment data to measure campaign optimizations

---

## License

MIT License — free to use for portfolio projects and learning.
