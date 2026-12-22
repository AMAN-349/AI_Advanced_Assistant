from datetime import datetime
import requests
import json
from Utilities.utilities import log

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_weather(city):
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url,timeout=10)
    response.raise_for_status()
    return response.text

def get_my_city():
    return "New Delhi"

def run_tool_call(tool_call):
    func_name = tool_call.function.name
    func_args = {}
    
    try:
        func_args = json.loads(tool_call.function.arguments or "{}")
        log(f" Calling function {func_name} with arguments: {func_args}")
        function = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
        result = function(**func_args)

    except Exception as e:
        func_args = {}
        result = f"Error while calling function {func_name}: {str(e)}"

    log(f" Function {func_name} returned: {result}")
    return result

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