"""
=============================================================
  Pizza Sales Data Analysis
  Full pipeline: Clean -> Explore -> Analyze -> Visualize -> Insights
=============================================================

Every insight printed at the end is computed from the data.

Usage:
    python pizza_analysis.py

Expects orders.csv, order_details.csv, pizzas.csv and pizza_types.csv in
the same folder as this script. Charts are written to ./plots.
"""

import os
import warnings

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

warnings.filterwarnings("ignore")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PLOTS_DIR = os.path.join(BASE_DIR, "plots")

DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
          'August', 'September', 'October', 'November', 'December']
SIZES = ['S', 'M', 'L', 'XL', 'XXL']

sns.set_theme(style="whitegrid", palette="viridis")
plt.rcParams['figure.figsize'] = (12, 6)


def hour_label(h):
    return f"{int(h):02d}:00"


# ================== LOAD + CLEAN ==================
def load_and_clean_data(data_dir=BASE_DIR, verbose=True):

    def read(name):
        return pd.read_csv(os.path.join(data_dir, name), encoding='unicode_escape')

    order_details = read('order_details.csv')
    orders = read('orders.csv')
    pizza_types = read('pizza_types.csv')
    pizzas = read('pizzas.csv')

    order_details['pizza_type_id'] = order_details['pizza_id'].str.rsplit('_', n=1).str[0]
    order_details['size'] = order_details['pizza_id'].str.rsplit('_', n=1).str[1].str.upper()

    df = order_details.merge(pizza_types, on='pizza_type_id', how='left')
    df = df.merge(orders, on='order_id', how='left')
    df = df.merge(pizzas[['pizza_id', 'price']], on='pizza_id', how='left')

    if verbose:
        print("=" * 60 + "\n  DATA CLEANING\n" + "=" * 60)

    before = df.shape[0]
    df = df.drop_duplicates()
    if verbose:
        print(f"[OK] Removed duplicates: {before - df.shape[0]}")
        print("\nMissing values before cleaning:\n", df.isnull().sum().to_string())

    df = df.dropna(subset=['pizza_id', 'order_id', 'price', 'quantity'])
    df['category'] = df['category'].fillna("Unknown")

    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df['time'] = pd.to_datetime(df['time'], format='%H:%M:%S', errors='coerce')
    df = df.dropna(subset=['date', 'time'])

    df['hour'] = df['time'].dt.hour
    df['day_name'] = df['date'].dt.day_name()
    df['month_name'] = df['date'].dt.month_name()

    obj_cols = df.select_dtypes(include='object').columns
    df[obj_cols] = df[obj_cols].apply(lambda x: x.str.strip())

    df = df[df['quantity'].between(1, 10)]
    df = df[df['price'] > 0]
    df['revenue'] = df['quantity'] * df['price']

    if verbose:
        print("\nFinal shape:", df.shape)
    return df


# ================== AGGREGATES ==================
def compute_kpis(df):
    total_revenue = df['revenue'].sum()
    total_orders = df['order_id'].nunique()
    return {
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'total_pizzas': int(df['quantity'].sum()),
        'aov': total_revenue / total_orders,
        'pizzas_per_order': df['quantity'].sum() / total_orders,
        'days_open': df['date'].nunique(),
    }


def orders_per_date(df):
    return df.groupby('date')['order_id'].nunique()


def avg_orders_by_weekday(df):
    """Average orders per calendar day for each weekday."""
    per_date = orders_per_date(df)
    return per_date.groupby(per_date.index.day_name()).mean().reindex(DAYS)


def orders_by_hour(df):
    return df.groupby('hour')['order_id'].nunique()


def revenue_by_month(df):
    return df.groupby('month_name')['revenue'].sum().reindex(MONTHS).dropna()


# ================== CHARTS ==================
def perform_eda(df, save=True, show=False):
    if save:
        os.makedirs(PLOTS_DIR, exist_ok=True)

    def finish(name):
        plt.tight_layout()
        if save:
            plt.savefig(os.path.join(PLOTS_DIR, name), dpi=120)
        if show:
            plt.show()
        else:
            plt.close()

    category = df.groupby('category')['revenue'].sum().sort_values(ascending=False)
    plt.figure()
    sns.barplot(x=category.index, y=category.values)
    plt.title("Revenue by Category"); plt.xlabel("Category"); plt.ylabel("Revenue ($)")
    finish("category.png")

    hourly = orders_by_hour(df)
    plt.figure()
    sns.lineplot(x=hourly.index, y=hourly.values, marker='o')
    plt.title("Orders by Hour of Day"); plt.xlabel("Hour"); plt.ylabel("Orders (full year)")
    plt.xticks(hourly.index)
    finish("hourly.png")

    daily = avg_orders_by_weekday(df)
    plt.figure()
    sns.barplot(x=daily.index, y=daily.values, palette=['#4c72b0'] * 5 + ['#dd8452'] * 2)
    plt.axhline(daily.mean(), color='grey', ls='--', lw=1, label='Overall average')
    plt.title("Average Orders per Day, by Day of Week (orange = weekend)")
    plt.xlabel(""); plt.ylabel("Avg orders per day"); plt.legend()
    finish("daily.png")

    top = df.groupby('name')['revenue'].sum().sort_values(ascending=False).head(10)
    plt.figure()
    sns.barplot(x=top.values, y=top.index)
    plt.title("Top 10 Pizzas by Revenue"); plt.xlabel("Revenue ($)"); plt.ylabel("")
    finish("top_pizzas.png")

    size = df.groupby('size')['quantity'].sum().reindex(SIZES).dropna()
    plt.figure(figsize=(8, 8))
    plt.pie(size.values, labels=size.index, autopct='%1.1f%%', startangle=90)
    plt.title("Pizzas Sold by Size")
    finish("size.png")

    monthly = revenue_by_month(df)
    plt.figure()
    sns.lineplot(x=[m[:3] for m in monthly.index], y=monthly.values, marker='o', sort=False)
    plt.title("Revenue by Month"); plt.xlabel(""); plt.ylabel("Revenue ($)")
    finish("monthly.png")

    heatmap = df.pivot_table(index='day_name', columns='hour',
                             values='order_id', aggfunc='nunique').reindex(DAYS)
    plt.figure(figsize=(14, 6))
    sns.heatmap(heatmap, cmap="YlOrRd")
    plt.title("Orders by Day and Hour"); plt.xlabel("Hour"); plt.ylabel("")
    finish("heatmap.png")

    if save:
        print(f"\nAll plots saved in {PLOTS_DIR}")


# ================== INSIGHTS (computed from the data) ==================
def compute_insights(df):
    out = []

    hourly = orders_by_hour(df)
    total = hourly.sum()
    peak = hourly.idxmax()
    top2 = sorted(hourly.nlargest(2).index)
    window = (f"{hour_label(top2[0])}-{hour_label(top2[1] + 1)}"
              if top2[1] - top2[0] == 1 else hour_label(peak))
    far = hourly[abs(hourly.index - peak) >= 3]
    second = far.idxmax()
    lunch = hourly.loc[11:14].sum()
    dinner = hourly.loc[17:20].sum()
    out.append(
        f"Orders peak at {window} ({hourly[peak]:,} orders in the {hour_label(peak)} hour). "
        f"A second peak comes at {hour_label(second)} ({hourly[second]:,} orders). "
        f"11:00-15:00 accounts for {lunch / total:.0%} of orders vs "
        f"{dinner / total:.0%} for 17:00-21:00."
    )

    per_date = orders_per_date(df)
    wk = per_date.index.dayofweek >= 5
    wkday, wkend = per_date[~wk].mean(), per_date[wk].mean()
    by_day = avg_orders_by_weekday(df)
    out.append(
        f"{'Weekdays' if wkday > wkend else 'Weekends'} are busier on average: "
        f"{wkday:.1f} orders/day on weekdays vs {wkend:.1f} on weekends. "
        f"{by_day.idxmax()} is the busiest day ({by_day.max():.1f} orders/day) and "
        f"{by_day.idxmin()} the quietest ({by_day.min():.1f})."
    )

    pizza_rev = df.groupby('name')['revenue'].sum().sort_values(ascending=False)
    total_rev = pizza_rev.sum()
    out.append(
        f"The top 5 of {len(pizza_rev)} pizzas bring in {pizza_rev.head(5).sum() / total_rev:.0%} "
        f"of revenue. Best seller by revenue: {pizza_rev.index[0]} (${pizza_rev.iloc[0]:,.0f}); "
        f"lowest: {pizza_rev.index[-1]} (${pizza_rev.iloc[-1]:,.0f})."
    )

    cat = df.groupby('category')['revenue'].sum().sort_values(ascending=False)
    out.append(
        f"{cat.index[0]} is the top category ({cat.iloc[0] / total_rev:.0%} of revenue); "
        f"{cat.index[-1]} is lowest ({cat.iloc[-1] / total_rev:.0%})."
    )

    size = df.groupby('size')['quantity'].sum().sort_values(ascending=False)
    share = size / size.sum()
    big = share[[s for s in ['XL', 'XXL'] if s in share.index]].sum()
    out.append(
        f"Size {share.index[0]} sells the most ({share.iloc[0]:.0%} of pizzas), then "
        f"{share.index[1]} ({share.iloc[1]:.0%}); XL and XXL together are {big:.1%}."
    )

    monthly = revenue_by_month(df)
    out.append(
        f"Best month: {monthly.idxmax()} (${monthly.max():,.0f}); weakest: "
        f"{monthly.idxmin()} (${monthly.min():,.0f}), a "
        f"{(monthly.max() - monthly.min()) / monthly.min():.0%} gap."
    )
    return out


def insights(df):
    print("\n" + "=" * 60 + "\n  KEY INSIGHTS\n" + "=" * 60)
    k = compute_kpis(df)
    print(f"Revenue:          ${k['total_revenue']:,.2f}")
    print(f"Orders:           {k['total_orders']:,}")
    print(f"Pizzas sold:      {k['total_pizzas']:,}")
    print(f"Avg order value:  ${k['aov']:,.2f}")
    print(f"Pizzas per order: {k['pizzas_per_order']:.2f}")
    print(f"Days with sales:  {k['days_open']}\n")
    for i, text in enumerate(compute_insights(df), 1):
        print(f"{i}. {text}")


if __name__ == "__main__":
    matplotlib.use("Agg")
    df = load_and_clean_data()
    perform_eda(df)
    insights(df)
