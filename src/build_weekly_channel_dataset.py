import argparse
from pathlib import Path

import pandas as pd


def build_weekly_dataset(input_path: Path, output_path: Path) -> None:
    if not input_path.is_file():
        raise FileNotFoundError(f"Channel daily input file not found: {input_path}")

    df = pd.read_csv(input_path)

    df["date"] = pd.to_datetime(df["date"])

    # Monday-based week
    df["week_start"] = df["date"].dt.to_period("W").apply(lambda r: r.start_time)

    weekly = df.groupby(["week_start", "channel"], as_index=False).agg(
        {
            "spend": "sum",
            "revenue": "sum",
            "clicks": "sum",
            "impressions": "sum",
            "conversions": "sum",
            "budget": "sum",
        }
    )

    weekly = weekly.sort_values(["channel", "week_start"])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    weekly.to_csv(output_path, index=False)

    print(f"\nSaved: {output_path}")
    print(f"Rows: {len(weekly)}")
    print(weekly["channel"].value_counts())


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Aggregate daily channel data into weekly channel data."
    )
    parser.add_argument(
        "--input-path",
        default="data/channel_daily.csv",
        help="Path to the daily channel CSV. Default: data/channel_daily.csv",
    )
    parser.add_argument(
        "--output-path",
        default="data/channel_weekly.csv",
        help="Path for the generated weekly channel CSV. Default: data/channel_weekly.csv",
    )
    args = parser.parse_args()

    build_weekly_dataset(
        input_path=Path(args.input_path),
        output_path=Path(args.output_path),
    )


if __name__ == "__main__":
    main()
