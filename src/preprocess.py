import argparse
import pandas as pd
from pathlib import Path


# ==========================================================
# GOOGLE ADS
# ==========================================================
def preprocess_google(filepath):
    df = pd.read_csv(filepath)

    google = pd.DataFrame(
        {
            "date": pd.to_datetime(df["segments_date"]),
            "channel": "google",
            "campaign_name": df["campaign_name"],
            "spend": df["metrics_cost_micros"] / 1_000_000,
            "revenue": df["metrics_conversions_value"],
            "clicks": df["metrics_clicks"],
            "impressions": df["metrics_impressions"],
            "conversions": df["metrics_conversions"],
            "budget": df["campaign_budget_amount"],
        }
    )

    return google


# ==========================================================
# BING ADS
# ==========================================================
def preprocess_bing(filepath):
    df = pd.read_csv(filepath)

    bing = pd.DataFrame(
        {
            "date": pd.to_datetime(df["TimePeriod"]),
            "channel": "bing",
            "campaign_name": df["CampaignName"],
            "spend": df["Spend"],
            "revenue": df["Revenue"],
            "clicks": df["Clicks"],
            "impressions": df["Impressions"],
            "conversions": df["Conversions"],
            "budget": df["DailyBudget"],
        }
    )

    return bing


# ==========================================================
# META ADS
# ==========================================================
def preprocess_meta(filepath):
    df = pd.read_csv(filepath)

    # Use purchase if available
    if "purchase" in df.columns:
        conversions = df["purchase"]
    else:
        conversions = 0

    meta = pd.DataFrame(
        {
            "date": pd.to_datetime(df["date_start"]),
            "channel": "meta",
            "campaign_name": df["campaign_name"],
            "spend": df["spend"],
            "revenue": df["conversion"],
            "clicks": df["clicks"],
            "impressions": df["impressions"],
            "conversions": conversions,
            "budget": df["daily_budget"],
        }
    )

    return meta


# ==========================================================
# CLEANING
# ==========================================================
def clean_dataframe(df):

    numeric_cols = [
        "spend",
        "revenue",
        "clicks",
        "impressions",
        "conversions",
        "budget",
    ]

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df[numeric_cols] = df[numeric_cols].fillna(0)

    df["campaign_name"] = df["campaign_name"].astype(str).fillna("unknown")

    df = df.dropna(subset=["date"])

    return df


# ==========================================================
# MAIN PIPELINE
# ==========================================================
def normalize_data(data_dir: str | Path = "data"):

    data_dir = Path(data_dir)

    google_file = None
    bing_file = None
    meta_file = None

    for file in data_dir.glob("*.csv"):
        fname = file.name.lower()

        if "google" in fname:
            google_file = file

        elif "bing" in fname:
            bing_file = file

        elif "meta" in fname:
            meta_file = file

    if google_file is None:
        raise FileNotFoundError("Google Ads file not found.")

    if bing_file is None:
        raise FileNotFoundError("Bing Ads file not found.")

    if meta_file is None:
        raise FileNotFoundError("Meta Ads file not found.")

    google = preprocess_google(google_file)
    bing = preprocess_bing(bing_file)
    meta = preprocess_meta(meta_file)

    unified = pd.concat([google, bing, meta], ignore_index=True)

    unified = clean_dataframe(unified)

    unified = unified.sort_values("date").reset_index(drop=True)

    return unified


# ==========================================================
# EXECUTE
# ==========================================================
if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Normalize Google, Bing and Meta datasets."
    )

    parser.add_argument(
        "--data-dir",
        default="data",
        help="Directory containing the input CSV files.",
    )

    args = parser.parse_args()

    data_dir = Path(args.data_dir)

    df = normalize_data(data_dir)

    output_path = data_dir / "unified_data.csv"

    output_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(output_path, index=False)

    print("=" * 50)
    print("Unified dataset created")
    print("=" * 50)

    print(df.head())
    print("\nShape:", df.shape)
    print(f"\nSaved to: {output_path}")