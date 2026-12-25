import asyncio
from fastmcp import Client
from pathlib import Path

# SERVER_FILE = "mcp_servers/weatherServer.py"
# SAMPLE_INPUTS = {"get_city_weather": {"city": "New Delhi"}}

SERVER_FILE = "mcp_servers/knowledgeBase/knowledgeBaseServer.py"
SAMPLE_INPUTS = {"search_knowledge_base": {"query": "How many days for Maternity leaves in our organization ?"}}

def result_to_text(result):
    parts = []
    for item in result.content:
        if(item.type == "text"):
            parts.append(item.text)
    return "\n".join(parts).strip()

# - We provide the Python server file path.
# - FastMCP launches the server process automatically.

async def main():
    async with Client(Path(SERVER_FILE)) as c:
        tools = await c.list_tools()
        print(f"{SERVER_FILE} has {len(tools)} tools.")

        for tool in tools:
            print("Tool: ", tool.name)
            print("Description: ", tool.description)
            print("Inputs: ", tool.input_schema)

            result = await c.call_tool(tool.name,SAMPLE_INPUTS.get(tool.name, {}))
            print("Result: ", result_to_text(result))
            print()

asyncio.run(main())