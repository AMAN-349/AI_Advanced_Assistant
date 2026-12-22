#standard Library imports
import os

#third-party imports
from openai import OpenAI
from dotenv import load_dotenv

#local modules imports
from Utilities.utilities import log
from tools import TOOLS, run_tool_call

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY") #ollama not use it but we use openai style api
)

messages = []
messages.append({
    "role": "system",
    "content": ("You are a helpful humble assistant."
                "Answer general questions (progamming, science,advice) from your own knowledge."
                "Use a tool only when user asks for weather, like current weather in a city or time or their city"
                "Keeps answers under 100 words.")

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

        log(f"Step {step + 1}: model requested tool calls: {len(msg.tool_calls)}")

        messages.append(msg)

        for tool_call in msg.tool_calls:
            result = run_tool_call(tool_call)
            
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

    print("\nAssistant: " + (msg.content or ""))