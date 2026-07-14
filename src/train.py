import pandas as pd
import numpy as np
import joblib

from pathlib import Path

from xgboost import XGBRegressor

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

np.random.seed(42)

# ======================================================
# FORECAST-SAFE FEATURES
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

TARGET = "revenue"


# ======================================================
# TIME SPLIT
# ======================================================


def time_split(df):

    cutoff = df["week_start"].quantile(0.80)

    train_df = df[df["week_start"] <= cutoff].copy()

    test_df = df[df["week_start"] > cutoff].copy()

    return train_df, test_df


# ======================================================
# METRICS
# ======================================================


def evaluate(y_true, y_pred):

    mae = mean_absolute_error(y_true, y_pred)

    rmse = np.sqrt(mean_squared_error(y_true, y_pred))

    mask = y_true > 0

    mape = np.abs((y_true[mask] - y_pred[mask]) / y_true[mask]).mean() * 100

    r2 = r2_score(y_true, y_pred)

    return mae, rmse, mape, r2


# ======================================================
# MAIN
# ======================================================


def main():

    print("\nLoading weekly features...")

    df = pd.read_parquet("weekly_features.parquet")

    df["week_start"] = pd.to_datetime(df["week_start"])

    train_df, test_df = time_split(df)

    print(f"Train rows: {len(train_df)}")

    print(f"Test rows: {len(test_df)}")

    X_train = train_df[FEATURES]

    X_test = test_df[FEATURES]

    y_train = np.log1p(train_df[TARGET])

    y_test = test_df[TARGET]

    model = XGBRegressor(
        n_estimators=800,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        objective="reg:squarederror",
        random_state=42,
        n_jobs=-1,
    )

    print("\nTraining...")

    model.fit(X_train, y_train)

    pred_log = model.predict(X_test)

    predictions = np.expm1(pred_log)

    mae, rmse, mape, r2 = evaluate(y_test, predictions)

    print("\n" + "=" * 60)
    print("FORECAST-SAFE REVENUE MODEL")
    print("=" * 60)

    print(f"MAE  : {mae:,.2f}")

    print(f"RMSE : {rmse:,.2f}")

    print(f"MAPE : {mape:.2f}%")

    print(f"R²   : {r2:.4f}")

    Path("pickle").mkdir(exist_ok=True)

    joblib.dump(
        {"model": model, "features": FEATURES, "version": "1.0", "random_state": 42},
        "pickle/model.pkl",
    )

    print("\nSaved: pickle/model.pkl")

    importance = pd.DataFrame(
        {"feature": FEATURES, "importance": model.feature_importances_}
    )

    importance = importance.sort_values("importance", ascending=False)

    print("\nTop Features:")

    print(importance)


if __name__ == "__main__":
    main()
