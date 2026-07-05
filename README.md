🛡️ FactGuard AI — Fake News & Misinformation Detector

AI-powered multi-agent system that fact-checks news articles and WhatsApp forwards in real-time. Built for South Asia's misinformation crisis.

🌍 The Problem
WhatsApp forwards and social media misinformation are a public health and safety crisis across South Asia. From fake government announcements to fabricated health alerts, millions of people make real-world decisions based on unverified information. Manual fact-checking is slow, inaccessible, and doesn't scale.
FactGuard AI solves this in under 30 seconds.
🤖 3-Agent Architecture
FactGuard AI uses a multi-agent pipeline where three specialized AI agents collaborate:
User Input → [Claim Extractor] → [Web Searcher] → [Verdict Writer] → Result
Agent 1 — Claim Extractor: Reads raw input and extracts up to 5 key factual claims that can be independently verified.
Agent 2 — Web Searcher (MCP Tool): For each claim, searches the web using Tavily MCP targeting Reuters, BBC, Dawn, AP News, and Al Jazeera.
Agent 3 — Verdict Writer: Cross-references evidence and produces a credibility score (0-100), verdict (REAL/FAKE/MISLEADING/UNVERIFIED), summary, red flags, and sources.
🔐 Security Features

Input sanitization — validates length and format
Prompt injection defense — detects and blocks injection patterns
API key protection — all secrets in .env, never in code

🚀 Tech Stack

LLM: Groq — LLaMA 3.3 70B Versatile
Web Search MCP: Tavily API
Backend: FastAPI (Python)
Frontend: HTML + Tailwind CSS + Vanilla JS
IDE: Google Antigravity

📦 Setup Instructions
Prerequisites: Python 3.11+, Groq API key (console.groq.com), Tavily API key (tavily.com)
bashgit clone https://github.com/Zafeer-Zia/Fake-News-Verifier.git
cd Fake-News-Verifier
pip install google-adk tavily-python python-dotenv fastapi uvicorn groq
Create a .env file:
GROQ_API_KEY=your_groq_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
Run:
bashpython app.py
Open browser at http://localhost:8000
🎯 Course Concepts Demonstrated

✅ Multi-agent system — 3 specialized agents in pipeline
✅ MCP Server — Tavily web search + news search tools
✅ Security features — input sanitization + prompt injection defense
✅ Deployability — FastAPI deployable to any cloud platform
✅ Agent skills — custom tool calling via Tavily MCP

📊 Example Output
Input: "Pakistan has launched a nuclear missile test in the Arabian Sea this week"
Output:

CREDIBILITY SCORE: 20
VERDICT: FAKE
SUMMARY: No credible sources confirm this claim
RED FLAGS: Unverified military claim, no official statement
SOURCES: Dawn.com, Reuters, AP News
