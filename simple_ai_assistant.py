from openai import OpenAI
from dotenv import load_dotenv
import json
from tools import TOOLS, FUNCTION_NAME_TO_FUNCTION_MAP
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY") #ollama not use it but we use openai style api
)

messages = []
messages.append({
    "role": "system",
    "content": "Act as a humble assistant"
})

MAX_STEPS = 5

while True:
    user_input = input("\nAman: ")

    if user_input.lower() in ["exit", "quit"]:
        break
    
    messages.append({
        "role": "user",
        "content": user_input
    })

    #chained tool calling
    for step in range(MAX_STEPS):
        response = client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=messages,
                tools=TOOLS
            )
        
        msg = response.choices[0].message

        if not msg.tool_calls:
            break

        messages.append(msg)

        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name

            try:
                func_args = json.loads(tool_call.function.arguments or "{}")
                function = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
                result = function(**func_args)

            except Exception as e:
                func_args = {}
                result = f"Error while calling function {func_name}: {str(e)}"

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })

    else:
        fallback_msg = {
            "role": "assistant",
            "content": "I couldn't complete the task within the maximum allowed steps."
        }
        messages.append(fallback_msg)
        print("\nAssistant: " + fallback_msg["content"])
        continue

    messages.append({
        "role": "assistant",
        "content": msg.content
    })

    print("\nAssistant: " + msg.content)