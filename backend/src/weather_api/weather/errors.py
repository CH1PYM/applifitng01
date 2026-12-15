from weather_api.core.errors import DomainError


class CityNotRecognised(DomainError):
    status_code = 404
    type = "city-not-recognised"
    title = "City not recognised by the weather provider"


class WeatherProviderUnavailable(DomainError):
    status_code = 502
    type = "weather-provider-unavailable"
    title = "Weather provider unavailable"
