from fastmcp import FastMCP #fastMCP is class under this package
import requests

mcp = FastMCP("Weather Server")

@mcp.tool()
def get_city_weather(city):
    """Returns the current weather for a given city."""
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url,timeout=10)
    response.raise_for_status()
    return response.text

mcp.run(show_banner=False)