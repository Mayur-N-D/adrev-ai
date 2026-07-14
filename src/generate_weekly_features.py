import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder


def generate_features(df: pd.DataFrame, encoder_path: Path) -> pd.DataFrame:
    df = df.copy()

    df["week_start"] = pd.to_datetime(df["week_start"])
    df = df.sort_values(["channel", "week_start"])

    # Week features
    df["year"] = df["week_start"].dt.year
    df["week_of_year"] = df["week_start"].dt.isocalendar().week.astype(int)

    # Cyclical seasonality
    df["week_sin"] = np.sin(2 * np.pi * df["week_of_year"] / 52)
    df["week_cos"] = np.cos(2 * np.pi * df["week_of_year"] / 52)

    # Efficiency metrics
    df["ctr"] = np.where(df["impressions"] > 0, df["clicks"] / df["impressions"], 0)
    df["cvr"] = np.where(df["clicks"] > 0, df["conversions"] / df["clicks"], 0)
    df["roas"] = np.where(df["spend"] > 0, df["revenue"] / df["spend"], 0)
    df["profit"] = df["revenue"] - df["spend"]

    group_col = ["channel"]
    lag_periods = [4, 8, 13, 26]

    # Lag features
    for lag in lag_periods:
        df[f"revenue_lag_{lag}"] = df.groupby(group_col)["revenue"].shift(lag)
        df[f"spend_lag_{lag}"] = df.groupby(group_col)["spend"].shift(lag)
        df[f"profit_lag_{lag}"] = df.groupby(group_col)["profit"].shift(lag)

    # Rolling features
    for window in lag_periods:
        df[f"rolling_revenue_{window}"] = df.groupby(group_col)["revenue"].transform(
            lambda x: x.shift(1).rolling(window).mean()
        )
        df[f"rolling_spend_{window}"] = df.groupby(group_col)["spend"].transform(
            lambda x: x.shift(1).rolling(window).mean()
        )
        df[f"rolling_profit_{window}"] = df.groupby(group_col)["profit"].transform(
            lambda x: x.shift(1).rolling(window).mean()
        )
        df[f"rolling_roas_{window}"] = df.groupby(group_col)["roas"].transform(
            lambda x: x.shift(1).rolling(window).mean()
        )

    # Growth features
    df["revenue_growth_13"] = np.where(
        df["revenue_lag_26"] > 0,
        (df["revenue_lag_13"] - df["revenue_lag_26"]) / df["revenue_lag_26"],
        0,
    )
    df["spend_growth_13"] = np.where(
        df["spend_lag_26"] > 0,
        (df["spend_lag_13"] - df["spend_lag_26"]) / df["spend_lag_26"],
        0,
    )

    # Channel encoding
    encoder = LabelEncoder()
    df["channel_encoded"] = encoder.fit_transform(df["channel"])

    encoder_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(encoder, encoder_path)

    # Cleanup
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    df[numeric_cols] = df[numeric_cols].replace([np.inf, -np.inf], np.nan).fillna(0)

    return df


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate weekly forecasting features from weekly channel data."
    )
    parser.add_argument(
        "--input-path",
        default="data/channel_weekly.csv",
        help="Path to weekly channel CSV. Default: data/channel_weekly.csv",
    )
    parser.add_argument(
        "--output-path",
        default="weekly_features.parquet",
        help="Path for generated features Parquet file. Default: weekly_features.parquet",
    )
    parser.add_argument(
        "--encoder-path",
        default="pickle/channel_encoder.pkl",
        help="Path for the saved channel encoder. Default: pickle/channel_encoder.pkl",
    )
    args = parser.parse_args()

    input_path = Path(args.input_path)
    output_path = Path(args.output_path)
    encoder_path = Path(args.encoder_path)

    if not input_path.is_file():
        raise FileNotFoundError(f"Weekly channel input file not found: {input_path}")

    df = pd.read_csv(input_path)
    features = generate_features(df, encoder_path)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    features.to_parquet(output_path, index=False)

    print("\nWeekly Feature Generation Complete")
    print(f"Rows: {len(features)}")
    print(f"Columns: {len(features.columns)}")
    print(f"\nSaved: {output_path}")


if __name__ == "__main__":
    main()
