from pathlib import Path
import os


BASE_DIR = Path(__file__).resolve().parent


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "estacao-meteorologica-dev")
    DATABASE_PATH = Path(os.getenv("DATABASE_PATH", BASE_DIR / "dados.db"))
    SERIAL_PORT = os.getenv("SERIAL_PORT", "COM3")
    SERIAL_BAUD = int(os.getenv("SERIAL_BAUD", "9600"))
    API_URL = os.getenv("API_URL", "http://127.0.0.1:5000/leituras")
    AUTO_SEED = os.getenv("AUTO_SEED", "1") == "1"
    APP_HOST = os.getenv("APP_HOST", "127.0.0.1")
    APP_PORT = int(os.getenv("APP_PORT", "5000"))
    DEBUG = os.getenv("FLASK_DEBUG", "1") == "1"
