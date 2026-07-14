import pandas as pd
import numpy as np
import joblib
import argparse

from pathlib import Path

from ai_insights_service import enrich_predictions_with_ai

# ======================================================
# FEATURES USED BY MODEL
# ======================================================

FEATURES = [
    "spend",
    "budget",
    "week_of_year",
    "week_sin",
    "week_cos",
    "channel_encoded",
    "spend_lag_4",
    "spend_lag_8",
    "spend_lag_13",
    "spend_lag_26",
    "rolling_spend_4",
    "rolling_spend_8",
    "rolling_spend_13",
    "rolling_spend_26",
    "spend_growth_13",
]


# ======================================================
# BUILD FUTURE FEATURE ROW
# ======================================================


def build_future_row(latest_row, forecast_week, budget_multiplier=1.0):
    row = latest_row.copy()

    row["budget"] *= budget_multiplier
    row["spend"] *= budget_multiplier

    week_num = forecast_week.isocalendar().week

    row["week_of_year"] = int(week_num)

    row["week_sin"] = np.sin(2 * np.pi * week_num / 52)

    row["week_cos"] = np.cos(2 * np.pi * week_num / 52)

    return row


# ======================================================
# FORECAST CHANNEL
# ======================================================


def forecast_channel(model, latest_row, horizon_weeks, budget_multiplier=1.0):
    forecasts = []

    future_dates = pd.date_range(
        start=(pd.to_datetime(latest_row["week_start"]) + pd.Timedelta(days=7)),
        periods=horizon_weeks,
        freq="W-MON",
    )

    for dt in future_dates:
        row = build_future_row(latest_row, dt, budget_multiplier)

        X = pd.DataFrame([row])[FEATURES]

        pred_log = model.predict(X)

        revenue = np.expm1(pred_log[0])

        spend = float(row["spend"])

        roas = revenue / spend if spend > 0 else 0

        forecasts.append(
            {
                "date": dt,
                "channel": latest_row["channel"],
                "revenue": revenue,
                "spend": spend,
                "roas": roas,
            }
        )

    return pd.DataFrame(forecasts)


# ======================================================
# PRETTY CONSOLE REPORT
# ======================================================


def print_forecast_report(results):

    print("\n")
    print("=" * 80)
    print("MEDIA REVENUE FORECAST REPORT")
    print("=" * 80)

    for horizon in [30, 60, 90]:
        print("\n")
        print("=" * 80)
        print(f"{horizon}-DAY FORECAST")
        print("=" * 80)

        horizon_df = results[results["Forecast Horizon (Days)"] == horizon]

        channel_rows = horizon_df[horizon_df["Record Type"] == "channel"]

        summary_row = horizon_df[horizon_df["Record Type"] == "summary"].iloc[0]

        for _, row in channel_rows.iterrows():
            print(f"\n{row['Channel'].upper()}")

            print(f"Revenue       : ${row['Revenue Forecast']:,.2f}")

            print(f"Spend         : ${row['Spend Forecast']:,.2f}")

            print(f"ROAS          : {row['ROAS Forecast']:.2f}")

            print(f"Contribution  : {row['Revenue Contribution (%)']:.2f}%")

        print("\n" + "-" * 80)

        print("TOTAL")

        print(f"Revenue       : ${summary_row['Revenue Forecast']:,.2f}")

        print(f"Spend         : ${summary_row['Spend Forecast']:,.2f}")

        print(f"Blended ROAS  : {summary_row['ROAS Forecast']:.2f}")

        print("-" * 80)

    print("\n")
    print("=" * 80)
    print("FORECAST FILE GENERATED SUCCESSFULLY")
    print("=" * 80)


# ======================================================
# MAIN
# ======================================================

def main():
    parser = argparse.ArgumentParser(
        description="Generate marketing revenue forecasts from prepared features."
    )

    parser.add_argument(
        "--model-path",
        default="pickle/model.pkl",
        help="Path to the trained model bundle.",
    )
    parser.add_argument(
        "--features-path",
        default="weekly_features.parquet",
        help="Path to the generated weekly feature dataset.",
    )
    parser.add_argument(
        "--output-path",
        "--output",
        dest="output_path",
        default="output/predictions.csv",
        help="Path where forecast predictions will be written.",
    )

    args = parser.parse_args()

    model_path = Path(args.model_path)
    features_path = Path(args.features_path)
    output_path = Path(args.output_path)

    if not model_path.is_file():
        raise FileNotFoundError(f"Model file not found: {model_path}")

    if not features_path.is_file():
        raise FileNotFoundError(
            f"Feature file not found: {features_path}. "
            "Run feature generation before prediction."
        )

    print(f"\nLoading model from: {model_path}")

    bundle = joblib.load(model_path)
    model = bundle["model"]
    FEATURES[:] = bundle["features"]

    print(f"Loading features from: {features_path}")

    df = pd.read_parquet(features_path)

    latest = df.sort_values("week_start").groupby("channel").tail(1)

    budget_scenarios = {
        "google": 1.0,
        "meta": 1.0,
        "bing": 1.0,
    }

    horizons = {
        30: 4,
        60: 8,
        90: 13,
    }

    all_results = []

    for horizon_days, weeks in horizons.items():
        for _, row in latest.iterrows():
            channel = row["channel"]
            multiplier = budget_scenarios.get(channel, 1.0)

            fcst = forecast_channel(
                model=model,
                latest_row=row,
                horizon_weeks=weeks,
                budget_multiplier=multiplier,
            )

            total_revenue = fcst["revenue"].sum()
            total_spend = fcst["spend"].sum()
            total_roas = total_revenue / total_spend if total_spend > 0 else 0

            all_results.append(
                {
                    "row_type": "channel",
                    "forecast_horizon_days": horizon_days,
                    "channel": channel,
                    "forecast_revenue": round(total_revenue, 2),
                    "forecast_spend": round(total_spend, 2),
                    "forecast_roas": round(total_roas, 4),
                }
            )

    results = pd.DataFrame(all_results)

    results["revenue_contribution_pct"] = 0.0

    for horizon in results["forecast_horizon_days"].unique():
        mask = results["forecast_horizon_days"] == horizon
        total_revenue = results.loc[mask, "forecast_revenue"].sum() # type: ignore

        if total_revenue > 0:
            results.loc[mask, "revenue_contribution_pct"] = (
                results.loc[mask, "forecast_revenue"] / total_revenue * 100 # type: ignore
            )

    summary_rows = []

    for horizon in results["forecast_horizon_days"].unique():
        horizon_df = results[results["forecast_horizon_days"] == horizon]

        total_revenue = horizon_df["forecast_revenue"].sum()
        total_spend = horizon_df["forecast_spend"].sum()
        blended_roas = total_revenue / total_spend if total_spend > 0 else 0

        summary_rows.append(
            {
                "row_type": "summary",
                "forecast_horizon_days": horizon,
                "channel": "ALL",
                "forecast_revenue": round(total_revenue, 2),
                "forecast_spend": round(total_spend, 2),
                "forecast_roas": round(blended_roas, 4),
                "revenue_contribution_pct": 100.0,
            }
        )

    results = pd.concat([results, pd.DataFrame(summary_rows)], ignore_index=True)

    results = results.sort_values(
        ["forecast_horizon_days", "row_type", "channel"]
    )

    results = results.rename(
        columns={
            "row_type": "Record Type",
            "forecast_horizon_days": "Forecast Horizon (Days)",
            "channel": "Channel",
            "forecast_revenue": "Revenue Forecast",
            "forecast_spend": "Spend Forecast",
            "forecast_roas": "ROAS Forecast",
            "revenue_contribution_pct": "Revenue Contribution (%)",
        }
    )

    results = results[
        [
            "Record Type",
            "Forecast Horizon (Days)",
            "Channel",
            "Revenue Forecast",
            "Spend Forecast",
            "ROAS Forecast",
            "Revenue Contribution (%)",
        ]
    ]

    output_path.parent.mkdir(parents=True, exist_ok=True)

    print("\nGenerating AI-assisted causal summaries...")

    results = enrich_predictions_with_ai(results)

    results.to_csv(output_path, index=False)

    print_forecast_report(results)
    print(f"\nForecast file saved to: {output_path}")

if __name__ == "__main__":
    main()
