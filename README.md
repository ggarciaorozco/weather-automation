# Automated Weather & Anomaly Alert System

A lightweight, automated Python pipeline that integrates with the [Open-Meteo API](https://open-meteo.com/), validates and processes meteorological data, logs execution history, and triggers threshold-based anomaly alerts for **Santa Marta, Colombia**.

Built to run reliably with **zero manual intervention** via GitHub Actions.

## Key Features
- **Resilient API Integration:** Fetches real-time temperature, humidity, wind speed, and precipitation with timeouts, HTTP status validation, and retry logic.
- **Data Validation & Processing:** Verifies payload structure and sanity-checks temperature ranges before appending clean records to `data/weather_history.csv`.
- **Automated Anomaly Alerts:** Evaluates business rules (high temperature, strong winds, rainfall) and logs warnings to `logs/alerts.log`.
- **Structured Logging:** Tracks every run, warning, and error in `logs/pipeline.log` for easy troubleshooting.
- **Scheduled Cloud Automation:** Runs automatically every 6 hours using GitHub Actions (`.github/workflows/pipeline.yml`) and commits updated datasets back to the repository.

## Project Structure
    weather-automation/
    ├── .github/workflows/
    │   └── pipeline.yml        # Automated 6-hour cron schedule
    ├── data/
    │   └── weather_history.csv # Historical validated records
    ├── logs/
    │   ├── pipeline.log        # Execution and error logs
    │   └── alerts.log          # Triggered anomaly alerts
    ├── monitor.py              # Main pipeline script
    ├── requirements.txt
    └── README.md

## Run Locally
    python -m venv venv
    source venv/Scripts/activate   # Windows Git Bash
    pip install -r requirements.txt
    python monitor.py

## Future Improvements
- Send real-time alerts via Telegram/Discord webhook or email.
- Add unit tests with `pytest` for validation and alert rules.
- Build an optional Streamlit dashboard to visualize historical trends.
