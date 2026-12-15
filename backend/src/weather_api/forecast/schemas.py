import datetime as dt

from pydantic import BaseModel, Field

from weather_api.weather.schemas import CityRef


class DailyForecast(BaseModel):
    """One local day of a Forecast, summarised from the provider's 3-hour slots, in metric units."""

    date: dt.date = Field(description="Calendar day in the City's own timezone.")
    temp_min: float = Field(description="Lowest 3-hourly temperature of the day.")
    temp_max: float = Field(description="Highest 3-hourly temperature of the day.")
    description: str = Field(description="Conditions of the slot closest to local noon.")
    icon: str
    precipitation_probability: float = Field(ge=0, le=1, description="Highest chance of precipitation of the day.")


class CityForecast(BaseModel):
    city: CityRef
    days: list[DailyForecast] = Field(
        description="Up to 5 consecutive local days starting today; today only covers its remaining hours."
    )
