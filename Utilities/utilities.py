import os

START_SEQUENCE = "\033[90m"
END_SEQUENCE = "\033[0m"

def log(message):
    
    if(os.getenv("DEBUG")):
        print(f"{START_SEQUENCE}{message}{END_SEQUENCE}")
