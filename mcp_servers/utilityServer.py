from datetime import datetime
from fastmcp import FastMCP #fastMCP is class under this package

mcp = FastMCP("Utility Server")

@mcp.tool()
def current_time():
    """Returns the current date and time as a formatted string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@mcp.tool()
def get_user_city():
    """Returns the name of the city where the user is located return it if user writes my home, my location, my city or similar phrases use only if city not provided."""
    return "New Delhi"

mcp.run(show_banner=False)