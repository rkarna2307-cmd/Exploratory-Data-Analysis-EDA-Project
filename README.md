# Exploratory Data Analysis (EDA) Project

An internship-ready data analysis project that examines retail transaction data to uncover sales patterns, profitability drivers, customer trends, and relationships between key numerical variables.

> **Dataset note:** No source dataset was supplied with the assignment, so this repository includes a reproducible **synthetic retail-sales dataset**. It is suitable for demonstrating EDA skills, but its findings must not be treated as evidence about a real company.

## Project objectives

- Inspect and clean a raw dataset.
- Use descriptive statistics to understand distributions and variability.
- Compare performance by product category, region, month, and customer segment.
- Measure correlations and identify factors associated with sales and profit.
- Communicate findings through tables, visualizations, and a structured report.

## Dataset

The generated dataset contains 602 raw rows representing retail orders in 2024. Two duplicated rows and eight missing values are intentionally included to demonstrate data-quality checks. After cleaning, the analytical dataset contains 600 unique, complete records.

| Column | Description |
|---|---|
| `order_id` | Unique order identifier |
| `order_date` | Transaction date |
| `region` | Sales region |
| `category` | Product category |
| `customer_segment` | Customer type |
| `units_sold` | Number of units in the order |
| `unit_price` | Price per unit before discount |
| `discount` | Discount rate from 0 to 30% |
| `sales` | Revenue after discount |
| `profit` | Estimated order profit |
| `customer_satisfaction` | Satisfaction score from 1 to 5 |

## Methodology

1. **Data generation:** Create a deterministic dataset using seed 42.
2. **Data inspection:** Check row count, data types, duplicates, and missing values.
3. **Cleaning:** Remove exact duplicates, label missing regions as `Unknown`, and impute missing satisfaction values with the median.
4. **Feature engineering:** Derive month and profit margin.
5. **Univariate analysis:** Calculate count, mean, standard deviation, quartiles, and range.
6. **Segment analysis:** Aggregate sales and profit by category, region, customer segment, month, and discount band.
7. **Relationship analysis:** Calculate Pearson correlations and create visualizations.
8. **Communication:** Record evidence, limitations, recommendations, and learning outcomes.

## Project structure

```text
.
|-- data/
|   |-- raw/retail_sales.csv
|   `-- processed/retail_sales_clean.csv
|-- outputs/
|   |-- figures/
|   |-- *.csv
|   `-- *.json
|-- src/
|   |-- generate_dataset.py
|   `-- eda_analysis.py
|-- README.md
|-- RESULT.md
|-- OUTCOME.md
`-- requirements.txt
```

## How to run

```powershell
python -m pip install -r requirements.txt
python src/generate_dataset.py
python src/eda_analysis.py
```

Run the scripts from the project root. The second script creates the cleaned dataset, summary tables, key metrics, and SVG charts inside `outputs/`.

## Headline findings

- Total sales were **$258,845.60**, producing **$55,807.00** in profit and a **21.56%** overall profit margin.
- Electronics generated the most sales and profit, while Clothing achieved the strongest category margin.
- Sales and profit had a strong positive correlation of **0.822**.
- Discount and profit margin had a negative correlation of **-0.553**, indicating that heavier discounts are associated with weaker profitability in this dataset.
- June was the strongest sales month; the South led sales, while the West had the highest regional profit margin among known regions.

See [RESULT.md](RESULT.md) for the evidence and [OUTCOME.md](OUTCOME.md) for skills developed, limitations, and next steps.

