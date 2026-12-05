import os
import gradio as gr
import requests
from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = (
    "Here is the workflow of an analyst working at an IT company in India. Diagnose and generate a plan to automate this work or a part of the work."
)


def respond(message, history):
    r = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {os.getenv('GROQ_API_KEY')}",
        },
        json={
            "model": "openai/gpt-oss-20b",
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": message},
            ],
        },
        timeout=30,
    )
    data = r.json()
    if "error" in data:
        return f"Groq API error: {data['error'].get('message', data['error'])}"
    return data["choices"][0]["message"]["content"]


gr.ChatInterface(fn=respond).launch()