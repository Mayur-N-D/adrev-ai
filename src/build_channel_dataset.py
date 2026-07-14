import argparse
from pathlib import Path

import pandas as pd


def build_channel_dataset(data_dir: Path, output_path: Path) -> None:
    input_path = data_dir / "unified_data.csv"

    if not input_path.is_file():
        raise FileNotFoundError(f"Input data file not found: {input_path}")

    df = pd.read_csv(input_path)

    df["date"] = pd.to_datetime(df["date"])

    daily = df.groupby(["date", "channel"], as_index=False).agg(
        {
            "spend": "sum",
            "revenue": "sum",
            "clicks": "sum",
            "impressions": "sum",
            "conversions": "sum",
            "budget": "sum",
        }
    )

    daily = daily.sort_values(["channel", "date"])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    daily.to_csv(output_path, index=False)

    print(f"Saved: {output_path}")
    print("\nShape:", daily.shape)
    print("\nChannels:")
    print(daily["channel"].value_counts())


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build a daily channel-level dataset from unified marketing data."
    )
    parser.add_argument(
        "--data-dir",
        default="data",
        help="Directory containing unified_data.csv. Default: data",
    )
    parser.add_argument(
        "--output-path",
        default="data/channel_daily.csv",
        help="CSV path for the generated daily channel dataset.",
    )
    args = parser.parse_args()

    build_channel_dataset(
        data_dir=Path(args.data_dir),
        output_path=Path(args.output_path),
    )


if __name__ == "__main__":
    main()
