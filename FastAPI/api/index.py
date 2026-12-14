import importlib.util
import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

SHARED_ENV = Path(r"M:\Asus Laptop\Desktop\100x practice\.env")
if SHARED_ENV.exists():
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


HTML_PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Workflow Automation Diagnostic</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 760px; margin: 40px auto; padding: 0 16px; background: #0f172a; color: #f8fafc; }
    h1 { font-size: 1.5rem; margin-bottom: 8px; }
    p { color: #94a3b8; margin-top: 0; }
    textarea { width: 100%; min-height: 140px; padding: 12px; border-radius: 8px; border: 1px solid #334155; background: #1e293b; color: #f8fafc; font-size: 1rem; box-sizing: border-box; }
    button { margin-top: 12px; padding: 10px 18px; border: none; border-radius: 8px; background: #3b82f6; color: white; font-size: 1rem; font-weight: 600; cursor: pointer; }
    button:disabled { opacity: 0.6; cursor: not-allowed; }
    pre { white-space: pre-wrap; background: #1e293b; border: 1px solid #334155; padding: 16px; border-radius: 8px; margin-top: 20px; line-height: 1.5; }
  </style>
</head>
<body>
  <h1>Workflow Automation Diagnostic</h1>
  <p>Describe an analyst workflow to diagnose bottlenecks and generate an automation plan.</p>
  <textarea id="workflow" placeholder="Example: Every morning I download 4 CSV reports from Jira, merge them in Excel, remove duplicates, and email a summary..."></textarea>
  <button id="submit" onclick="runDiagnose()">Generate Automation Plan</button>
  <pre id="output" hidden></pre>
  <script>
    async function runDiagnose() {
      const workflow = document.getElementById("workflow").value.trim();
      const btn = document.getElementById("submit");
      const out = document.getElementById("output");
      if (!workflow) return;
      btn.disabled = true;
      btn.textContent = "Generating...";
      out.hidden = false;
      out.textContent = "Analyzing workflow...";
      try {
        const res = await fetch("/diagnose", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ workflow })
        });
        const data = await res.json();
        out.textContent = data.plan || JSON.stringify(data, null, 2);
      } catch (err) {
        out.textContent = "Request failed: " + err.message;
      } finally {
        btn.disabled = false;
        btn.textContent = "Generate Automation Plan";
      }
    }
  </script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def home():
    return HTML_PAGE


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/diagnose")
def diagnose_endpoint(body: WorkflowInput):
    return {"plan": diagnose(body.workflow)}


# Mount Gradio automatically only in environments where gradio is installed (local dev)
try:
    import gradio as gr

    for candidate in [
        Path(__file__).resolve().parent / "Gradio client" / "app.py",
        Path(__file__).resolve().parent.parent / "Gradio client" / "app.py",
        Path(__file__).resolve().parents[2] / "Gradio client" / "app.py",
        Path(r"M:\Asus Laptop\Desktop\100x practice\Gradio client\app.py"),
    ]:
        if candidate.exists():
            spec = importlib.util.spec_from_file_location("gradio_ui_app", candidate)
            if spec and spec.loader:
                gradio_ui_module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(gradio_ui_module)
                app = gr.mount_gradio_app(app, gradio_ui_module.demo, path="/gradio")
            break
except ImportError:
    pass