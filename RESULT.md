# EDA Results and Findings

## Executive summary

The cleaned dataset contains **600 retail orders** from 2024. These orders generated **$258,845.60 in sales** and **$55,807.00 in profit**, equivalent to an overall weighted profit margin of **21.56%**. Average order value was **$431.41**, and average customer satisfaction was **4.06 out of 5**.

The analysis indicates that product category and discount level are the clearest influencing factors. Electronics drives revenue and total profit, but its margin is substantially lower than Clothing's. Discounting has a meaningful negative association with profit margin, so promotion decisions should be evaluated on profitability—not revenue alone.

## Data quality results

| Check | Result |
|---|---:|
| Raw rows | 602 |
| Exact duplicates removed | 2 |
| Missing values before cleaning | 8 |
| Clean analytical rows | 600 |
| Missing values after cleaning | 0 |

Missing region values were retained under `Unknown` to avoid inventing a location. Missing satisfaction values were replaced with the dataset median. These rules are simple, reproducible, and preserve all unique transactions.

## Descriptive findings

| Metric | Result |
|---|---:|
| Total sales | $258,845.60 |
| Total profit | $55,807.00 |
| Overall weighted profit margin | 21.56% |
| Average order value | $431.41 |
| Median order value | $284.27 |
| Average units per order | 4.16 |
| Average discount | 10.25% |
| Average satisfaction | 4.06 / 5 |

The average order value is considerably higher than the median, showing a right-skewed sales distribution in which a smaller number of high-value transactions lift the mean.

## Category performance

| Category | Orders | Sales | Profit | Profit margin |
|---|---:|---:|---:|---:|
| Electronics | 152 | $124,539.82 | $19,441.08 | 15.61% |
| Furniture | 113 | $73,174.79 | $15,782.71 | 21.57% |
| Clothing | 152 | $36,948.16 | $13,253.29 | 35.87% |
| Office Supplies | 183 | $24,182.83 | $7,329.92 | 30.31% |

Electronics contributes **48.1% of total sales** and the highest absolute profit. Clothing produces less revenue but has the strongest margin, making it attractive for profitable growth. Office Supplies has the most orders but the lowest revenue, reflecting its lower unit prices.

![Sales and profit by category](outputs/figures/category_performance.svg)

## Regional and monthly patterns

The South recorded the highest sales at **$68,821.85**. The North generated the highest absolute regional profit at **$14,957.69**, while the West achieved the highest profit margin among known regions at **22.40%**. Only four transactions have an unknown region, so they do not materially alter the ranking.

June was the strongest month with **$30,290.31** in sales and **$6,350.97** in profit. May was the weakest sales month at **$14,384.84**. Because the dataset covers only one year, these monthly differences should be described as observed variation—not proven seasonality.

![Monthly sales and profit](outputs/figures/monthly_sales_profit.svg)

## Correlations and influencing factors

| Relationship | Pearson correlation | Interpretation |
|---|---:|---|
| Sales vs. profit | 0.822 | Strong positive association |
| Discount vs. profit margin | -0.553 | Moderate-to-strong negative association |
| Units sold vs. sales | 0.384 | Moderate positive association |

Higher sales generally produce higher absolute profit. However, larger discounts are associated with lower profit margins because discounted revenue does not fully compensate for reduced unit economics. Units sold explains only part of sales variation; unit price and category mix also matter.

![Correlation heatmap](outputs/figures/correlation_heatmap.svg)

![Discount versus profit margin](outputs/figures/discount_vs_margin.svg)

## Recommendations

1. Protect margin by requiring profitability checks for discounts above 20%.
2. Maintain Electronics as the primary revenue engine, while reviewing its lower margin for pricing or cost opportunities.
3. Promote higher-margin Clothing and Office Supplies through targeted bundles or cross-selling.
4. Investigate the operational or customer-mix differences that allow the West to achieve the strongest regional margin.
5. Collect multiple years of data before making seasonal inventory decisions based on June's peak.

## Important limitation

This is a synthetic demonstration dataset. Its built-in relationships are useful for practicing analysis, but correlation does not establish causation, and these recommendations should not be applied to a real business without validating them on real operational data.

