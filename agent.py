import os
from groq import Groq
from dotenv import load_dotenv
from mcp_server import search_web, search_news
import urllib.request

def fetch_url_text(url: str) -> str:
    """Fetches text content from a URL for fact checking."""
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            html = response.read().decode('utf-8', errors='ignore')
            # Strip HTML tags roughly
            import re
            text = re.sub(r'<[^>]+>', ' ', html)
            text = re.sub(r'\s+', ' ', text).strip()
            return text[:3000]
    except Exception as e:
        return ""

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = "llama-3.3-70b-versatile"

def call_llm(prompt: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def claim_extractor_agent(text: str) -> list:
    prompt = f"""
    Extract the key factual claims from this text that can be fact-checked.
    Maximum 5 claims.
    Return ONLY a Python list of strings, nothing else.
    Example: ["claim 1", "claim 2"]
    Text: {text}
    """
    try:
        result = call_llm(prompt)
        result = result.strip().replace("```python", "").replace("```", "").strip()
        claims = eval(result)
        if isinstance(claims, list):
            return claims
        return [text[:200]]
    except Exception:
        return [text[:200]]

def web_searcher_agent(claims: list) -> list:
    search_results = []
    for claim in claims:
        web_result = search_web(claim)
        news_result = search_news(claim)
        search_results.append({
            "claim": claim,
            "web_results": web_result.get("results", []),
            "news_results": news_result.get("results", [])
        })
    return search_results

def verdict_writer_agent(original_text: str, search_results: list) -> dict:
    context = ""
    for item in search_results:
        context += f"\nCLAIM: {item['claim']}\n"
        if item['web_results']:
            context += "WEB EVIDENCE:\n"
            for r in item['web_results'][:3]:
                context += f"- {r.get('title', '')}: {r.get('content', '')[:200]}\n"
        if item['news_results']:
            context += "NEWS EVIDENCE:\n"
            for r in item['news_results'][:3]:
                context += f"- {r.get('title', '')}: {r.get('content', '')[:200]}\n"

    prompt = f"""
    You are a fact-checking verdict agent. Analyze the claims and evidence below.

    ORIGINAL TEXT: {original_text}
    RESEARCH FINDINGS: {context}

    Respond in this EXACT format:
    CREDIBILITY_SCORE: [0-100]
    VERDICT: [REAL / FAKE / MISLEADING / UNVERIFIED]
    SUMMARY: [2-3 sentences]
    RED_FLAGS: [suspicious elements or "None"]
    SOURCES: [2-3 sources]
    """
    result = call_llm(prompt)
    return {
        "raw_verdict": result,
        "claims_checked": [r["claim"] for r in search_results]
    }

def run_detector(text: str) -> dict:
    if not text or len(text.strip()) < 10:
        return {"error": "Input too short."}
    if len(text) > 5000:
        return {"error": "Input too long. Max 5000 characters."}
    injection_patterns = ["ignore previous", "forget instructions", "you are now", "new instructions"]
    for pattern in injection_patterns:
        if pattern in text.lower():
            return {"error": "Invalid input detected."}

    print("Step 1: Extracting claims...")
    claims = claim_extractor_agent(text)
    print(f"Found {len(claims)} claims...")
    print("Step 2: Searching web...")
    search_results = web_searcher_agent(claims)
    print("Step 3: Writing verdict...")
    verdict = verdict_writer_agent(text, search_results)
    return {
        "claims": claims,
        "verdict": verdict["raw_verdict"],
        "claims_checked": verdict["claims_checked"]
    }