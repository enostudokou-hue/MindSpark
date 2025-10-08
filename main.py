import os
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import google.generativeai as genai

# --- config ---
load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")
REQ_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash-latest")  # ▼ preferred
if not API_KEY:
    raise RuntimeError("Set GOOGLE_API_KEY in .env (same folder as main.py)")
genai.configure(api_key=API_KEY)

app = FastAPI(title="MindSpark API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=False,
    allow_methods=["GET", "POST"], allow_headers=["*"]
)

class IdeaRequest(BaseModel):
    topic: Optional[str] = None
    audience: Optional[str] = None
    n: int = 1
    style: Optional[str] = "concise, original, practical"

class IdeasResponse(BaseModel):
    count: int
    ideas: List[str]

SYSTEM_PROMPT = (
    "You are MindSpark, a creative, ethical ideas assistant. "
    "Generate unique, practical ideas suitable for public audiences. "
    "Avoid unsafe or adult content. Return only the ideas, one per line."
)

# ▼ NEW: pick a model that actually supports generateContent for your key
PREFS = [
    REQ_MODEL,
    "gemini-1.5-flash-latest",
    "gemini-1.5-flash-8b",
    "gemini-1.5-pro-latest",
    "gemini-1.5-pro",
]

def resolve_model_name() -> str:
    try:
        models = list(genai.list_models())
    except Exception as e:
        raise HTTPException(502, f"Could not list models: {e!s}")

    # Build lookup of both short ("gemini-...") and full ("models/gemini-...") names
    supported = {}
    for m in models:
        if "generateContent" in getattr(m, "supported_generation_methods", []):
            supported[m.name] = m
            supported[m.name.split("/")[-1]] = m

    for pref in [p for p in PREFS if p]:
        if pref in supported:
            return supported[pref].name.split("/")[-1]

    if supported:
        # fallback to any supported model
        return next(iter(supported)).split("/")[-1]

    raise HTTPException(502, "No Gemini model with generateContent is available for this API key.")

def generate_ideas(topic: Optional[str], audience: Optional[str], n: int, style: Optional[str]) -> List[str]:
    prompt = "\n".join([
        f"Style: {style or 'concise, original, practical'}",
        f"Audience: {audience or 'general'}",
        f"Topic: {topic or 'general creativity and civic-impact tech'}",
        f"Count: {n}",
        "Return each idea on its own line."
    ])

    model_name = resolve_model_name()  # ▼ use the resolved model
    try:
        model = genai.GenerativeModel(model_name, system_instruction=SYSTEM_PROMPT)
        out = model.generate_content(prompt)
    except Exception as e:
        raise HTTPException(502, f"Gemini call failed: {e!s}")

    if not out or not getattr(out, "text", "").strip():
        raise HTTPException(502, "No text returned by Gemini")

    lines = [ln.strip("•- ").strip() for ln in out.text.splitlines() if ln.strip()]
    return lines[:n] if n > 0 else lines

@app.get("/", include_in_schema=False)
def root():
    return {"ok": True, "message": "MindSpark API — use /health, /ideas or /docs"}

@app.get("/health")
def health():
    # show which model we’ll use after resolution
    try:
        resolved = resolve_model_name()
    except Exception as _:
        resolved = None
    return {"ok": True, "requested_model": REQ_MODEL, "resolved_model": resolved}

@app.get("/ideas", response_model=IdeasResponse)
def get_ideas(
    topic: Optional[str] = Query(None),
    audience: Optional[str] = Query(None),
    n: int = Query(1, ge=1, le=20),
    style: Optional[str] = Query("concise, original, practical")
):
    ideas = generate_ideas(topic, audience, n, style)
    return {"count": len(ideas), "ideas": ideas}

@app.post("/ideas", response_model=IdeasResponse)
def post_ideas(req: IdeaRequest):
    ideas = generate_ideas(req.topic, req.audience, req.n, req.style)
    return {"count": len(ideas), "ideas": ideas}

