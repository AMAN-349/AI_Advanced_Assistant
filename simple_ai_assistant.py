#standard Library imports
import os
from types import SimpleNamespace
import atexit

#third-party imports
from openai import OpenAI
from dotenv import load_dotenv

#local modules imports
import mcp_client as mcp
from Utilities.utilities import log
from tools import TOOLS as LOCAL_TOOLS, run_tool_call as run_local_tool
from memory import list_chats, load_chat, save_chat

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY") #ollama not use it but we use openai style api
)

#Connect to MCP server and make sure it is stopped when the program ends
mcp.start()
atexit.register(mcp.stop)
TOOLS = LOCAL_TOOLS + mcp.TOOLS

SYSTEM_MESSAGE = {
    "role": "system",
    "content": ("You are a helpful, humble assistant for Zorvex Technologies employees. "
                "Answer general questions (programming, science, advice) from your own knowledge. "
                "Use get_current_time, get_city_weather and get_user_city only for the current time, the weather, or the user's city. "
                "For ANY question about Zorvex policies, benefits, leave, medical cover, HR, hiring, tech processes, incident reports or travel expenses, "
                "you MUST first call search_knowledge_base. "
                "Answer company questions ONLY from the text that search_knowledge_base returns. Do not use outside knowledge for company facts. "
                "After the answer, cite the source like (leave_policy.txt #3). "
                "If the returned text does not contain the answer, say exactly: I could not find this in the knowledge base. "
                "Keep answers under 100 words.")
}

messages = [SYSTEM_MESSAGE]
chat_file_path = None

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
    calls = {}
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
                                    SimpleNamespace(id=None, function=SimpleNamespace(name="", arguments="")))
                if tc.id:
                    obj.id = tc.id

                if tc.function and tc.function.name:
                    obj.function.name += tc.function.name

                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments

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
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments
            }
        }
        payload.append(tool_call_dict)
    return payload

# The router which decides where the tool call should be executed (MCP server or local tools)
def run_tool(tool_call):
    if tool_call.function.name in mcp.NAMES:
        return mcp.run_tool(tool_call)
    else:
        return run_local_tool(tool_call)

#Print the saved chats as a numbered list
def show_chats(existing_chats):
    chat_number = 1
    for chat in existing_chats:
        title= chat["title"]
        count= chat["count"]
        updated = chat["updated"]
        print(f"{chat_number}. {title} ({count} messages, last updated: {updated})")
        chat_number += 1

#Before starting the chat loop, offer the user to resume the last chat if available
existing_chats = list_chats()
if existing_chats:
    last_chat = existing_chats[0]
    resume = input(f"Do you want to resume the last chat titled '{last_chat['title']}'? (y/n): ").strip().lower()
    if resume == "y":
        chat_data = load_chat(last_chat["path"])
        if chat_data is not None:
            messages = [SYSTEM_MESSAGE] + chat_data["messages"]
            chat_file_path = last_chat["path"]
            print(f"Resumed: {last_chat['title']} ({len(chat_data['messages'])} messages)")


while True:
    user_input = input("\nAman: ")

    if user_input.lower() in ["exit", "quit"]:
        break

    # now user can also give command like /new, /chats, /resume

    command = user_input.strip().lower()

    if command == "/new":
        messages=[SYSTEM_MESSAGE]
        chat_file_path = None
        print("Started a new chat. The old one is still saved")
        continue

    if command == "/chats":
        existing_chats = list_chats()
        if existing_chats:
            show_chats(existing_chats)
        else:
            print("No existing chats found.")
        continue

    if command == "/resume":
        existing_chats = list_chats()

        if not existing_chats:
            print("No existing chats found.")
            continue

        show_chats(existing_chats)
        choice = input("Enter the number of the chat to resume (Press enter to cancel): ").strip()

        if not choice:
            continue

        if not choice.isdigit() or not (1 <= int(choice) <= len(existing_chats)):
            print("Invalid choice.")
            continue

        picked_chat = existing_chats[int(choice) - 1]
        chat_data = load_chat(picked_chat["path"])
        if chat_data is None:
            print("That chat could not be loaded.")
            continue

        messages = [SYSTEM_MESSAGE] + chat_data["messages"]
        chat_file_path = picked_chat["path"]
        print(f"Resumed: {picked_chat['title']} ({len(chat_data['messages'])} messages)")
        continue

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
            result = run_tool(tool_call)
            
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
        chat_file_path = save_chat(chat_file_path, messages[1:])
        continue

    messages.append({
        "role": "assistant",
        "content": full_response
    })
    chat_file_path = save_chat(chat_file_path, messages[1:])