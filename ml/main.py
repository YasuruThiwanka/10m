from fastapi import FastAPI, HTTPException
import httpx

app = FastAPI()

# Open-Meteo Marine Weather API endpoint
OPEN_METEO_API_URL = "https://marine-api.open-meteo.com/v1/marine"

@app.get("/fishing-safety")
async def get_fishing_safety(latitude: float, longitude: float):
    """
    Determines fishing safety based on wave height and sea surface temperature.
    """
    try:
        async with httpx.AsyncClient() as client:
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "hourly": "wave_height,sea_surface_temperature",
                "forecast_days": 1
            }
            response = await client.get(OPEN_METEO_API_URL, params=params)
            response.raise_for_status()  # Raise an exception for bad status codes
            data = response.json()

            # Get the latest hourly data
            # The API returns data for the next 24 hours, so we take the first entry.
            latest_wave_height = data['hourly']['wave_height'][0]
            latest_temp = data['hourly']['sea_surface_temperature'][0]

            # Simple safety logic (example)
            # Unsafe if wave height is more than 2 meters
            # Unsafe if temperature is below 10°C
            if latest_wave_height > 2.0 or latest_temp < 10.0:
                safety_status = "UNSAFE"
            else:
                safety_status = "SAFE"

            return {
                "latitude": latitude,
                "longitude": longitude,
                "safety_status": safety_status,
                "wave_height_meters": latest_wave_height,
                "sea_surface_temperature_celsius": latest_temp
            }

    except httpx.RequestError as exc:
        raise HTTPException(status_code=500, detail=f"Error contacting weather service: {exc}")
    except (KeyError, IndexError) as exc:
        raise HTTPException(status_code=500, detail=f"Error parsing weather data: {exc}")
