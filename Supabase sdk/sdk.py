import os

from supabase import create_client

from pathlib import Path
from dotenv import load_dotenv

SHARED_ENV = Path(r"M:\Asus Laptop\Desktop\100x practice\.env")
load_dotenv(dotenv_path=SHARED_ENV, override=True)

supabase = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_KEY"])

print(supabase.table("diagnoses").insert({"workflow_id": 1, "plan": "Batch your edits.", "tone": "plain"}).execute().data)
print(supabase.table("diagnoses").select("*").eq("workflow_id", 1).order("created_at").execute().data)