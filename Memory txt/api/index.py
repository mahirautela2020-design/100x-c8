import os
import requests
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel

from dotenv import load_dotenv

SHARED_ENV = Path(r"M:\Asus Laptop\Desktop\100x practice\.env")
load_dotenv(dotenv_path=SHARED_ENV, override=True)

SYSTEM_PROMPT = (
    "Here is the workflow of an analyst working at an IT company in India. "
    "Diagnose and generate a plan to automate this work or a part of the work."
)


def diagnose(workflow: str) -> str:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return "Configuration error: GROQ_API_KEY is not set."

    r = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        json={
            "model": "openai/gpt-oss-20b",
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": workflow},
            ],
        },
        timeout=30,
    )
    data = r.json()
    if "error" in data:
        return f"Groq API error: {data['error'].get('message', data['error'])}"
    return data["choices"][0]["message"]["content"]


app = FastAPI()


class WorkflowInput(BaseModel):
    workflow: str

@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/diagnose")
def diagnose_endpoint(body: WorkflowInput):
    memory = open("memory.txt").read()
    plan = diagnose(body.workflow)
    line = f"{datetime.now()} | {body.workflow} | {plan}".replace("\n", " ")
    open("memory.txt", "w").write(memory + line + "\n")
    return {"plan": plan}


if __name__ == "__main__":
    print(diagnose(input("Enter workflow: ")))