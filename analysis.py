"""
analysis.py
===========
Runs SQL queries on the sales dataset and generates
10 visualizations that mirror a Power BI dashboard.
"""

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import os

# ── CONFIG ──────────────────────────────────────────
DB_FILE    = "data/sales.db"
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

PALETTE = ["#2563eb", "#16a34a", "#dc2626", "#d97706", "#7c3aed"]
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False,
                     "axes.spines.right": False})


# ── LOAD DATA INTO SQLITE ────────────────────────────
def load_data():
    conn = sqlite3.connect(DB_FILE)
    for name in ["sales", "products", "returns"]:
        df = pd.read_csv(f"data/{name}.csv")
        df.to_sql(name, conn, if_exists="replace", index=False)
    print("✅ Data loaded into SQLite")
    return conn


# ── KPI SUMMARY ──────────────────────────────────────
def print_kpis(conn):
    kpis = {
        "Total Revenue":    "SELECT ROUND(SUM(revenue),2) FROM sales",
        "Total Orders":     "SELECT COUNT(*) FROM sales",
        "Avg Order Value":  "SELECT ROUND(AVG(revenue),2) FROM sales",
        "Total Returns":    "SELECT COUNT(*) FROM returns",
        "Return Rate %":    """SELECT ROUND(COUNT(r.return_id)*100.0/COUNT(s.sale_id),2)
                               FROM sales s LEFT JOIN returns r ON s.sale_id=r.sale_id""",
    }
    print("\n" + "="*45)
    print("  📊  KEY PERFORMANCE INDICATORS")
    print("="*45)
    for k, q in kpis.items():
        val = pd.read_sql(q, conn).iloc[0, 0]
        print(f"  {k:<20}: {val:>10}")
    print("="*45)


# ── CHARTS ───────────────────────────────────────────

def chart_revenue_by_region(conn):
    df = pd.read_sql("""
        SELECT region, ROUND(SUM(revenue)/1e6,2) AS revenue_M
        FROM sales GROUP BY region ORDER BY revenue_M DESC
    """, conn)
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(df["region"], df["revenue_M"], color=PALETTE, edgecolor="white", width=0.6)
    for b in bars:
        ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.3,
                f"₹{b.get_height():.1f}M", ha="center", fontsize=9)
    ax.set_title("Total Revenue by Region (₹ Millions)", fontsize=13, pad=10)
    ax.set_ylabel("Revenue (₹ Millions)")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/01_revenue_by_region.png", dpi=150)
    plt.close()
    print("  💾 01_revenue_by_region.png")


def chart_monthly_trend(conn):
    df = pd.read_sql("""
        SELECT month, MIN(date) AS d, ROUND(SUM(revenue)/1e6,2) AS rev
        FROM sales GROUP BY month ORDER BY d
    """, conn)
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(df["month"], df["rev"], color="#2563eb", linewidth=2.5, marker="o", markersize=6)
    ax.fill_between(df["month"], df["rev"], alpha=0.12, color="#2563eb")
    ax.set_title("Monthly Revenue Trend 2024 (₹ Millions)", fontsize=13, pad=10)
    ax.set_ylabel("Revenue (₹ Millions)")
    plt.xticks(rotation=30, ha="right")
    ax.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/02_monthly_trend.png", dpi=150)
    plt.close()
    print("  💾 02_monthly_trend.png")


def chart_south_drop(conn):
    df = pd.read_sql("""
        SELECT month, MIN(date) AS d, ROUND(SUM(revenue)/1e6,2) AS rev
        FROM sales WHERE region='South' GROUP BY month ORDER BY d
    """, conn)
    colors = ["#dc2626" if m == "December" else "#2563eb" for m in df["month"]]
    fig, ax = plt.subplots(figsize=(12, 5))
    bars = ax.bar(df["month"], df["rev"], color=colors, edgecolor="white", width=0.65)
    ax.annotate("⚠ 14% drop\npost-festival",
                xy=(11, df[df["month"]=="December"]["rev"].values[0]),
                xytext=(9.5, df["rev"].max()*0.85),
                arrowprops=dict(arrowstyle="->", color="red"),
                color="red", fontsize=9, fontweight="bold")
    ax.set_title("South Region — Monthly Revenue (Festival Drop Highlighted)", fontsize=13)
    ax.set_ylabel("Revenue (₹ Millions)")
    plt.xticks(rotation=30, ha="right")
    ax.grid(axis="y", alpha=0.25)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/03_south_festival_drop.png", dpi=150)
    plt.close()
    print("  💾 03_south_festival_drop.png")


def chart_category_revenue(conn):
    df = pd.read_sql("""
        SELECT category, ROUND(SUM(revenue)/1e6,2) AS rev
        FROM sales GROUP BY category ORDER BY rev DESC
    """, conn)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(df["category"], df["rev"], color=PALETTE, edgecolor="white")
    for i, v in enumerate(df["rev"]):
        ax.text(v+0.2, i, f"₹{v:.1f}M", va="center", fontsize=9)
    ax.set_title("Revenue by Product Category (₹ Millions)", fontsize=13, pad=10)
    ax.set_xlabel("Revenue (₹ Millions)")
    ax.grid(axis="x", alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/04_revenue_by_category.png", dpi=150)
    plt.close()
    print("  💾 04_revenue_by_category.png")


def chart_return_rate(conn):
    df = pd.read_sql("""
        SELECT s.category,
               COUNT(DISTINCT s.sale_id) AS sales,
               COUNT(DISTINCT r.return_id) AS returns,
               ROUND(COUNT(DISTINCT r.return_id)*100.0/COUNT(DISTINCT s.sale_id),2) AS rate
        FROM sales s LEFT JOIN returns r ON s.sale_id=r.sale_id
        GROUP BY s.category ORDER BY rate DESC
    """, conn)
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(df["category"], df["rate"], color=["#dc2626" if r > 5 else "#16a34a"
                                                      for r in df["rate"]], edgecolor="white")
    for b in bars:
        ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.05,
                f"{b.get_height():.1f}%", ha="center", fontsize=9)
    ax.set_title("Return Rate by Category (%)", fontsize=13, pad=10)
    ax.set_ylabel("Return Rate (%)")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/05_return_rate_category.png", dpi=150)
    plt.close()
    print("  💾 05_return_rate_category.png")


def chart_quarterly(conn):
    df = pd.read_sql("""
        SELECT quarter, ROUND(SUM(revenue)/1e6,2) AS rev,
               COUNT(sale_id) AS orders
        FROM sales GROUP BY quarter ORDER BY quarter
    """, conn)
    x = np.arange(len(df))
    fig, ax1 = plt.subplots(figsize=(8, 5))
    ax2 = ax1.twinx()
    ax1.bar(x, df["rev"], color="#2563eb", alpha=0.8, width=0.4, label="Revenue (₹M)")
    ax2.plot(x, df["orders"], color="#dc2626", linewidth=2.5, marker="s",
             markersize=7, label="Orders")
    ax1.set_xticks(x)
    ax1.set_xticklabels(df["quarter"])
    ax1.set_ylabel("Revenue (₹ Millions)", color="#2563eb")
    ax2.set_ylabel("Number of Orders", color="#dc2626")
    ax1.set_title("Quarterly Revenue vs Orders", fontsize=13, pad=10)
    fig.legend(loc="upper left", bbox_to_anchor=(0.1, 0.92))
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/06_quarterly_performance.png", dpi=150)
    plt.close()
    print("  💾 06_quarterly_performance.png")


def chart_return_reasons(conn):
    df = pd.read_sql("""
        SELECT return_reason, COUNT(*) AS cnt
        FROM returns GROUP BY return_reason ORDER BY cnt DESC
    """, conn)
    fig, ax = plt.subplots(figsize=(7, 7))
    wedges, texts, autos = ax.pie(df["cnt"], labels=df["return_reason"],
                                   autopct="%1.1f%%", colors=PALETTE,
                                   startangle=140,
                                   wedgeprops=dict(edgecolor="white", linewidth=1.5))
    ax.set_title("Return Reasons Distribution", fontsize=13, pad=12)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/07_return_reasons.png", dpi=150)
    plt.close()
    print("  💾 07_return_reasons.png")


def chart_region_category_heatmap(conn):
    df = pd.read_sql("""
        SELECT region, category, ROUND(SUM(revenue)/1e6,2) AS rev
        FROM sales GROUP BY region, category
    """, conn)
    pivot = df.pivot(index="region", columns="category", values="rev")
    fig, ax = plt.subplots(figsize=(10, 5))
    im = ax.imshow(pivot.values, cmap="Blues", aspect="auto")
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_yticks(range(len(pivot.index)))
    ax.set_xticklabels(pivot.columns, rotation=30, ha="right")
    ax.set_yticklabels(pivot.index)
    for i in range(len(pivot.index)):
        for j in range(len(pivot.columns)):
            ax.text(j, i, f"₹{pivot.values[i,j]:.1f}M",
                    ha="center", va="center", fontsize=8,
                    color="white" if pivot.values[i,j] > pivot.values.max()*0.6 else "black")
    plt.colorbar(im, ax=ax, label="Revenue (₹M)")
    ax.set_title("Revenue Heatmap — Region × Category", fontsize=13, pad=10)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/08_region_category_heatmap.png", dpi=150)
    plt.close()
    print("  💾 08_region_category_heatmap.png")


def chart_top10_products(conn):
    df = pd.read_sql("""
        SELECT p.product_name, p.category, ROUND(SUM(s.revenue)/1e3,1) AS rev_K
        FROM sales s JOIN products p ON s.product_id=p.product_id
        GROUP BY p.product_name ORDER BY rev_K DESC LIMIT 10
    """, conn)
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = [PALETTE[["Electronics","Clothing","Furniture","Grocery","Sports"].index(c)]
              for c in df["category"]]
    ax.barh(df["product_name"][::-1], df["rev_K"][::-1], color=colors[::-1], edgecolor="white")
    ax.set_title("Top 10 Products by Revenue (₹ Thousands)", fontsize=13, pad=10)
    ax.set_xlabel("Revenue (₹ Thousands)")
    ax.grid(axis="x", alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/09_top10_products.png", dpi=150)
    plt.close()
    print("  💾 09_top10_products.png")


def chart_profit_margin(conn):
    df = pd.read_sql("""
        SELECT p.category,
               ROUND(SUM((p.unit_price-p.cost_price)*s.quantity)*100.0/SUM(s.revenue),2) AS margin
        FROM sales s JOIN products p ON s.product_id=p.product_id
        GROUP BY p.category ORDER BY margin DESC
    """, conn)
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(df["category"], df["margin"],
                  color=["#16a34a" if m >= 30 else "#d97706" for m in df["margin"]],
                  edgecolor="white", width=0.55)
    for b in bars:
        ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.3,
                f"{b.get_height():.1f}%", ha="center", fontsize=10)
    ax.set_title("Gross Profit Margin by Category (%)", fontsize=13, pad=10)
    ax.set_ylabel("Margin (%)")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/10_profit_margin.png", dpi=150)
    plt.close()
    print("  💾 10_profit_margin.png")


# ── MAIN ─────────────────────────────────────────────
def main():
    print("\n📊  Sales Dashboard — Regional Performance Analysis\n" + "─"*50)
    conn = load_data()
    print_kpis(conn)
    print("\n🎨  Generating charts...")
    chart_revenue_by_region(conn)
    chart_monthly_trend(conn)
    chart_south_drop(conn)
    chart_category_revenue(conn)
    chart_return_rate(conn)
    chart_quarterly(conn)
    chart_return_reasons(conn)
    chart_region_category_heatmap(conn)
    chart_top10_products(conn)
    chart_profit_margin(conn)
    conn.close()
    print(f"\n✅  Done! All charts saved to /{OUTPUT_DIR}/")

if __name__ == "__main__":
    main()
