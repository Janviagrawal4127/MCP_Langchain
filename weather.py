from mcp.server.fastmcp import FastMCP
import httpx

mcp = FastMCP("Weather_Server")

@mcp.tool()
async def get_weather(city: str) -> str:
    """Get the live weather forecast of a city using the free Open-Meteo API."""
    async with httpx.AsyncClient() as client:
        try:
            # Step 1: Geocode city name to latitude and longitude
            geocode_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=en&format=json"
            geo_res = await client.get(geocode_url)
            geo_res.raise_for_status()
            geo_data = geo_res.json()
            
            results = geo_data.get("results")
            if not results:
                return f"Could not find coordinates or weather details for city: '{city}'"
            
            loc = results[0]
            lat = loc["latitude"]
            lon = loc["longitude"]
            city_name = loc.get("name", city)
            country = loc.get("country", "")
            
            # Step 2: Fetch current weather forecast
            forecast_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m&timezone=auto"
            forecast_res = await client.get(forecast_url)
            forecast_res.raise_for_status()
            forecast_data = forecast_res.json()
            
            current = forecast_data.get("current", {})
            temp = current.get("temperature_2m")
            humidity = current.get("relative_humidity_2m")
            wind = current.get("wind_speed_10m")
            units = forecast_data.get("current_units", {})
            
            weather_desc = (
                f"Weather in {city_name}, {country}: "
                f"Temperature is {temp}{units.get('temperature_2m', '°C')}, "
                f"Humidity is {humidity}{units.get('relative_humidity_2m', '%')}, "
                f"Wind speed is {wind}{units.get('wind_speed_10m', 'km/h')}."
            )
            return weather_desc
            
        except httpx.HTTPError as e:
            return f"Error connecting to weather service: {str(e)}"
        except Exception as e:
            return f"An unexpected error occurred while fetching weather: {str(e)}"

if __name__ == "__main__":
    mcp.run(transport="sse")