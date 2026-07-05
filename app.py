from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from agent import run_detector, fetch_url_text
import re

app = FastAPI(title="FactGuard AI")

class TextInput(BaseModel):
    text: str

class URLInput(BaseModel):
    url: str

def parse_verdict(raw: str) -> dict:
    score = 50
    verdict = "UNVERIFIED"
    summary = raw
    red_flags = "None"
    sources = []

    score_match = re.search(r'CREDIBILITY_SCORE:\s*(\d+)', raw)
    if score_match:
        score = int(score_match.group(1))

    verdict_match = re.search(r'VERDICT:\s*(REAL|FAKE|MISLEADING|UNVERIFIED)', raw)
    if verdict_match:
        verdict = verdict_match.group(1)

    summary_match = re.search(r'SUMMARY:\s*(.+?)(?=RED_FLAGS:|SOURCES:|$)', raw, re.DOTALL)
    if summary_match:
        summary = summary_match.group(1).strip()

    flags_match = re.search(r'RED_FLAGS:\s*(.+?)(?=SOURCES:|$)', raw, re.DOTALL)
    if flags_match:
        red_flags = flags_match.group(1).strip()

    sources_match = re.search(r'SOURCES:\s*(.+?)$', raw, re.DOTALL)
    if sources_match:
        sources_text = sources_match.group(1).strip()
        sources = [s.strip().lstrip('-').strip() for s in sources_text.split('\n') if s.strip()]

    return {
        "score": score,
        "verdict": verdict,
        "summary": summary,
        "red_flags": red_flags,
        "sources": sources
    }

HTML = open("index.html", encoding="utf-8").read()

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML

@app.post("/check")
def check_news(input: TextInput):
    result = run_detector(input.text)
    if "error" in result:
        return result
    parsed = parse_verdict(result["verdict"])
    parsed["claims"] = result.get("claims", [])
    return parsed

@app.post("/scrape")
def scrape_url(input: URLInput):
    text = fetch_url_text(input.url)
    if not text:
        return {"error": "Could not fetch URL"}
    return {"text": text[:2000]}