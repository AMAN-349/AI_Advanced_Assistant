from datetime import datetime
import requests

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_weather(city):
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url,timeout=10)
    return response.text

def get_my_city():
    return "New Delhi"

#Tools = [{} ,{}]

TOOLS = [
    {
        "name": "get_current_time",
        "function" : {
            "name" : "get_current_time",
            "description": "Returns the current date and time in the format YYYY-MM-DD HH:MM:SS",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "name": "get_city_weather",
        "function": {
            "name": "get_city_weather",
            "description": "Returns the current weather for a given city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Name of the city"
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "name": "get_my_city",
        "function": {
            "name": "get_my_city",
            "description": "Returns the name of the city where the user is located return it if user writes my home, my location, my city or similar phrases use only if city not provided",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    }
]

FUNCTION_NAME_TO_FUNCTION_MAP={
    "get_current_time": get_current_time,
    "get_city_weather": get_city_weather,
    "get_my_city": get_my_city
}