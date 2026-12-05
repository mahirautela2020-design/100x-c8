import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv(override=True)
key = os.getenv("GROQ_API_KEY")
print("Length:", len(key) if key else 0, "Starts with gsk_:", bool(key and key.startswith("gsk_")))

client = Groq(api_key=key)
print("Client initialized successfully")