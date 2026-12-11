
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import os
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from langchain_tavily import TavilySearch
from backend.supabase_client import supabase

load_dotenv()

mcp = FastMCP("Data Server")


tavily = TavilySearch(
    max_results=5,
    topic="general"
)


@mcp.tool()
def tavily_search(query: str) -> dict:
    """Search the web and return relevant results."""
    return tavily.invoke({"query": query})



@mcp.tool()
def get_students() -> list:
    """Retrieve student information from Supabase."""
    response = supabase.table("students").select(
        "id, student_name, student_course, trainer_name"
    ).execute()

    return response.data



@mcp.tool()
def get_trainers() -> list:
    """Retrieve trainer profiles from Supabase."""
    response = supabase.table("trainer_profiles").select(
        "user_id, specialization, experience"
    ).execute()

    return response.data


if __name__ == "__main__":
    mcp.run()
