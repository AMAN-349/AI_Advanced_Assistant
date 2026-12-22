#standard Library imports
import os
from types import SimpleNamespace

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
                "Keeps answers under 100 words. not tell the word counts in last of the response.")

})

MAX_STEPS = 5

calls = {}

def stream_chat(history):
    stream = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=history,
        tools=TOOLS,
        stream=True
    )
    full_response = ""
    tool_calls = {}
    label_printed=False

    #Streaming starts here
    try:
        for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            if delta.content:
                if not label_printed:
                    print("Assistant: ", end="", flush=True)
                    label_printed = True
                print(delta.content, end="",flush=True)
                full_response += delta.content

            for tc in (delta.tool_calls or []):
                obj = calls.setdefault(tc.index,
                                    SimpleNamespace(id=tc.id, name=tc.name, arguments=tc.arguments))
                if tc.id:
                    obj.id = tc.id

                if tc.function and tc.function.name:
                    obj.name += tc.function.name

                if tc.function and tc.function.arguments:
                    obj.arguments += tc.function.arguments

    except KeyboardInterrupt:
        print("\nStreaming interrupted by user.")
        calls={}

    if label_printed:
        print()

    calls_list=[]
    for key in sorted(calls.keys()):
        calls_list.append(calls[key])

    return full_response, calls_list

def build_tool_calls_payload(tool_calls):
    """
    Converts our collected tool calls to dictionary format that the API expects inside as assistant message.
    """

    payload = []
    for tool_call in tool_calls:
        tool_call_dict={
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": tool_call.name,
                "arguments": tool_call.arguments
            }
        }
        payload.append(tool_call_dict)
    return payload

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
        full_response, tool_calls = stream_chat(messages)

        if not tool_calls:
            break

        log(f"Step {step + 1}: model requested tool calls: {len(tool_calls)}")

        messages.append({
            "role": "assistant",
            "content": full_response,
            "tool_calls": build_tool_calls_payload(tool_calls)
        })

        for tool_call in tool_calls:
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