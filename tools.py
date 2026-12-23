from datetime import datetime
import requests
import json
from Utilities.utilities import log
from rag import search

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_weather(city):
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url,timeout=10)
    response.raise_for_status()
    return response.text

def get_my_city():
    return "New Delhi"

def search_knowledge_base(query):
    results = search(query,2)
    log(f" Search results for query: '{query}'")
    for r in results:
        log(f" Source: {r['source']} | Score: {r['score']:.2f} | ChunkId: {r['chunk_id']}")

    blocks = []
    for r in results:
        source_file_name = r["source"]
        chunk_id = r["chunk_id"]
        chunk_text = r["text"]

        header=f"[{source_file_name} #{chunk_id}]"
        block=f"{header}\n{chunk_text}"
        blocks.append(block)

    return "\n\n".join(blocks)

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
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description" : "Searches the Zorvex Technologies company knowledge base: leave, medical, HR, hiring, tech, incident "
                            "reports and travel expense policies. Use it for any question about company policies or documents. "
                            "Returns the most relevant passages with their source.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The user's question, rewritten as a short, self-contained search query.",
                    }
                },
                "required": ["query"],
            },
        },
    },
]

FUNCTION_NAME_TO_FUNCTION_MAP={
    "get_current_time": get_current_time,
    "get_city_weather": get_city_weather,
    "get_my_city": get_my_city,
    "search_knowledge_base": search_knowledge_base
}