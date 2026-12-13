import os
from pathlib import Path

import requests
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from supabase import create_client


from dotenv import load_dotenv

SHARED_ENV = Path(r"M:\Asus Laptop\Desktop\100x practice\.env")
load_dotenv(dotenv_path=SHARED_ENV, override=True)

SYSTEM_PROMPT = (
    "Here is the workflow of an analyst working at an IT company in India. "
    "Diagnose and generate a plan to automate this work or a part of the work."
)

supabase = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_KEY"])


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
    plan = diagnose(body.workflow)
    supabase.table("diagnoses").insert({"workflow_id": 1, "plan": plan, "tone": "plain"}).execute()
    return {"plan": plan}


@app.get("/api/workflows/{workflow_id}/diagnoses")
def list_diagnoses(workflow_id: int):
    return supabase.table("diagnoses").select("*") \
        .eq("workflow_id", workflow_id).order("created_at").execute().data


# Locally, serve the page from this same server so the page and the API share
# one origin, exactly like on Vercel. On Vercel, its CDN serves public/ itself.
# This mount comes last so the /api routes above are matched first.
PUBLIC = Path(__file__).resolve().parents[1] / "public"
if PUBLIC.is_dir():
    app.mount("/", StaticFiles(directory=PUBLIC, html=True), name="public")