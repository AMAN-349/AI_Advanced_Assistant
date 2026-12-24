import os
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

CHAT_FOLDER = os.getenv("CHAT_FOLDER")

# Save a chat. path=None means a brand new chat so we create a new file
# Returns the path of the chat file
def save_chat(path, messages):
    os.makedirs(CHAT_FOLDER, exist_ok=True)

    if path is None:
        path = os.path.join(CHAT_FOLDER, f"{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.json")
    
    data = {
        "title": messages[0]["content"][:40],
        "updated": datetime.now().strftime('%Y-%m-%d %H-%M-%S'),
        "messages": messages
    }

    tmp_path=path+".tmp"
    with open(tmp_path, "w") as f:
        json.dump(data, f)
    os.replace(tmp_path, path)
    return path

#Load one chat. Returns None if unreadable
def load_chat(path):
    try:
        with open(path, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {path}: {e}")
        return None

#List saved chats, most recently used first
def list_chats():
    if not os.path.exists(CHAT_FOLDER):
        return []

    chats = []
    for chat_file_name in os.listdir(CHAT_FOLDER):
        if not chat_file_name.endswith(".json"):
            continue

        path = os.path.join(CHAT_FOLDER, chat_file_name)
        data = load_chat(path)

        if data is None:
            print(f"Skipped unreadable chat file: {chat_file_name}")
            continue

        chats.append(
            {
                "path": path,
                "title": data.get("title", "Untitled"),
                "updated": data.get("updated", None),
                "count": len(data["messages"])
            }
        )

        chats.sort(key=lambda x: x["updated"] or "", reverse=True)
    return chats