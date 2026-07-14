import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data"
MODEL_PATH = BASE_DIR / "pickle" / "model.pkl"

WORK_DIR = BASE_DIR / "output" / "pipeline_artifacts"
CHANNEL_DATASET = WORK_DIR / "channel_daily.csv"
WEEKLY_DATASET = WORK_DIR / "weekly_channel_daily.csv"
FEATURES_PATH = WORK_DIR / "weekly_features.parquet"
OUTPUT_PATH = BASE_DIR / "output" / "predictions.csv"


def run_step(args):

    result = subprocess.run(
        [sys.executable] + args,
        cwd=BASE_DIR,
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise Exception(
            f"""

FAILED: {' '.join(args)}

STDOUT:
{result.stdout}

STDERR:
{result.stderr}

"""
        )


def run_forecasting_pipeline():

    WORK_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Step 0 - preprocess uploaded files
    run_step([
        "src/preprocess.py",
        "--data-dir",
        str(DATA_DIR),
    ])

    # Step 1
    run_step([
        "src/build_channel_dataset.py",
        "--data-dir",
        str(DATA_DIR),
        "--output-path",
        str(CHANNEL_DATASET),
    ])

    # Step 2
    run_step([
        "src/build_weekly_channel_dataset.py",
        "--input-path",
        str(CHANNEL_DATASET),
        "--output-path",
        str(WEEKLY_DATASET),
    ])

    # Step 3
    run_step([
        "src/generate_weekly_features.py",
        "--input-path",
        str(WEEKLY_DATASET),
        "--output-path",
        str(FEATURES_PATH),
    ])

    # Step 4
    run_step([
        "src/predict.py",
        "--model-path",
        str(MODEL_PATH),
        "--features-path",
        str(FEATURES_PATH),
        "--output-path",
        str(OUTPUT_PATH),
    ])

    return True