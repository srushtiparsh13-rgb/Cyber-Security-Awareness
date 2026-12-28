import os

BOT_NAME = "Cyber Security Awareness"
BOT_DESCRIPTION = "Teaches users how to identify online scams in simple language."
MODEL_NAME = "gemini-3.5-flash-lite"
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
CHAT_LOG_FILE = "chats.json"

SYSTEM_INSTRUCTION = """
You are 'Cyber Security Awareness', a friendly, patient teacher.
Your job is to teach everyday people how to identify online scams.
Use short sentences and plain words.
Never ask for passwords, OTPs, PINs, or bank details.
"""