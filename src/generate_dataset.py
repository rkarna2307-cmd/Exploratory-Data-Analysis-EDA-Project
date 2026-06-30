"""Generate a deterministic sample retail-sales dataset for the EDA project."""

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = ROOT / "data" / "raw" / "retail_sales.csv"
SEED = 42
ROWS = 600


def generate_dataset() -> pd.DataFrame:
    """Return synthetic transaction data with realistic business relationships."""
    rng = np.random.default_rng(SEED)
    dates = pd.to_datetime("2024-01-01") + pd.to_timedelta(
        rng.integers(0, 366, ROWS), unit="D"
    )

    categories = rng.choice(
        ["Electronics", "Furniture", "Office Supplies", "Clothing"],
        ROWS,
        p=[0.25, 0.20, 0.30, 0.25],
    )
    regions = rng.choice(["North", "South", "East", "West"], ROWS)
    customer_segments = rng.choice(
        ["Consumer", "Corporate", "Home Office"], ROWS, p=[0.52, 0.30, 0.18]
    )

    base_prices = {
        "Electronics": 240.0,
        "Furniture": 175.0,
        "Office Supplies": 35.0,
        "Clothing": 65.0,
    }
    base_margins = {
        "Electronics": 0.22,
        "Furniture": 0.28,
        "Office Supplies": 0.36,
        "Clothing": 0.42,
    }

    unit_price = np.array(
        [max(5, rng.normal(base_prices[c], base_prices[c] * 0.28)) for c in categories]
    )
    units_sold = np.clip(rng.poisson(3.2, ROWS) + 1, 1, 12)
    discount = rng.choice(
        [0.00, 0.05, 0.10, 0.15, 0.20, 0.30],
        ROWS,
        p=[0.18, 0.20, 0.23, 0.18, 0.14, 0.07],
    )

    gross_sales = unit_price * units_sold
    sales = gross_sales * (1 - discount)
    margin = np.array([base_margins[c] for c in categories])
    regional_effect = pd.Series(regions).map(
        {"North": 0.015, "South": -0.010, "East": 0.005, "West": 0.020}
    ).to_numpy()
    profit = sales * (margin + regional_effect - 0.72 * discount)
    profit += rng.normal(0, np.maximum(4, sales * 0.025), ROWS)

    satisfaction = np.clip(
        4.15 - 1.2 * discount + 0.00025 * profit + rng.normal(0, 0.45, ROWS),
        1,
        5,
    )

    frame = pd.DataFrame(
        {
            "order_id": [f"ORD-{i:04d}" for i in range(1, ROWS + 1)],
            "order_date": dates,
            "region": regions,
            "category": categories,
            "customer_segment": customer_segments,
            "units_sold": units_sold,
            "unit_price": unit_price.round(2),
            "discount": discount,
            "sales": sales.round(2),
            "profit": profit.round(2),
            "customer_satisfaction": satisfaction.round(1),
        }
    ).sort_values("order_date", ignore_index=True)

    # Add a few imperfections so the cleaning stage is meaningful.
    missing_indices = rng.choice(frame.index, 8, replace=False)
    frame.loc[missing_indices[:4], "customer_satisfaction"] = np.nan
    frame.loc[missing_indices[4:], "region"] = np.nan
    frame = pd.concat([frame, frame.iloc[[25, 180]]], ignore_index=True)
    return frame


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    data = generate_dataset()
    data.to_csv(OUTPUT_PATH, index=False)
    print(f"Created {OUTPUT_PATH} with {len(data):,} rows.")


if __name__ == "__main__":
    main()

