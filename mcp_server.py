# MCP Server - provides web search tool for the agents
import os
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

# Initialize Tavily client for web search
tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def search_web(query: str) -> dict:
    """
    Search the web for information about a claim.
    Uses Tavily API to find relevant sources.
    """
    try:
        results = tavily_client.search(
            query=query,
            search_depth="advanced",
            max_results=5
        )
        return {
            "success": True,
            "results": results.get("results", []),
            "query": query
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "query": query
        }

def search_news(query: str) -> dict:
    """
    Search specifically for news articles about a claim.
    """
    try:
        results = tavily_client.search(
            query=f"news {query}",
            search_depth="advanced",
            max_results=5,
            include_domains=["reuters.com", "bbc.com", "apnews.com", 
                           "aljazeera.com", "dawn.com", "geo.tv"]
    )
        return {
            "success": True,
            "results": results.get("results", []),
            "query": query
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "query": query
        }