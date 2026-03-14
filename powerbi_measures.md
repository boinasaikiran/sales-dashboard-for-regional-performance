# Power BI DAX Measures Reference
# Sales Dashboard for Regional Performance
# ==========================================
# Copy these into Power BI Desktop > New Measure

# ── BASIC KPIs ──────────────────────────────────────

Total Revenue = 
    SUM(sales[revenue])

Total Orders = 
    COUNTROWS(sales)

Avg Order Value = 
    DIVIDE([Total Revenue], [Total Orders])

Total Returns = 
    COUNTROWS(returns)

Return Rate % = 
    DIVIDE([Total Returns], [Total Orders]) * 100

# ── PROFITABILITY ────────────────────────────────────

Gross Profit = 
    SUMX(
        sales,
        (RELATED(products[unit_price]) - RELATED(products[cost_price])) * sales[quantity]
    )

Profit Margin % = 
    DIVIDE([Gross Profit], [Total Revenue]) * 100

# ── REGIONAL ────────────────────────────────────────

Revenue South = 
    CALCULATE([Total Revenue], sales[region] = "South")

MoM Revenue Change % = 
    VAR CurrentMonth = [Total Revenue]
    VAR PrevMonth = CALCULATE([Total Revenue],
                    DATEADD('Calendar'[Date], -1, MONTH))
    RETURN DIVIDE(CurrentMonth - PrevMonth, PrevMonth) * 100

# ── TREND ────────────────────────────────────────────

Revenue YTD = 
    TOTALYTD([Total Revenue], 'Calendar'[Date])

Revenue 3M Rolling Avg = 
    AVERAGEX(
        DATESINPERIOD('Calendar'[Date], LASTDATE('Calendar'[Date]), -3, MONTH),
        [Total Revenue]
    )
