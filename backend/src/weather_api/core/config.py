from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openweather_api_key: SecretStr
    openweather_url: str = "https://api.openweathermap.org/data/2.5/weather"
    openweather_forecast_url: str = "https://api.openweathermap.org/data/2.5/forecast"
    openweather_timeout_seconds: float = 5.0

    admin_token: SecretStr

    db_path: Path = Path("weather.db")

    weather_cache_ttl_seconds: int = 600
    weather_cache_max_size: int = 1024
    # The provider refreshes its 3-hour forecast far less often than current conditions.
    forecast_cache_ttl_seconds: int = 1800

    cors_origins: list[str] = ["http://localhost:5173"]
