from typing import Any

import pandas as pd

from llm_service import generate_ai_insights


AI_COLUMNS = [
    "AI Insight Source",
    "AI Causal Summary",
    "AI Key Drivers",
    "AI Anomalies",
    "AI Operational Risks",
    "AI Recommended Actions",
]


def _join(items: list[str]) -> str:
    cleaned = [str(item).strip() for item in items if str(item).strip()]
    return " | ".join(cleaned)


def _as_float(row: pd.Series, column: str) -> float:
    return float(row[column])


def _build_payload(
    horizon_df: pd.DataFrame,
) -> dict[str, Any]:
    records = []

    for _, row in horizon_df.iterrows():
        records.append(
            {
                "record_type": str(row["Record Type"]),
                "channel": str(row["Channel"]),
                "forecast_revenue": round(
                    _as_float(row, "Revenue Forecast"),
                    2,
                ),
                "forecast_spend": round(
                    _as_float(row, "Spend Forecast"),
                    2,
                ),
                "forecast_roas": round(
                    _as_float(row, "ROAS Forecast"),
                    4,
                ),
                "revenue_contribution_pct": round(
                    _as_float(row, "Revenue Contribution (%)"),
                    2,
                ),
            }
        )

    return {
        "forecast_horizon_days": int(horizon_df["Forecast Horizon (Days)"].iloc[0]),
        "forecast_metrics": records,
    }


def _get_channel_row(
    all_results: pd.DataFrame,
    horizon: int,
    channel: str,
) -> pd.Series | None:
    rows = all_results[
        (all_results["Record Type"] == "channel")
        & (all_results["Forecast Horizon (Days)"] == horizon)
        & (all_results["Channel"].str.lower() == channel.lower())
    ]

    if rows.empty:
        return None

    return rows.iloc[0]


def _rule_based_insights(
    all_results: pd.DataFrame,
    horizon: int,
) -> dict[str, Any]:
    """
    Deterministic fallback. Uses only forecast dataframe metrics.
    It does not alter any forecast values.
    """

    horizon_df = all_results[all_results["Forecast Horizon (Days)"] == horizon].copy()

    channel_rows = horizon_df[horizon_df["Record Type"] == "channel"].copy()

    summary_row = horizon_df[
        (horizon_df["Record Type"] == "summary") & (horizon_df["Channel"] == "ALL")
    ].iloc[0]

    blended_roas = _as_float(summary_row, "ROAS Forecast")

    drivers: list[str] = []
    anomalies: list[str] = []
    risks: list[str] = []
    actions: list[str] = []

    dominant = channel_rows.sort_values(
        "Revenue Contribution (%)",
        ascending=False,
    ).iloc[0]

    dominant_channel = str(dominant["Channel"]).title()
    dominant_contribution = _as_float(
        dominant,
        "Revenue Contribution (%)",
    )
    dominant_roas = _as_float(dominant, "ROAS Forecast")

    if dominant_contribution > 80:
        drivers.append(
            f"{dominant_channel} is the dominant projected revenue "
            f"driver, contributing {dominant_contribution:.2f}% of "
            f"forecast revenue with {dominant_roas:.2f} ROAS."
        )
        risks.append(
            f"High dependence on {dominant_channel} creates channel-concentration risk."
        )
        actions.append(
            f"Monitor {dominant_channel} performance against the "
            f"forecast and validate scaling assumptions."
        )
    else:
        drivers.append(
            f"{dominant_channel} is the largest projected revenue "
            f"contributor at {dominant_contribution:.2f}%."
        )

    for _, row in channel_rows.iterrows():
        channel = str(row["Channel"]).title()
        roas = _as_float(row, "ROAS Forecast")
        contribution = _as_float(row, "Revenue Contribution (%)")

        if roas < 1.0:
            anomalies.append(
                f"{channel} forecast ROAS is {roas:.2f}, below 1.0, "
                f"indicating forecast revenue is lower than forecast spend."
            )
            risks.append(
                f"{channel} may be unprofitable after margin and operating costs."
            )
            actions.append(
                f"Review, optimize, or reduce spend for {channel}; "
                f"investigate targeting and conversion tracking."
            )

        elif 1.0 <= roas <= 1.2:
            anomalies.append(f"{channel} forecast ROAS is {roas:.2f}, near break-even.")
            risks.append(
                f"{channel} should be evaluated against margin-based "
                f"profitability thresholds."
            )
            actions.append(
                f"Reassess {channel} against margin-based profitability "
                f"thresholds before scaling spend."
            )

        if channel.lower() != dominant_channel.lower() and roas > 1.2:
            drivers.append(
                f"{channel} is an efficient secondary channel with "
                f"{roas:.2f} ROAS and {contribution:.2f}% projected "
                f"revenue contribution."
            )

    # Compare current horizon with 30 and 90 day channel metrics.
    if horizon in (30, 60, 90):
        for channel in channel_rows["Channel"].unique():
            row_30 = _get_channel_row(all_results, 30, str(channel))
            row_90 = _get_channel_row(all_results, 90, str(channel))

            if row_30 is None or row_90 is None:
                continue

            roas_30 = _as_float(row_30, "ROAS Forecast")
            roas_90 = _as_float(row_90, "ROAS Forecast")

            contribution_30 = _as_float(
                row_30,
                "Revenue Contribution (%)",
            )
            contribution_90 = _as_float(
                row_90,
                "Revenue Contribution (%)",
            )

            revenue_30 = _as_float(row_30, "Revenue Forecast")
            revenue_90 = _as_float(row_90, "Revenue Forecast")

            if roas_90 - roas_30 > 0.30:
                drivers.append(
                    f"The forecast indicates improving efficiency for "
                    f"{str(channel).title()}, with ROAS increasing from "
                    f"{roas_30:.2f} at 30 days to {roas_90:.2f} at "
                    f"90 days."
                )

            if revenue_90 > revenue_30 and contribution_90 < contribution_30:
                drivers.append(
                    f"{str(channel).title()} forecast revenue grows in "
                    f"absolute terms but its portfolio contribution "
                    f"declines from {contribution_30:.2f}% to "
                    f"{contribution_90:.2f}%, suggesting it is scaling "
                    f"more slowly than the leading channel."
                )

    summary_30 = _get_summary_row(all_results, 30)
    summary_90 = _get_summary_row(all_results, 90)

    if summary_30 is not None and summary_90 is not None:
        roas_30 = _as_float(summary_30, "ROAS Forecast")
        roas_90 = _as_float(summary_90, "ROAS Forecast")

        if roas_90 > roas_30:
            drivers.append(
                f"Portfolio efficiency is forecast to improve, with "
                f"blended ROAS increasing from {roas_30:.2f} to "
                f"{roas_90:.2f}."
            )

    if not anomalies:
        anomalies.append(
            "No material forecast anomaly was identified from the "
            "supplied channel-level metrics."
        )

    if not risks:
        risks.append(
            "Forecast assumptions and actual channel performance should "
            "be monitored because projected results may vary."
        )

    if not actions:
        actions.append(
            "Track actual results against the forecast and investigate "
            "material deviations."
        )

    summary = (
        f"Portfolio forecast indicates blended ROAS of {blended_roas:.2f}. "
        f"{dominant_channel} is the likely dominant projected revenue "
        f"driver."
    )

    if any(_as_float(row, "ROAS Forecast") < 1.0 for _, row in channel_rows.iterrows()):
        summary += " At least one channel is forecast below break-even."

    return {
        "causal_summary": summary,
        "key_drivers": drivers,
        "anomalies": anomalies,
        "operational_risks": risks,
        "recommended_actions": actions,
    }


def _get_summary_row(
    all_results: pd.DataFrame,
    horizon: int,
) -> pd.Series | None:
    rows = all_results[
        (all_results["Record Type"] == "summary")
        & (all_results["Channel"] == "ALL")
        & (all_results["Forecast Horizon (Days)"] == horizon)
    ]

    if rows.empty:
        return None

    return rows.iloc[0]


def _to_csv_columns(
    insights: dict[str, Any],
    source: str,
) -> dict[str, str]:
    return {
        "AI Insight Source": source,
        "AI Causal Summary": str(insights.get("causal_summary", "")).strip(),
        "AI Key Drivers": _join(insights.get("key_drivers", [])),
        "AI Anomalies": _join(insights.get("anomalies", [])),
        "AI Operational Risks": _join(insights.get("operational_risks", [])),
        "AI Recommended Actions": _join(insights.get("recommended_actions", [])),
    }


def enrich_predictions_with_ai(
    results: pd.DataFrame,
) -> pd.DataFrame:
    """
    Adds AI fields only to summary / ALL rows.

    Provider order:
    Gemini -> OpenAI -> deterministic rule-based fallback.

    Channel rows retain blank AI columns.
    """

    enriched = results.copy()

    for column in AI_COLUMNS:
        enriched[column] = ""

    summary_mask = (enriched["Record Type"] == "summary") & (
        enriched["Channel"] == "ALL"
    )

    horizons = sorted(
        enriched.loc[
            summary_mask,
            "Forecast Horizon (Days)",
        ].unique()
    )

    for horizon_value in horizons:
        horizon = int(horizon_value)

        horizon_df = enriched[enriched["Forecast Horizon (Days)"] == horizon].copy()

        payload = _build_payload(horizon_df)

        print(f"Generating AI insight for {horizon}-day forecast...")

        llm_insights, source = generate_ai_insights(payload)

        if llm_insights is None:
            print(
                f"Using deterministic rule-based fallback for {horizon}-day forecast."
            )

            llm_insights = _rule_based_insights(
                enriched,
                horizon,
            )

        ai_columns = _to_csv_columns(llm_insights, source)

        row_mask = (
            (enriched["Record Type"] == "summary")
            & (enriched["Channel"] == "ALL")
            & (enriched["Forecast Horizon (Days)"] == horizon)
        )

        for column, value in ai_columns.items():
            enriched.loc[row_mask, column] = value

    return enriched
