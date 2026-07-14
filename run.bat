@echo off
setlocal

set DATA_DIR=%~1
if "%DATA_DIR%"=="" set DATA_DIR=data

set MODEL_PATH=%~2
if "%MODEL_PATH%"=="" set MODEL_PATH=pickle\model.pkl

set OUTPUT_PATH=%~3
if "%OUTPUT_PATH%"=="" set OUTPUT_PATH=output\predictions.csv

set WORK_DIR=output\pipeline_artifacts
set CHANNEL_DATASET=%WORK_DIR%\channel_daily.csv
set WEEKLY_DATASET=%WORK_DIR%\weekly_channel_daily.csv
set FEATURES_PATH=%WORK_DIR%\weekly_features.parquet

if not exist "%WORK_DIR%" mkdir "%WORK_DIR%"
if not exist "output" mkdir "output"

echo ==============================================
echo Marketing Revenue Forecasting Pipeline
echo ==============================================

echo.
echo [0/5] Preprocessing input datasets...
python src\preprocess.py --data-dir "%DATA_DIR%"
if errorlevel 1 exit /b 1

echo.
echo [1/5] Building channel dataset...
python src\build_channel_dataset.py ^
    --data-dir "%DATA_DIR%" ^
    --output-path "%CHANNEL_DATASET%"
if errorlevel 1 exit /b 1

echo.
echo [2/5] Building weekly dataset...
python src\build_weekly_channel_dataset.py ^
    --input-path "%CHANNEL_DATASET%" ^
    --output-path "%WEEKLY_DATASET%"
if errorlevel 1 exit /b 1

echo.
echo [3/5] Generating features...
python src\generate_weekly_features.py ^
    --input-path "%WEEKLY_DATASET%" ^
    --output-path "%FEATURES_PATH%"
if errorlevel 1 exit /b 1

echo.
echo [4/5] Generating forecasts...
python src\predict.py ^
    --model-path "%MODEL_PATH%" ^
    --features-path "%FEATURES_PATH%" ^
    --output-path "%OUTPUT_PATH%"
if errorlevel 1 exit /b 1

echo.
echo ==============================================
echo Pipeline Complete
echo Predictions written to %OUTPUT_PATH%
echo ==============================================

endlocal