import csv
import logging
import time
from datetime import datetime
from pathlib import Path
import requests

# Configuración de rutas
DATA_DIR = Path("data")
LOG_DIR = Path("logs")
DATA_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)

CSV_FILE = DATA_DIR / "weather_history.csv"
ALERTS_FILE = LOG_DIR / "alerts.log"

# Configuración de logging profesional
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "pipeline.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("weather_monitor")

# Coordenadas de Santa Marta, Colombia
LAT = 11.2408
LON = -74.1990
API_URL = (
    f"https://api.open-meteo.com/v1/forecast"
    f"?latitude={LAT}&longitude={LON}"
    f"&current=temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation"
    f"&timezone=America%2FBogota"
)

# Umbrales de alerta (reglas de negocio)
TEMP_THRESHOLD = 33.0      # °C
WIND_THRESHOLD = 25.0      # km/h
RAIN_THRESHOLD = 0.5       # mm


def fetch_weather(max_retries: int = 3, timeout: int = 10) -> dict:
    """Consulta la API de Open-Meteo con reintentos y manejo de errores."""
    for attempt in range(1, max_retries + 1):
        try:
            logger.info(f"Consultando API (intento {attempt}/{max_retries})...")
            response = requests.get(API_URL, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.warning(f"Error en intento {attempt}: {e}")
            if attempt < max_retries:
                time.sleep(2 * attempt)
            else:
                logger.error("Se agotaron los reintentos.")
                raise


def process_and_validate(raw_data: dict) -> dict:
    """Limpia, valida y estructura los datos recibidos."""
    current = raw_data.get("current")
    if not current:
        raise ValueError("La respuesta de la API no contiene el bloque 'current'.")

    record = {
        "recorded_at": datetime.now().isoformat(timespec="seconds"),
        "api_time": current.get("time"),
        "temperature_c": float(current.get("temperature_2m", 0)),
        "humidity_pct": float(current.get("relative_humidity_2m", 0)),
        "wind_kmh": float(current.get("wind_speed_10m", 0)),
        "precipitation_mm": float(current.get("precipitation", 0)),
    }

    if not (-50 <= record["temperature_c"] <= 60):
        raise ValueError(f"Temperatura fuera de rango válido: {record['temperature_c']}°C")

    logger.info(
        f"Datos válidos: {record['temperature_c']}°C | "
        f"Humedad: {record['humidity_pct']}% | "
        f"Viento: {record['wind_kmh']} km/h | "
        f"Lluvia: {record['precipitation_mm']} mm"
    )
    return record


def save_to_csv(record: dict) -> None:
    """Guarda el registro en el histórico CSV (crea encabezados si es nuevo)."""
    file_exists = CSV_FILE.exists()
    with open(CSV_FILE, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=record.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(record)
    logger.info(f"Registro guardado en {CSV_FILE}.")


def check_alerts(record: dict) -> None:
    """Evalúa reglas de negocio y genera alertas si se superan los umbrales."""
    alerts = []
    if record["temperature_c"] >= TEMP_THRESHOLD:
        alerts.append(f"CALOR ALTO: {record['temperature_c']}°C (umbral {TEMP_THRESHOLD}°C)")
    if record["wind_kmh"] >= WIND_THRESHOLD:
        alerts.append(f"VIENTO FUERTE: {record['wind_kmh']} km/h (umbral {WIND_THRESHOLD} km/h)")
    if record["precipitation_mm"] >= RAIN_THRESHOLD:
        alerts.append(f"LLUVIA DETECTADA: {record['precipitation_mm']} mm")

    if alerts:
        timestamp = record["recorded_at"]
        with open(ALERTS_FILE, mode="a", encoding="utf-8") as f:
            for alert in alerts:
                msg = f"{timestamp} | ALERTA | {alert}"
                logger.warning(msg)
                f.write(msg + "\n")
    else:
        logger.info("Condiciones normales. Sin alertas activas.")


def main():
    logger.info("=== Iniciando Weather Automation Pipeline ===")
    try:
        raw_data = fetch_weather()
        record = process_and_validate(raw_data)
        save_to_csv(record)
        check_alerts(record)
        logger.info("=== Ejecución completada con éxito ===")
    except Exception as e:
        logger.exception(f"Fallo crítico en el pipeline: {e}")
        raise


if __name__ == "__main__":
    main()
