import requests

def get_weather(city, api_key):
    r = requests.get(
        "https://api.openweathermap.org/data/2.5/weather",
        params={
            "q": city,
            "appid": api_key,
            "units": "metric"
        }
    )
    return r.json()
