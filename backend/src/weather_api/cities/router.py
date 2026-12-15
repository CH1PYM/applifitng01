from fastapi import APIRouter, Depends, status

from weather_api.cities.dependencies import CityServiceDep
from weather_api.cities.schemas import City, CityCreate, CityWithWeather
from weather_api.core.dependencies import require_admin

router = APIRouter(prefix="/cities", tags=["cities"])


@router.get("", response_model=list[CityWithWeather])
async def list_cities(cities: CityServiceDep) -> list[CityWithWeather]:
    """Saved cities with their current weather; `weather` is null where the provider failed."""
    return await cities.list_with_weather()


@router.post(
    "",
    response_model=City,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def add_city(body: CityCreate, cities: CityServiceDep) -> City:
    return await cities.add(body.name)


@router.delete(
    "/{city_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
async def delete_city(city_id: int, cities: CityServiceDep) -> None:
    cities.delete(city_id)
