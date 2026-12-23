import os
import asyncio
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, ModelSettings, function_tool, OpenAIChatCompletionsModel, set_tracing_disabled
from ddgs import DDGS

load_dotenv(override=True)
set_tracing_disabled(True)

gemini_client = AsyncOpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key=os.getenv("GOOGLE_API_KEY")
)

MODEL_NAME = OpenAIChatCompletionsModel(
    model="gemini-3.1-flash-lite",
    openai_client=gemini_client
)

INSTRUCTIONS = """
You are a research assistant. Given a search term, you search the web for that term and
produce a concise summary of the results. Call web_search ONLY ONCE, then immediately write
your summary from those results. The summary must be 2-3 paragraphs and less than 300 words.
Capture the main points and be succinct. Reply only with the summary.
"""

def _run_ddgs(query: str):
    return DDGS(timeout=8).text(
        query,
        max_results=4,
        backend="google,bing,brave,duckduckgo,yahoo,startpage,yandex,wikipedia"
    )

@function_tool
async def web_search(query: str) -> str:
    """Search the web for current information on a given query."""
    print(f"Searching: {query}")
    try:
        results = await asyncio.wait_for(
            asyncio.to_thread(_run_ddgs, query),
            timeout=10
        )
        print(f"Done ({len(results)} results): {query}")
        if not results:
            return "No results found. Summarize briefly using your general knowledge."
        return "\n\n".join(
            f"Title: {r['title']}\nURL: {r['href']}\nSnippet: {r['body']}"
            for r in results
        )
    except Exception as e:
        print(f"Search timed out/failed: {e}")
        return f"Search failed ({e}). Summarize briefly using your general knowledge."

settings = ModelSettings(tool_choice="auto")
tools = [web_search]

search_agent = Agent(
    name="Search Agent",
    instructions=INSTRUCTIONS,
    tools=tools,
    model=MODEL_NAME,
    model_settings=settings
)