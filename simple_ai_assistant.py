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

while True:
    user_input = input("\nAman: ")

    if user_input.lower() in ["exit", "quit"]:
        break
    
    messages.append({
        "role": "user",
        "content": user_input
    })

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=messages,
        tools=TOOLS
    )

    msg = response.choices[0].message
    if msg.tool_calls:
        messages.append(msg)

        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments or "{}")
            function = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
            result = function(**func_args)
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })

        #2nd call to llm
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=messages,
        )
        msg = response.choices[0].message

    messages.append({
        "role": "assistant",
        "content": msg.content
    })

    print("\nAssistant: " + msg.content)