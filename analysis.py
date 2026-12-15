"""
analysis.py
The "analysis" part of the project.
  - pandas   : reads the sales table and does the calculations
  - matplotlib: draws the charts
"""

import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

CHART_NAMES = [
    "Monthly Sales Trend",
    "Sales by Category",
    "Top 5 Products",
    "Sales by Day of Week",
]

COLORS = ["#2980b9", "#27ae60", "#e67e22", "#c0392b",
          "#8e44ad", "#16a085", "#f39c12", "#7f8c8d"]
MAIN_COLOR = "#2980b9"


# ---------------------------------------------------------------
# LOADING DATA INTO PANDAS
# ---------------------------------------------------------------
def load_dataframe(conn):
    """Read the whole sales table into a pandas DataFrame (a table in memory)."""
    df = pd.read_sql_query(
        "SELECT id, date, product, category, quantity, unit_price, total FROM sales", conn)
    df["date"] = pd.to_datetime(df["date"])
    return df


# ---------------------------------------------------------------
# KEY NUMBERS
# ---------------------------------------------------------------
def summary_stats(df):
    """Return a dictionary of key numbers, or None if there is no data."""
    if df.empty:
        return None

    by_product = df.groupby("product")["total"].sum()
    by_category = df.groupby("category")["total"].sum()
    by_month = df.groupby(df["date"].dt.strftime("%Y-%m"))["total"].sum()

    return {
        "Total Revenue": f"{df['total'].sum():,.2f}",
        "Total Orders": f"{len(df):,}",
        "Units Sold": f"{int(df['quantity'].sum()):,}",
        "Average Sale Value": f"{df['total'].mean():,.2f}",
        "Best Product": by_product.idxmax(),
        "Best Category": by_category.idxmax(),
        "Best Month": by_month.idxmax(),
    }


# ---------------------------------------------------------------
# CHARTS
# ---------------------------------------------------------------
def _new_figure():
    # "constrained" layout keeps labels inside the picture when the window is resized
    return Figure(figsize=(6.5, 4.4), dpi=100, layout="constrained")


def _style_axes(ax, money_axis="y"):
    """Small clean-up shared by all bar and line charts."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    formatter = FuncFormatter(lambda value, pos: f"{value:,.0f}")
    if money_axis == "y":
        ax.yaxis.set_major_formatter(formatter)
        ax.grid(axis="y", alpha=0.3)
    else:
        ax.xaxis.set_major_formatter(formatter)
        ax.grid(axis="x", alpha=0.3)


def empty_figure():
    fig = _new_figure()
    ax = fig.add_subplot(111)
    ax.text(0.5, 0.5, "No sales data to display.\nAdd records or load sample data.",
            ha="center", va="center", fontsize=12, color="#7f8c8d")
    ax.axis("off")
    return fig


def monthly_trend(df):
    fig = _new_figure()
    ax = fig.add_subplot(111)
    # Add up the sales of each month ("MS" = Month Start)
    monthly = df.set_index("date")["total"].resample("MS").sum()
    positions = range(len(monthly))

    ax.plot(positions, monthly.values, marker="o", linewidth=2, color=MAIN_COLOR)
    ax.fill_between(positions, monthly.values, alpha=0.12, color=MAIN_COLOR)
    ax.set_xticks(list(positions))
    ax.set_xticklabels(monthly.index.strftime("%b %Y"), rotation=45, ha="right")
    ax.set_title("Monthly Sales Trend", fontweight="bold")
    ax.set_ylabel("Sales amount")
    _style_axes(ax, "y")
    return fig


def category_share(df):
    fig = _new_figure()
    ax = fig.add_subplot(111)
    by_category = df.groupby("category")["total"].sum().sort_values(ascending=False)
    colors = [COLORS[i % len(COLORS)] for i in range(len(by_category))]

    ax.pie(by_category.values, labels=by_category.index, autopct="%1.1f%%",
           startangle=90, colors=colors, wedgeprops={"edgecolor": "white"})
    ax.set_title("Share of Sales by Category", fontweight="bold")
    return fig


def top_products(df, how_many=5):
    fig = _new_figure()
    ax = fig.add_subplot(111)
    best = df.groupby("product")["total"].sum().sort_values(ascending=False).head(how_many)

    ax.barh(best.index, best.values, color=MAIN_COLOR)
    ax.invert_yaxis()  # biggest product on top
    ax.set_title(f"Top {len(best)} Products by Sales", fontweight="bold")
    ax.set_xlabel("Sales amount")
    _style_axes(ax, "x")
    return fig


def weekday_sales(df):
    fig = _new_figure()
    ax = fig.add_subplot(111)
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    by_day = df.groupby(df["date"].dt.day_name())["total"].sum().reindex(order, fill_value=0)

    ax.bar([day[:3] for day in order], by_day.values, color=COLORS[1])
    ax.set_title("Sales by Day of the Week", fontweight="bold")
    ax.set_ylabel("Sales amount")
    _style_axes(ax, "y")
    return fig


def make_chart(chart_name, df):
    """Return the chart picture (a matplotlib Figure) for the chosen chart name."""
    if df.empty:
        return empty_figure()
    if chart_name == "Monthly Sales Trend":
        return monthly_trend(df)
    if chart_name == "Sales by Category":
        return category_share(df)
    if chart_name == "Top 5 Products":
        return top_products(df)
    return weekday_sales(df)
