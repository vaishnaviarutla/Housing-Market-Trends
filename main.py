import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as iplot
from plotly.subplots import make_subplots

# =====================================================================
# STEP 1: Generate Mock Housing Market Data (For Demonstration)
# =====================================================================
# If you have your own data, replace this section by loading your file:
# df = pd.read_csv('your_housing_data.csv')

np.random.seed(42)
dates = pd.date_range(start="2021-01-01", end="2026-03-01", freq="ME")
regions = ["Northeast", "Midwest", "South", "West"]

data_list = []
for region in regions:
    # Generate random baseline metrics with trends over time
    base_price = 300000 if region != "West" else 500000
    prices = [base_price + (i * 2500) + np.random.normal(0, 8000) for i in range(len(dates))]
    inventory = [np.random.randint(1500, 4000) - (i * 10) for i in range(len(dates))]
    sales = [np.random.randint(800, 2000) + np.random.normal(0, 50) for i in range(len(dates))]
    
    for date, price, inv, sls in zip(dates, prices, inventory, sales):
        data_list.append({
            "Date": date,
            "Region": region,
            "Median_Sale_Price": round(price, 2),
            "Active_Inventory": inv,
            "Homes_Sold": int(sls)
        })

df = pd.DataFrame(data_list)

# =====================================================================
# STEP 2: Calculate Market Trend Metrics
# =====================================================================
# Sort by Region and Date to ensure calculations are sequentially accurate
df = df.sort_values(by=["Region", "Date"]).reset_index(drop=True)

# Calculate Year-over-Year (YoY) Price Growth (12 months ago shift)
df["Price_YoY_Growth_Pct"] = df.groupby("Region")["Median_Sale_Price"].pct_change(periods=12) * 100

# Calculate Months of Supply (Inventory divided by Sales)
# A healthy real estate market typically has 4 to 6 months of supply
df["Months_of_Supply"] = df["Active_Inventory"] / df["Homes_Sold"]

print("--- Sample Processed Housing Data ---")
print(df.tail())


# =====================================================================
# STEP 3: Create Visualizations & Market Dashboard
# =====================================================================

# Chart 1: Median Sale Price Trends Over Time by Region
fig_price = px.line(
    df, 
    x="Date", 
    y="Median_Sale_Price", 
    color="Region",
    title="Median Home Sale Price Trends (By Region)",
    labels={"Median_Sale_Price": "Median Sale Price ($)", "Date": "Timeline"},
    template="plotly_white"
)
fig_price.show()


# Chart 2: Inventory Shortage vs. Sales Volume (Dual Axis Chart)
# Focusing on the overall national market trend
national_df = df.groupby("Date").agg({
    "Active_Inventory": "sum",
    "Homes_Sold": "sum"
}).reset_index()

fig_supply = make_subplots(specs=[[{"secondary_y": True}]])

# Add Active Inventory Bars
fig_supply.add_trace(
    iplot.Bar(x=national_df["Date"], y=national_df["Active_Inventory"], name="Active Inventory", marker_color="lightblue"),
    secondary_y=False,
)

# Add Homes Sold Line
fig_supply.add_trace(
    iplot.Scatter(x=national_df["Date"], y=national_df["Homes_Sold"], name="Monthly Sales Volume", line=dict(color="orange", width=3)),
    secondary_y=True,
)

fig_supply.update_layout(
    title_text="National Housing Supply vs. Demand Dynamics",
    template="plotly_white",
    xaxis_title="Date",
    legend=dict(x=0.01, y=0.99)
)
fig_supply.update_yaxes(title_text="Total Active Inventory Units", secondary_y=False)
fig_supply.update_yaxes(title_text="Total Closed Home Sales", secondary_y=True)
fig_supply.show()


# Chart 3: Year-Over-Year Price Growth Trajectory
fig_growth = px.line(
    df.dropna(), 
    x="Date", 
    y="Price_YoY_Growth_Pct", 
    color="Region",
    title="Year-over-Year (YoY) Median Price Growth Rate (%)",
    labels={"Price_YoY_Growth_Pct": "YoY Growth Rate (%)"},
    template="plotly_white"
)
# Add a baseline threshold line at 0% to clearly show market corrections/declines
fig_growth.add_hline(y=0, line_dash="dash", line_color="red", annotation_text="0% Neutral Line")
fig_growth.show()
