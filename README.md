# ADREV-AI Marketing Revenue Forecasting Platform

## Overview

The **Marketing Revenue Forecasting Platform** is a CLI-first machine learning system for forecasting ecommerce revenue and Return on Ad Spend (ROAS) across paid marketing channels.

The project has three layers:

1. **Forecasting engine** — the authoritative backend that processes advertising data, engineers features, loads a trained model, and generates forecasts.
2. **Flask dashboard** — a lightweight upload and visualization layer that runs the existing pipeline and displays results from `output/predictions.csv`.
3. **AI insights summarizer** — an optional LLM-powered layer that summarizes completed forecast results in clear, business-friendly language.

The forecasting engine remains the source of truth. The Flask application does not contain forecasting calculations, model logic, budget simulation logic, or duplicate prediction code.

The AI insights summarizer does not generate forecasts, make independent predictions, modify model output, or replace the forecasting engine. It only analyzes and summarizes the already-generated values in output/predictions.csv.

---

## Environment & Reproducibility

### Python Version

This project was developed and tested with:

**Python 3.13.12**

Use Python 3.13.12 to reproduce the project environment and ensure compatibility with the included pre-trained model.

---

## Key Capabilities

* Multi-channel marketing performance forecasting
* Google Ads, Meta Ads, and Bing Ads support
* 30-day, 60-day, and 90-day forecast generation in one pipeline run
* Revenue, spend, ROAS, and contribution analysis
* Channel-level and portfolio-level forecast summaries
* CSV upload workflow through a Flask web interface
* Interactive dashboard charts and KPI cards
* AI/LLM-powered forecast insights summarization
* AI summaries based only on generated prediction results
* CLI support for Windows, Linux, and macOS
* Reproducible predictions using a pre-trained model

---

## Supported Marketing Channels

* Google Ads
* Meta Ads
* Bing Ads

---

## Architecture

```text
User Uploads CSV Files
        │
        ▼
Flask Application
        │
        ▼
Files Saved to data/
        │
        ▼
Existing Forecasting Pipeline Runs
        │
        ▼
output/predictions.csv Generated
        │ 
        ├──────────────────────────────► Dashboard predictions.csv 
        │                                       │ 
        │                                       ▼ 
        │                               KPIs, Tables, and Charts Rendered 
        │
        └──────────────────────────────► AI/LLM Insights Summarizer 
                                                │ 
                                                ▼ 
                                        Plain-Language Forecast Summary
```

### Important Design Principle

```text
Forecasting Engine = Source of Truth
predictions.csv = Dashboard Data Source
Flask Dashboard = Upload + Visualization Layer
AI/LLM Summarizer = Read-Only Prediction Summary Layer
```

The dashboard never reruns the model when a user switches between 30, 60, and 90-day views. It filters forecast data already generated in `predictions.csv`.

---
## Forecasting Workflow

```text
Raw Campaign Data
        │
        ▼
Channel Aggregation
        │
        ▼
Weekly Aggregation
        │
        ▼
Feature Engineering
        │
        ▼
Revenue Response Model
        │
        ▼
Forecast Generation
        │
        ▼
output/predictions.csv
```

---
## AI-Powered Forecast Insights

The platform includes an optional AI/LLM summarization feature for turning forecast output into concise, readable business insights.

The summarizer can use any supported LLM provider or API key configured through environment variables. It receives forecast metrics already produced by the machine learning pipeline and generates a natural-language explanation of those results.

### What the AI Summarizer Does

The AI summarizer can describe:

* Expected revenue, spend, and ROAS for the selected forecast horizon
* Portfolio-level trends visible in the generated forecast data
* Differences between 30-day, 60-day, and 90-day forecast horizons
### What the AI Summarizer Does Not Do

The AI summarizer does not:

* Generate revenue, spend, ROAS, or contribution predictions
* Train, retrain, or modify the machine learning model
* Replace the XGBoost forecasting model

### LLM Configuration

Configure your preferred AI provider/API key in the .env file.

Example:
```bash
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_api_key_here
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
GEMINI_MODEL=gemini-2.0-flash
```
Keep .env private and do not commit API keys to version control.

The application should continue to provide forecast tables, KPI cards, and charts even when an LLM API key is not configured. The AI summary is an optional enhancement and does not affect forecast generation.

---

## Repository Structure

```text
ad-forecasting-engine/
│
├── data/
│   ├── bing_campaign_stats.csv
│   ├── channel_daily.csv
│   ├── channel_weekly.csv
│   ├── google_ads_campaign_stats.csv
│   ├── meta_ads_campaign_stats.csv
│   └── unified_data.csv
│
├── output/
│   ├── pipeline_artifacts/
│   │   ├── channel_daily.csv
│   │   ├── weekly_channel_daily.csv
│   │   └── weekly_features.parquet
│   └── predictions.csv
│
├── pickle/
│   ├── channel_encoder.pkl
│   └── model.pkl
│
├── src/
│   ├── ai_insights_service.py
│   ├── build_channel_dataset.py
│   ├── build_weekly_channel_dataset.py
│   ├── generate_weekly_features.py
│   ├── llm_service.py
│   ├── predict.py
│   ├── preprocess.py
│   └── train.py
│
├── web/
│   ├── services/
│   │   ├── __init__.py
│   │   ├── dashboard_service.py
│   │   ├── forecast_runner.py
│   │   └── pdf_service.py
│   │
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css
│   │   ├── images/
│   │   │   ├── ai-icon.webp
│   │   │   ├── facebook-meta-logo.png
│   │   │   ├── google-ads-logo.png
│   │   │   ├── logo.png
│   │   │   └── microsoft-logo.png
│   │   ├── js/
│   │   │   ├── forecast.js
│   │   │   └── theme.js
│   │   └── videos/
│   │       └── forecast-loading.mp4
│   │
│   ├── templates/
│   │   ├── analysis.html
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   └── index.html
│   │
│   └── __init__.py
│
├── .env
├── .gitignore
├── app.py
├── README.md
├── requirements.txt
├── run.bat
├── run.sh
```

---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/omkargurav0216-code/ad-forecasting-engine.git
cd ad-forecasting-engine
```
### 2. Python Version

This project requires **Python 3.13.12**.

Verify your installed version:

```bash
python --version
```

### 3. Create a Virtual Environment

#### Linux / macOS

```bash
python -m venv venv
source venv/bin/activate
```

#### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

If Flask is not already listed in `requirements.txt`, install it with:

```bash
pip install flask
```

---

## Running the Forecasting Engine from the CLI

The CLI pipeline remains fully supported. The complete forecasting pipeline runs through the root-level run.sh script.

### Linux, macOS, or Git Bash on Windows

#### Make the Script Executable

```bash
chmod +x run.sh
```
#### Run with Local Defaults
From the repository root:

```bash
./run.sh
```
#### Run with Explicit Arguments
The script follows this interface:
```bash
./run.sh <DATA_DIR> <MODEL_PATH> <OUTPUT_PATH>
```
Example:
```bash
./run.sh ./data ./pickle/model.pkl ./output/predictions.csv
```

### Windows

```bash
run.bat
```

The pipeline automatically:

1. Loads Google Ads, Meta Ads, and Bing Ads campaign data
2. Builds a channel-level dataset
3. Builds weekly channel-level data
4. Generates forecasting features
5. Loads the pre-trained model
6. Produces 30, 60, and 90-day forecasts
7. Writes results to:


### Output

After a successful run, predictions are written to:

```text
output/predictions.csv
```

The pipeline generates forecasts for 30, 60, and 90 days.

---

## Running the Flask Dashboard

Start the Flask application from the repository root:

```bash
python app.py
```

Then open:

```text
http://127.0.0.1:5000
```

### Dashboard Workflow

1. Upload the three required CSV files:

   * Google Ads CSV
   * Meta Ads CSV
   * Bing Ads CSV

2. Click **Generate Forecast**.

3. The Flask app saves the uploaded files into:

```text
data/google_ads_campaign_stats.csv
data/meta_ads_campaign_stats.csv
data/bing_campaign_stats.csv
```

4. Flask runs the existing Python forecasting pipeline.

5. The pipeline generates:

```text
output/predictions.csv
```

6. The dashboard redirects to the forecast results page.

---

## Input Data

Place the source advertising datasets inside the `data/` directory, or upload them through the Flask application.

| File                            | Description                     |
| ------------------------------- | ------------------------------- |
| `google_ads_campaign_stats.csv` | Google Ads campaign performance |
| `meta_ads_campaign_stats.csv`   | Meta Ads campaign performance   |
| `bing_campaign_stats.csv`       | Bing Ads campaign performance   |

Required fields should include campaign-level metrics such as:

* Date
* Campaign Name
* Spend
* Clicks
* Impressions
* Conversions
* Revenue

---

## Output

Forecast results are written to:

```text
output/predictions.csv
```

This file is the single source of truth for the dashboard.

### Output Columns

| Column                     | Description                                                      |
| -------------------------- | ---------------------------------------------------------------- |
| `Record Type`              | `channel` for channel rows or `summary` for total portfolio rows |
| `Forecast Horizon (Days)`  | Forecast horizon: 30, 60, or 90                                  |
| `Channel`                  | Google, Meta, Bing, or `ALL` for summary rows                    |
| `Revenue Forecast`         | Predicted revenue for the horizon                                |
| `Spend Forecast`           | Forecasted advertising spend                                     |
| `ROAS Forecast`            | Forecast revenue divided by forecast spend                       |
| `Revenue Contribution (%)` | Percentage contribution of each channel to total revenue         |

### Example Output

| Record Type | Forecast Horizon (Days) | Channel | Revenue Forecast | Spend Forecast | ROAS Forecast | Revenue Contribution (%) |
| ----------- | ----------------------: | ------- | ---------------: | -------------: | ------------: | -----------------------: |
| channel     |                      30 | google  |        130103.97 |       20215.89 |          6.44 |                    90.40 |
| channel     |                      30 | meta    |         12583.67 |        2435.00 |          5.17 |                     8.74 |
| channel     |                      30 | bing    |          1229.78 |        1255.12 |          0.98 |                     0.86 |
| summary     |                      30 | ALL     |        143917.42 |       23906.01 |          6.02 |                   100.00 |

---

## Forecast Horizons

The pipeline always generates all supported horizons in one execution:

* 30 Days
* 60 Days
* 90 Days

Users do not select a forecast horizon before running the model.

The dashboard provides horizon buttons to filter already-generated data from `predictions.csv`.

---

## Dashboard Features

The Flask dashboard reads only from `output/predictions.csv`.

### KPI Cards

For the selected horizon, the dashboard displays:

* Total Forecast Revenue
* Total Forecast Spend
* Blended ROAS
* Best Performing Channel
* Top Revenue Contribution Percentage

### AI Forecast Summary

When an LLM API key is configured, the dashboard displas a plain-language summary of the selected forecast results.

The summary is generated only from the dashboard's existing prediction data and is intended to help users interpret the results more quickly.

### Charts

The dashboard includes:

* Revenue by Channel
* Spend by Channel
* ROAS by Channel
* Revenue Contribution by Channel
* 30 / 60 / 90-Day Revenue Comparison

### Channel Forecast Table

The table displays:

* Channel
* Forecast Revenue
* Forecast Spend
* Forecast ROAS
* Revenue Contribution Percentage

---

## Metrics Produced

### Channel-Level Metrics

For each marketing channel:

* Revenue Forecast
* Spend Forecast
* ROAS Forecast
* Revenue Contribution (%)

### Portfolio-Level Metrics

Across all channels:

* Total Forecast Revenue
* Total Forecast Spend
* Blended ROAS
* Best Performing Channel

---

## Machine Learning Model

The forecasting engine uses a pre-trained **XGBoost Regression Model** trained on historical marketing performance data.

### Features Used

* Weekly channel-level spend aggregation
* Budget and spend patterns
* Historical spend lags
* Rolling spend averages
* Spend growth indicators
* Seasonal week-of-year features
* Channel encoding

### Model Objective

The model learns the relationship between advertising investment and ecommerce revenue, enabling future revenue prediction based on channel-level spend patterns and historical performance.

---

## Reproducibility

A pre-trained model is included in the repository:

```text
pickle/model.pkl
```

Forecast generation loads the stored model directly and does not retrain during normal execution.

This provides:

* Consistent predictions
* Reproducible results
* Faster forecast generation
* Stable dashboard outputs

---

## Dependencies

Major libraries used:

* Flask
* pandas
* numpy
* scikit-learn
* xgboost
* joblib
* protobuf
* openai
* python-dotenv

Install all dependencies with:

```bash
pip install -r requirements.txt
```

---

## Troubleshooting

### Flask cannot find templates

Ensure `app.py` initializes Flask with the web folders:

```python
app = Flask(
    __name__,
    template_folder="web/templates",
    static_folder="web/static"
)
```

### Pipeline fails from the Flask app

Ensure the Flask runner executes scripts using the active Python environment:

```python
sys.executable
```

This helps ensure Flask and the forecasting pipeline use the same installed packages.

### `predictions.csv` is missing

Run the pipeline manually from the project root:

```bash
bash run.sh
```

or on Windows:

```bash
run.bat
```

Then verify that this file exists:

```text
output/predictions.csv
```

---

## Future Enhancements

Potential improvements include:

* Scenario-based forecasting
* Confidence intervals
* Automated model retraining
* Additional marketing channel integrations
* Forecast history tracking
* Authentication and user management

---

## Authors

Developed by **Team ROC**

- [Mayur N Dharwadkar](https://github.com/Mayur-N-D)
- [Omkar Gurav](https://github.com/omkargurav0216-code)

---

## Hackathon

Built for **NetElixir AIgnition 3.0 2026** 

---

## License

This project is intended for internal analytics, forecasting, and marketing measurement purposes.

Modify and distribute according to your organization's licensing requirements.
 