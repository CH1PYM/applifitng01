from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

from weather_api.weather.schemas import CityRef, Weather


class City(CityRef):
    id: int
    created_at: datetime


class CityWithWeather(City):
    weather: Weather | None = Field(description="Null when the weather provider could not answer for this City.")


class CityCreate(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
