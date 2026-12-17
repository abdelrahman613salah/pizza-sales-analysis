# Pizza Sales Analysis

Exploratory data analysis of one year (2015) of orders from a pizza restaurant: **21,350 orders, 49,574 pizzas, $817,860 in revenue.** The project merges four tables, cleans the data, charts sales by time, product, size and season, and works out the insights from the data rather than writing them by hand.

- [`pizza_sales/pizza_analysis.ipynb`](pizza_sales/pizza_analysis.ipynb): the notebook, with all charts and outputs saved
- [`pizza_sales/pizza_analysis.py`](pizza_sales/pizza_analysis.py): the same analysis as a script (cleaning, charts, computed insights)

## Key findings

| Metric | Value |
|---|---|
| Total revenue | $817,860.05 |
| Orders | 21,350 |
| Pizzas sold | 49,574 |
| Average order value | $38.31 |
| Pizzas per order | 2.32 |

### 1. Lunch is the busiest hour

Orders peak at **12:00–14:00**, with 2,520 orders in the 12:00 hour alone. A second, evening peak comes at **18:00** (2,399 orders). The evening rush lasts longer, so over a four-hour window 17:00–21:00 gets slightly more orders overall (39%) than 11:00–15:00 (36%).

![Orders by hour](pizza_sales/plots/hourly.png)

### 2. Weekdays beat weekends, and Friday is the strongest day

On average there are **61.3 orders per weekday vs 55.6 per weekend day**. **Friday** is the busiest day (70.8 orders/day) and **Sunday** the quietest (50.5).

![Average orders per day of week](pizza_sales/plots/daily.png)

![Orders by day and hour](pizza_sales/plots/heatmap.png)

### 3. No single pizza dominates

The top 5 of 32 pizzas bring in 25% of revenue. The best seller by revenue is **The Thai Chicken Pizza** ($43,434); the lowest is **The Brie Carre Pizza** ($11,588).

![Top 10 pizzas by revenue](pizza_sales/plots/top_pizzas.png)

### 4. Categories are close; Classic leads

**Classic** has the most revenue (27%); **Veggie** has the least (24%).

![Revenue by category](pizza_sales/plots/category.png)

### 5. Large and medium make up 70% of pizzas sold

**L** is 38% of pizzas and **M** 32%. XL and XXL together are just 1.2%.

![Pizzas sold by size](pizza_sales/plots/size.png)

### 6. Revenue is steady through the year

The best month is **July** ($72,558) and the weakest is **October** ($64,028), a 13% gap.

![Revenue by month](pizza_sales/plots/monthly.png)

## Tech stack

- Python 3
- pandas (merging, cleaning, aggregation)
- matplotlib and seaborn (charts)
- Jupyter Notebook

## Dataset

[**Pizza Place Sales**](https://mavenanalytics.io/data-playground/pizza-place-sales) from the Maven Analytics Data Playground (Public Domain). The raw CSVs are not included in this repository; download them from the link above (free sign-up required).

The dataset has four tables:

| File | Contents |
|---|---|
| `orders.csv` | order id, date, time |
| `order_details.csv` | pizzas and quantities in each order |
| `pizzas.csv` | pizza id, type, size, price |
| `pizza_types.csv` | name, category, ingredients |

## How to run

1. Clone the repository:
   ```bash
   git clone https://github.com/abdelrahman613salah/pizza-sales-analysis.git
   cd pizza-sales-analysis
   ```
2. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Download the dataset and put `orders.csv`, `order_details.csv`, `pizzas.csv` and `pizza_types.csv` in the `pizza_sales/` folder.
4. Run the script, which prints the KPIs and insights and saves the charts to `pizza_sales/plots/`:
   ```bash
   python pizza_sales/pizza_analysis.py
   ```
   Or open the notebook:
   ```bash
   jupyter notebook pizza_sales/pizza_analysis.ipynb
   ```

## Project structure

```
pizza-sales-analysis/
├── README.md
├── requirements.txt
└── pizza_sales/
    ├── pizza_analysis.ipynb   # notebook with saved outputs
    ├── pizza_analysis.py      # full analysis script
    ├── data_peek.py           # quick look at each raw CSV
    └── plots/                 # charts used in this README
```
