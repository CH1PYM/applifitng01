# Weather Dashboard

A dashboard showing current weather for a set of saved cities, backed by a weather API that proxies an upstream weather provider.

## Language

**City**:
A place the dashboard tracks, verified against the weather provider when saved and identified by the provider's city id. A name the provider doesn't recognise is never a City.
_Avoid_: Location, place, search

**Weather**:
The current conditions for a City as reported by the weather provider, always in metric units.
_Avoid_: Forecast, report, data
