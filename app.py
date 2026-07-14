from flask import Flask, render_template, request, redirect, url_for, send_file
import pandas as pd

from pathlib import Path

from web.services.forecast_runner import run_forecasting_pipeline

from web.services.dashboard_service import (
    get_dashboard_data,
    get_horizon_comparison,
)

from web.services.pdf_service import create_forecast_pdf

app = Flask(__name__, template_folder="web/templates", static_folder="web/static")

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"


@app.route("/")
def home():

    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate_forecast():

    google = request.files["google_file"]
    meta = request.files["meta_file"]
    bing = request.files["bing_file"]

    google.save(DATA_DIR / "google_ads_campaign_stats.csv")

    meta.save(DATA_DIR / "meta_ads_campaign_stats.csv")

    bing.save(DATA_DIR / "bing_campaign_stats.csv")

    run_forecasting_pipeline()

    return redirect(url_for("dashboard", view="overview", horizon=30))


@app.route("/dashboard")
def dashboard():
    horizon = request.args.get("horizon", "30")
    view = request.args.get("view", "overview").lower()

    if horizon not in {"30", "60", "90"}:
        horizon = "30"

    if view not in {"overview", "analysis"}:
        view = "overview"

    dashboard_data = get_dashboard_data(int(horizon))
    comparison = get_horizon_comparison()

    template_name = "analysis.html" if view == "analysis" else "dashboard.html"

    return render_template(
        template_name,
        horizon=horizon,
        view=view,
        dashboard=dashboard_data,
        comparison=comparison,
    )


@app.route("/export/csv")
def export_csv():

    horizon = int(request.args.get("horizon", 30))

    csv_path = BASE_DIR / "output" / "predictions.csv"

    df = pd.read_csv(csv_path)

    df = df[df["Forecast Horizon (Days)"] == horizon]

    export_path = BASE_DIR / "output" / f"Forecast_{horizon}_Days.csv"

    df.to_csv(export_path, index=False)

    return send_file(
        export_path,
        as_attachment=True,
        download_name=f"ForecastIQ_{horizon}_Day_Report.csv",
    )

@app.route("/export/pdf")
def export_pdf():

    try:

        horizon = int(request.args.get("horizon", 30))

        pdf_path = create_forecast_pdf(horizon)

        print("PDF CREATED:", pdf_path)

        return send_file(
            pdf_path,
            as_attachment=True,
            download_name=f"ForecastIQ_{horizon}_Day_Report.pdf"
        )

    except Exception as e:

        import traceback

        traceback.print_exc()

        return f"<pre>{traceback.format_exc()}</pre>"


if __name__ == "__main__":
    app.run(debug=True)
