from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_groq import ChatGroq

from dotenv import load_dotenv  
load_dotenv()

import asyncio

async def main():
    server_config = {
        "Math_Server": {
            "command": "python",
            "args": ["mathserver.py"],
            "transport": "stdio",
        },
        "DB_Server": {
            "command": "python",
            "args": ["dbserver.py"],
            "transport": "stdio",
        },
        "Weather_Server": {
            "url": "http://127.0.0.1:8000/sse",
            "transport": "sse",
        }
    }
    
    import os 
    os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY", "")

    client = MultiServerMCPClient(server_config)
    tools = await client.get_tools()
    model = ChatGroq(
        model="qwen/qwen3.6-27b"
    )

    agent = create_react_agent(model, tools)

    math_response = await agent.ainvoke({"messages": ["What is the square of 35?"]})
    print("Square of 35:", math_response["messages"][-1].content)

    weather_response = await agent.ainvoke({"messages": ["What is the weather in Paris?"]})
    print("Weather:", weather_response["messages"][-1].content)

    db_add_response = await agent.ainvoke({"messages": ["Add a note with title 'MCP Test' and content 'This note was added via the LangGraph agent during integration tests'."]})
    print("Add Note response:", db_add_response["messages"][-1].content)

    db_list_response = await agent.ainvoke({"messages": ["Show me my notes."]})
    print("List Notes response:", db_list_response["messages"][-1].content)



if __name__ == "__main__":
    asyncio.run(main())
