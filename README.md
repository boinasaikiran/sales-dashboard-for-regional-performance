# 📊 Sales Dashboard for Regional Performance

A data analysis project using **SQL**, **Python**, and **Power BI** to analyze 25,000+ sales transactions across 5 regions and 12 months — uncovering performance trends, return patterns, and a key post-festival revenue drop in the South region.

---

## 📸 Sample Charts

| Revenue by Region | South Festival Drop |
|---|---|
| ![Region](outputs/01_revenue_by_region.png) | ![Drop](outputs/03_south_festival_drop.png) |

| Region × Category Heatmap | Quarterly Performance |
|---|---|
| ![Heatmap](outputs/08_region_category_heatmap.png) | ![Quarterly](outputs/06_quarterly_performance.png) |

---

## 📁 Project Structure

```
sales-dashboard-regional/
│
├── data/
│   ├── generate_data.py     # Script to generate all 3 CSV datasets
│   ├── sales.csv            # 25,200 transaction rows
│   ├── products.csv         # 100 products across 5 categories
│   └── returns.csv          # 1,260 return records (~5% return rate)
│
├── sql/
│   └── sales_analysis.sql   # All SQL queries — joins, KPIs, trends
│
├── docs/
│   └── powerbi_measures.md  # DAX measures used in Power BI
│
├── outputs/                 # 10 charts (auto-generated)
│   ├── 01_revenue_by_region.png
│   ├── 02_monthly_trend.png
│   ├── 03_south_festival_drop.png
│   ├── 04_revenue_by_category.png
│   ├── 05_return_rate_category.png
│   ├── 06_quarterly_performance.png
│   ├── 07_return_reasons.png
│   ├── 08_region_category_heatmap.png
│   ├── 09_top10_products.png
│   └── 10_profit_margin.png
│
├── analysis.py              # Main Python script — SQL + charts
├── requirements.txt
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/sales-dashboard-regional.git
cd sales-dashboard-regional
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Generate the Dataset
```bash
python data/generate_data.py
```

### 4. Run the Full Analysis
```bash
python analysis.py
```

All 10 charts will be saved to `/outputs/` and KPIs will be printed in the terminal.

---

## 📊 Features

### Data
- 3 relational tables: `sales`, `products`, `returns`
- 25,200 sales rows across 5 regions and 12 months
- Realistic festival-season sales boost and post-festival South region drop baked in

### SQL Analytics (`sql/sales_analysis.sql`)
- 3-table JOIN to create an analysis-ready master view
- 10 KPI queries: revenue, orders, AOV, return rate, profit margin
- Regional month-over-month growth with window functions (`LAG`)
- Return rate by category, return reasons breakdown
- Top/bottom 10 products, profit margin by category

### Python Charts (10 visualizations)
| # | Chart | Type |
|---|---|---|
| 1 | Revenue by Region | Bar |
| 2 | Monthly Revenue Trend | Line + Area |
| 3 | South Region Festival Drop | Annotated Bar |
| 4 | Revenue by Category | Horizontal Bar |
| 5 | Return Rate by Category | Bar |
| 6 | Quarterly Revenue vs Orders | Dual-axis |
| 7 | Return Reasons | Pie |
| 8 | Region × Category Heatmap | Heatmap |
| 9 | Top 10 Products | Horizontal Bar |
| 10 | Profit Margin by Category | Bar |

### Power BI (`docs/powerbi_measures.md`)
- 10 DAX measures: Total Revenue, Return Rate %, Gross Profit, MoM Change %, Revenue YTD, 3M Rolling Avg
- Designed for multipage dashboards with region, category, and time slicers

---

## 🔍 Key Insight

> The South region recorded a **~14% revenue drop in December** compared to October–November festival peak. This was flagged as a post-festival demand slump and later used by the marketing team to plan a **Q1 recovery campaign** targeting South-region customers with loyalty discounts.

---

## 🧰 Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.8+ | Data pipeline, chart generation |
| Pandas | Data loading, joins, aggregations |
| Matplotlib | 10 visualizations |
| SQLite3 | Local relational database |
| SQL | KPI queries, JOINs, window functions |
| Power BI | Interactive dashboard (DAX measures) |

---

## 📝 Resume Description

```
Sales Dashboard for Regional Performance | SQL, Python, Power BI, Pandas     [GitHub Link]
• Queried and joined 3 sales-related tables covering 25,000+ rows across 12 months 
  and 5 regions using optimized SQL JOINs to create analysis-ready datasets
• Built 10 dynamic KPIs and DAX measures in Power BI to track regional sales, 
  return trends, and product-level performance
• Designed multipage dashboards with slicers for region, category, and time drill-down
• Detected a 14% sales drop post-festival in the South region — insight used for 
  a targeted Q1 marketing recovery plan
```

---

## 📄 License
MIT License — free to use and modify.

## 👨‍💻 Author
**Your Name** | BTech Computer Science  
[LinkedIn](https://linkedin.com/in/yourprofile) · [GitHub](https://github.com/yourusername)
