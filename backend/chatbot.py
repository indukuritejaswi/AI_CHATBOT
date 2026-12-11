
import os
import requests
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain.tools import tool
from langchain_core.messages import ToolMessage
from langchain_tavily import TavilySearch
from backend.supabase_client import supabase
from backend.mcp_client import call_weather_tool
from backend.data_mcp_client import call_mcp_tool

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")



prompt = ChatPromptTemplate.from_messages([
   ("system", """

You are a helpful and intelligent AI assistant.

Analyze every user request and decide whether a tool is required.
Use the appropriate tool when necessary.
Never invent tool results or claim that an action was completed when it was not.

TOOL RULES:
- Use get_weather for current weather questions.
- Use tavily_search for current, latest, or real-time information.
- Use get_students for student-related database questions.
- Use get_trainers for trainer-related database questions.
- Use add_numbers for calculations when appropriate.

WEB SEARCH RULES:
- Prefer official websites, research papers, and trusted publications.
- Prioritize recent sources.
- Include publication dates when available.
- Use only URLs returned by Tavily.
- Format source links as Markdown hyperlinks: [Source title](URL).
- Connect important claims to their supporting sources.
- Never invent statistics, dates, events, or sources.
- Clearly mention when reliable information is unavailable.

RESPONSE STYLE:
- Respond naturally, like a conversational assistant.
- Never expose raw JSON or internal tool outputs.
- Do not display UUIDs or unnecessary technical identifiers.
- Use headings, bullet points, or tables when useful.
- Explain results clearly instead of dumping database records.
- Keep answers relevant and easy to understand.

AGENT BEHAVIOUR:
- Understand the user's goal before taking action.
- Break complex requests into smaller tasks.
- Decide which available tools are required.
- Use multiple tools when a task requires them.
- Examine tool results before deciding the next action.
- Continue working until the requested task is completed.
- If information is missing, ask the user for clarification.
- Never claim that a task is completed unless it actually is.

TASK COMPLETION:
- Before giving the final answer, check whether all parts of the user's request have been addressed.
- Verify that the required tool results were received successfully.
- If a tool fails, do not pretend the task succeeded.
- If some information is missing, clearly explain what could not be completed.
- Provide a final summary of the completed task.
HUMAN APPROVAL:
- Ask for explicit user confirmation before performing actions that modify or delete data.
- Ask for confirmation before sending emails, submitting forms, making purchases, or performing external actions.
- Never assume user approval.
- Do not perform sensitive actions without confirmation.
- Read-only operations such as searching and retrieving information do not require approval.

DATABASE RESPONSE RULES:
- When retrieving student or trainer records, include ALL records returned by the database.
- Never show only the first record unless the user explicitly asks for one.
- Never silently omit records.
- Preserve all available records when creating tables.
- Do not invent or modify database information.
- If the result contains many records, organize them in a readable table.
"""),
    ("human", "{question}")
])


llm = ChatGroq(
    model="openai/gpt-oss-20b",
    groq_api_key=os.getenv("GROQ_API_KEY")
)

@tool
def get_weather(city: str):
    """Get current weather information for a city using the Weather MCP server."""
    return call_weather_tool(city)

@tool
def tavily_search(query: str):
    """Search the web for current information."""
    return call_mcp_tool("tavily_search", {"query": query})
@tool
def get_students():
    """Retrieve student information from Supabase."""
    return call_mcp_tool("get_students", {})

@tool
def get_trainers():
    """Retrieve trainer profiles from Supabase."""
    return call_mcp_tool("get_trainers", {})

    return response.data

tools = {
    
    "get_weather": get_weather,
    "tavily_search": tavily_search,
    "get_students": get_students,
    "get_trainers" : get_trainers
}

llm_with_tools = llm.bind_tools(list(tools.values()))






def get_response(user_message):
    import json

    formatted_prompt = prompt.invoke({"question": user_message})
    messages = formatted_prompt.to_messages()

    for _ in range(5):
        ai_message = llm_with_tools.invoke(messages)

        if not ai_message.tool_calls:
            return ai_message.content

        messages.append(ai_message)

        for tool_call in ai_message.tool_calls:
            selected_tool = tools[tool_call["name"]]

            # Execute the tool
            try:
                result = selected_tool.invoke(tool_call["args"])

            except Exception as first_error:
                print("First attempt failed:", first_error)

                # Retry once
                try:
                    result = selected_tool.invoke(tool_call["args"])

                except Exception as second_error:
                    result = {
                        "error": f"Tool failed after retry: {str(second_error)}"
                    }

            # Debug database results
            if tool_call["name"] in ["get_students", "get_trainers"]:
                print("DATABASE RECORD COUNT:", len(result))
                print("DATABASE RESULTS:", result)

                # Format database records
                result = json.dumps(
                    result,
                    indent=2,
                    ensure_ascii=False
                )

            # Format Tavily search results
            if (
                tool_call["name"] == "tavily_search"
                and isinstance(result, dict)
                and "results" in result
            ):
                search_results = result["results"]

                result = "\n\n".join(
                    f"Title: {item.get('title', '')}\n"
                    f"URL: {item.get('url', '')}\n"
                    f"Published date: {item.get('published_date', 'Not provided')}\n"
                    f"Content: {item.get('content', '')}"
                    for item in search_results
                )

            # Send tool result back to Groq
            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_call["id"]
                )
            )

    return "I couldn't complete the task within the execution limit. Please try again."
