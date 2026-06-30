"""Clean, analyze, and visualize the retail-sales dataset."""

import json
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "retail_sales.csv"
PROCESSED_PATH = ROOT / "data" / "processed" / "retail_sales_clean.csv"
OUTPUT_DIR = ROOT / "outputs"
FIGURE_DIR = OUTPUT_DIR / "figures"


def load_and_clean() -> tuple[pd.DataFrame, dict]:
    """Load raw data and apply documented cleaning rules."""
    data = pd.read_csv(RAW_PATH, parse_dates=["order_date"])
    original_rows = len(data)
    duplicate_rows = int(data.duplicated().sum())
    missing_before = int(data.isna().sum().sum())

    data = data.drop_duplicates().copy()
    data["region"] = data["region"].fillna("Unknown")
    data["customer_satisfaction"] = data["customer_satisfaction"].fillna(
        data["customer_satisfaction"].median()
    )
    data["month"] = data["order_date"].dt.to_period("M").astype(str)
    data["profit_margin"] = data["profit"].div(data["sales"]).fillna(0)

    quality = {
        "raw_rows": original_rows,
        "duplicate_rows_removed": duplicate_rows,
        "missing_values_before_cleaning": missing_before,
        "clean_rows": len(data),
        "missing_values_after_cleaning": int(data.isna().sum().sum()),
    }
    return data, quality


def save_tables(data: pd.DataFrame) -> dict:
    """Create reusable summary tables and return headline metrics."""
    numeric_columns = [
        "units_sold",
        "unit_price",
        "discount",
        "sales",
        "profit",
        "customer_satisfaction",
        "profit_margin",
    ]
    data[numeric_columns].describe().T.to_csv(OUTPUT_DIR / "summary_statistics.csv")
    data[numeric_columns].corr().to_csv(OUTPUT_DIR / "correlation_matrix.csv")

    category_summary = (
        data.groupby("category")
        .agg(
            orders=("order_id", "count"),
            units_sold=("units_sold", "sum"),
            total_sales=("sales", "sum"),
            total_profit=("profit", "sum"),
            average_discount=("discount", "mean"),
            average_satisfaction=("customer_satisfaction", "mean"),
        )
        .assign(profit_margin=lambda x: x["total_profit"] / x["total_sales"])
        .sort_values("total_sales", ascending=False)
    )
    category_summary.to_csv(OUTPUT_DIR / "category_summary.csv")

    region_summary = (
        data.groupby("region")
        .agg(
            orders=("order_id", "count"),
            total_sales=("sales", "sum"),
            total_profit=("profit", "sum"),
        )
        .assign(profit_margin=lambda x: x["total_profit"] / x["total_sales"])
        .sort_values("total_sales", ascending=False)
    )
    region_summary.to_csv(OUTPUT_DIR / "region_summary.csv")

    segment_summary = (
        data.groupby("customer_segment")
        .agg(
            orders=("order_id", "count"),
            total_sales=("sales", "sum"),
            total_profit=("profit", "sum"),
            average_order_value=("sales", "mean"),
        )
        .assign(profit_margin=lambda x: x["total_profit"] / x["total_sales"])
        .sort_values("total_sales", ascending=False)
    )
    segment_summary.to_csv(OUTPUT_DIR / "customer_segment_summary.csv")

    discount_band = pd.cut(
        data["discount"],
        bins=[-0.001, 0.05, 0.10, 0.20, 1.0],
        labels=["0-5%", "10%", "15-20%", "30%"],
    )
    (
        data.assign(discount_band=discount_band)
        .groupby("discount_band", observed=True)
        .agg(
            orders=("order_id", "count"),
            average_sales=("sales", "mean"),
            average_profit=("profit", "mean"),
            average_profit_margin=("profit_margin", "mean"),
        )
        .to_csv(OUTPUT_DIR / "discount_band_summary.csv")
    )

    monthly = data.groupby("month").agg(
        total_sales=("sales", "sum"), total_profit=("profit", "sum")
    )
    monthly.to_csv(OUTPUT_DIR / "monthly_trends.csv")

    correlations = data[numeric_columns].corr()
    metrics = {
        "total_sales": round(float(data["sales"].sum()), 2),
        "total_profit": round(float(data["profit"].sum()), 2),
        "overall_profit_margin": round(float(data["profit"].sum() / data["sales"].sum()), 4),
        "average_order_value": round(float(data["sales"].mean()), 2),
        "average_satisfaction": round(float(data["customer_satisfaction"].mean()), 2),
        "top_sales_category": str(category_summary.index[0]),
        "top_profit_category": str(category_summary["total_profit"].idxmax()),
        "top_sales_region": str(region_summary.index[0]),
        "best_sales_month": str(monthly["total_sales"].idxmax()),
        "sales_profit_correlation": round(float(correlations.loc["sales", "profit"]), 3),
        "discount_profit_margin_correlation": round(
            float(correlations.loc["discount", "profit_margin"]), 3
        ),
        "units_sales_correlation": round(float(correlations.loc["units_sold", "sales"]), 3),
    }
    (OUTPUT_DIR / "key_metrics.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8"
    )
    return metrics


def _svg_start(title: str, width: int = 900, height: int = 520) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#263238}.title{font-size:24px;font-weight:700}.label{font-size:12px}.axis{stroke:#90a4ae;stroke-width:1}.grid{stroke:#eceff1;stroke-width:1}</style>',
        f'<text x="{width / 2}" y="34" text-anchor="middle" class="title">{escape(title)}</text>',
    ]


def _save_svg(parts: list[str], name: str) -> None:
    parts.append("</svg>")
    (FIGURE_DIR / name).write_text("\n".join(parts), encoding="utf-8")


def _monthly_chart(data: pd.DataFrame) -> None:
    monthly = data.groupby("month", as_index=False)[["sales", "profit"]].sum()
    width, height = 960, 520
    left, top, plot_w, plot_h = 75, 70, 830, 360
    maximum = float(monthly[["sales", "profit"]].to_numpy().max()) * 1.08
    parts = _svg_start("Monthly Sales and Profit Trend", width, height)
    for i in range(6):
        y = top + plot_h - i * plot_h / 5
        value = maximum * i / 5
        parts += [f'<line x1="{left}" y1="{y:.1f}" x2="{left+plot_w}" y2="{y:.1f}" class="grid"/>',
                  f'<text x="{left-8}" y="{y+4:.1f}" text-anchor="end" class="label">{value/1000:.0f}k</text>']
    colors = {"sales": "#2563eb", "profit": "#f97316"}
    for metric in ["sales", "profit"]:
        points = []
        for i, value in enumerate(monthly[metric]):
            x = left + i * plot_w / (len(monthly) - 1)
            y = top + plot_h - float(value) / maximum * plot_h
            points.append(f"{x:.1f},{y:.1f}")
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{colors[metric]}"/>')
        parts.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{colors[metric]}" stroke-width="3"/>')
    for i, month in enumerate(monthly["month"]):
        x = left + i * plot_w / (len(monthly) - 1)
        parts.append(f'<text x="{x:.1f}" y="455" text-anchor="middle" class="label">{escape(month[5:])}</text>')
    parts += ['<rect x="730" y="52" width="12" height="12" fill="#2563eb"/><text x="748" y="63" class="label">Sales</text>',
              '<rect x="800" y="52" width="12" height="12" fill="#f97316"/><text x="818" y="63" class="label">Profit</text>',
              '<text x="490" y="495" text-anchor="middle" class="label">Month of 2024</text>']
    _save_svg(parts, "monthly_sales_profit.svg")


def _category_chart(data: pd.DataFrame) -> None:
    summary = data.groupby("category")[["sales", "profit"]].sum().sort_values("sales", ascending=False)
    width, height = 900, 520
    left, top, plot_w, plot_h = 80, 75, 760, 330
    maximum = float(summary.to_numpy().max()) * 1.1
    parts = _svg_start("Sales and Profit by Product Category", width, height)
    group_w = plot_w / len(summary)
    for i, (category, row) in enumerate(summary.iterrows()):
        center = left + group_w * (i + 0.5)
        for offset, metric, color in [(-24, "sales", "#2563eb"), (12, "profit", "#f97316")]:
            bar_h = float(row[metric]) / maximum * plot_h
            parts.append(f'<rect x="{center+offset:.1f}" y="{top+plot_h-bar_h:.1f}" width="28" height="{bar_h:.1f}" rx="3" fill="{color}"/>')
        parts.append(f'<text x="{center:.1f}" y="435" text-anchor="middle" class="label">{escape(category)}</text>')
    parts += [f'<line x1="{left}" y1="{top+plot_h}" x2="{left+plot_w}" y2="{top+plot_h}" class="axis"/>',
              '<rect x="670" y="50" width="12" height="12" fill="#2563eb"/><text x="688" y="61" class="label">Sales</text>',
              '<rect x="740" y="50" width="12" height="12" fill="#f97316"/><text x="758" y="61" class="label">Profit</text>']
    _save_svg(parts, "category_performance.svg")


def _heatmap(data: pd.DataFrame) -> None:
    columns = ["units_sold", "unit_price", "discount", "sales", "profit", "satisfaction", "profit_margin"]
    source_columns = ["units_sold", "unit_price", "discount", "sales", "profit", "customer_satisfaction", "profit_margin"]
    corr = data[source_columns].corr().to_numpy()
    width, height, cell = 900, 680, 66
    start_x, start_y = 300, 120
    parts = _svg_start("Correlation Heatmap", width, height)
    for r, row_name in enumerate(columns):
        parts.append(f'<text x="{start_x-10}" y="{start_y+r*cell+40}" text-anchor="end" class="label">{escape(row_name)}</text>')
        for c, value in enumerate(corr[r]):
            intensity = int(70 + 160 * abs(float(value)))
            color = f"rgb({255-intensity//2},{255-intensity//3},255)" if value >= 0 else f"rgb(255,{255-intensity//3},{255-intensity//2})"
            x, y = start_x + c * cell, start_y + r * cell
            parts += [f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{color}" stroke="#fff"/>',
                      f'<text x="{x+cell/2}" y="{y+cell/2+4}" text-anchor="middle" class="label">{value:.2f}</text>']
    for c, name in enumerate(columns):
        x = start_x + c * cell + cell / 2
        parts.append(f'<text x="{x}" y="{start_y-8}" text-anchor="end" class="label" transform="rotate(-45 {x} {start_y-8})">{escape(name)}</text>')
    _save_svg(parts, "correlation_heatmap.svg")


def _discount_scatter(data: pd.DataFrame) -> None:
    width, height = 900, 520
    left, top, plot_w, plot_h = 85, 70, 750, 350
    x_values = data["discount"].to_numpy()
    y_values = data["profit_margin"].clip(-0.1, 0.55).to_numpy()
    y_min, y_max = -0.1, 0.55
    parts = _svg_start("Discount vs. Profit Margin", width, height)
    for x_val, y_val in zip(x_values, y_values):
        x = left + x_val / 0.30 * plot_w
        y = top + (y_max - y_val) / (y_max - y_min) * plot_h
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.5" fill="#2563eb" fill-opacity="0.28"/>')
    slope, intercept = np.polyfit(x_values, y_values, 1)
    y1, y2 = intercept, slope * 0.30 + intercept
    py1 = top + (y_max - y1) / (y_max - y_min) * plot_h
    py2 = top + (y_max - y2) / (y_max - y_min) * plot_h
    parts += [f'<line x1="{left}" y1="{py1:.1f}" x2="{left+plot_w}" y2="{py2:.1f}" stroke="#dc2626" stroke-width="3"/>',
              f'<line x1="{left}" y1="{top+plot_h}" x2="{left+plot_w}" y2="{top+plot_h}" class="axis"/>',
              f'<text x="{left+plot_w/2}" y="480" text-anchor="middle" class="label">Discount rate</text>',
              f'<text x="20" y="{top+plot_h/2}" text-anchor="middle" class="label" transform="rotate(-90 20 {top+plot_h/2})">Profit margin</text>']
    for i in range(7):
        x = left + i * plot_w / 6
        parts.append(f'<text x="{x:.1f}" y="445" text-anchor="middle" class="label">{i*5}%</text>')
    _save_svg(parts, "discount_vs_margin.svg")


def save_figures(data: pd.DataFrame) -> None:
    """Generate dependency-light SVG visualizations for the written report."""
    _monthly_chart(data)
    _category_chart(data)
    _heatmap(data)
    _discount_scatter(data)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)

    data, quality = load_and_clean()
    data.to_csv(PROCESSED_PATH, index=False)
    metrics = save_tables(data)
    save_figures(data)
    (OUTPUT_DIR / "data_quality.json").write_text(
        json.dumps(quality, indent=2), encoding="utf-8"
    )
    print(json.dumps({"data_quality": quality, "key_metrics": metrics}, indent=2))


if __name__ == "__main__":
    main()
