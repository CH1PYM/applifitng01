import sqlite3
from datetime import UTC, datetime

from weather_api.cities.errors import CityAlreadySaved
from weather_api.cities.schemas import City
from weather_api.weather.schemas import CityRef

SCHEMA = """
CREATE TABLE IF NOT EXISTS cities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owm_id INTEGER NOT NULL UNIQUE,
    name TEXT NOT NULL,
    country TEXT NOT NULL,
    lat REAL NOT NULL,
    lon REAL NOT NULL,
    created_at TEXT NOT NULL
)
"""

# OpenWeather ids, so seeding needs no network call.
DEFAULT_CITIES = [
    CityRef(owm_id=3067696, name="Prague", country="CZ", lat=50.088, lon=14.4208),
    CityRef(owm_id=3128760, name="Barcelona", country="ES", lat=41.3888, lon=2.159),
    CityRef(owm_id=5892532, name="Banff", country="CA", lat=51.1762, lon=-115.5698),
    CityRef(owm_id=292223, name="Dubai", country="AE", lat=25.2582, lon=55.3047),
]


def init_schema(conn: sqlite3.Connection) -> None:
    """Create the schema and seed the default Cities; safe to run on every start."""
    with conn:
        conn.execute(SCHEMA)
        if conn.execute("SELECT 1 FROM cities LIMIT 1").fetchone() is None:
            repo = CityRepository(conn)
            for city in DEFAULT_CITIES:
                repo.add(city)


def _to_city(row: sqlite3.Row) -> City:
    return City.model_validate(dict(row))


class CityRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def list(self) -> list[City]:
        rows = self._conn.execute(
            "SELECT id, owm_id, name, country, lat, lon, created_at FROM cities ORDER BY id"
        ).fetchall()
        return [_to_city(row) for row in rows]

    def add(self, city: CityRef) -> City:
        try:
            with self._conn:
                row = self._conn.execute(
                    """
                    INSERT INTO cities (owm_id, name, country, lat, lon, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    RETURNING id, owm_id, name, country, lat, lon, created_at
                    """,
                    (city.owm_id, city.name, city.country, city.lat, city.lon, datetime.now(UTC).isoformat()),
                ).fetchone()
        except sqlite3.IntegrityError:
            raise CityAlreadySaved(f"{city.name}, {city.country} is already saved.") from None
        return _to_city(row)

    def delete(self, city_id: int) -> bool:
        with self._conn:
            cursor = self._conn.execute("DELETE FROM cities WHERE id = ?", (city_id,))
        return cursor.rowcount > 0
