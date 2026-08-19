import streamlit as st
import asyncio
import subprocess
import socket
import sys
import os
import time
import atexit
from dotenv import load_dotenv

# Load env variables
load_dotenv()

# Streamlit Page Configuration
st.set_page_config(
    page_title="MCP LangChain Multi-Server Agent",
    page_icon="🤖",
    layout="wide"
)

# Sidebar: API configuration & Server Status
st.sidebar.title("🛠️ MCP Agent Control Center")

# Groq API Key Handling
groq_api_key = os.getenv("GROQ_API_KEY", "")
if not groq_api_key:
    groq_api_key = st.sidebar.text_input("Groq API Key", type="password")
    if groq_api_key:
        os.environ["GROQ_API_KEY"] = groq_api_key
else:
    st.sidebar.success("🔑 Groq API Key loaded from environment")

# Subprocess Management for SSE Weather Server
def is_port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('127.0.0.1', port)) == 0

@st.cache_resource
def start_weather_server():
    if is_port_in_use(8000):
        return "already_running"
    
    # Start the SSE weather server in the background
    cmd = [sys.executable, "weather.py"]
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    # Register termination handler
    atexit.register(proc.terminate)
    
    # Give it a brief moment to boot up
    time.sleep(2)
    return "started"

# Start weather server on load and report status
weather_status = start_weather_server()
if weather_status == "already_running":
    st.sidebar.info("🌦️ SSE Weather Server is already running (port 8000)")
elif weather_status == "started":
    st.sidebar.success("🌦️ SSE Weather Server started successfully!")

# Async Setup for LangChain MCP Client and LangGraph Agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

async def get_agent_and_tools():
    server_config = {
        "Math_Server": {
            "command": sys.executable,
            "args": ["mathserver.py"],
            "transport": "stdio",
        },
        "DB_Server": {
            "command": sys.executable,
            "args": ["dbserver.py"],
            "transport": "stdio",
        },
        "Weather_Server": {
            "url": "http://127.0.0.1:8000/sse",
            "transport": "sse",
        }
    }
    
    client = MultiServerMCPClient(server_config)
    # Retrieve all tools from all servers dynamically
    tools = await client.get_tools()
    
    # groq model selection
    model = ChatGroq(model="qwen/qwen3.6-27b")
    agent = create_react_agent(model, tools)
    
    return agent, tools

# Run initialization in the event loop if API Key exists
if os.getenv("GROQ_API_KEY"):
    if "agent" not in st.session_state:
        try:
            agent, tools = asyncio.run(get_agent_and_tools())
            st.session_state.agent = agent
            st.session_state.tools = tools
        except Exception as e:
            st.sidebar.error(f"Failed to load tools: {str(e)}")
            st.stop()
            
    # Display Available Tools in the sidebar
    if "tools" in st.session_state:
        st.sidebar.subheader("🔌 Available MCP Tools")
        for tool in st.session_state.tools:
            with st.sidebar.expander(f"🔧 {tool.name}"):
                st.write(tool.description)
else:
    st.sidebar.warning("⚠️ Set Groq API Key to load registered tools.")

# Main Application UI
st.title("🤖 MCP Multi-Server AI Agent")
st.markdown("""
This dashboard showcases a multi-server **Model Context Protocol (MCP)** integration with **LangChain** and **LangGraph**. 
The agent dynamically discovers and calls tools across multiple servers:
1. **Math Server** (via `stdio` transport)
2. **SQLite DB Server** (via `stdio` transport)
3. **Weather Server** (via `sse` transport)
""")

# Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # If there are tool calls, display them inside an expander
        if "steps" in message and message["steps"]:
            for step in message["steps"]:
                with st.expander(f"⚙️ Tool Call: {step['tool']}", expanded=False):
                    st.code(f"Arguments: {step['args']}")
                    st.code(f"Result: {step['result']}")

# Async execution runner
async def run_agent_workflow(user_query: str):
    agent = st.session_state.agent
    steps = []
    final_response = ""
    
    # We invoke the agent and capture messages
    result = await agent.ainvoke({"messages": [HumanMessage(content=user_query)]})
    
    # Extract intermediate tool steps
    messages = result.get("messages", [])
    
    # Let's iterate through the messages to reconstruct the execution steps
    for i, msg in enumerate(messages):
        # When LLM requests tool calls:
        if isinstance(msg, AIMessage) and msg.tool_calls:
            for tc in msg.tool_calls:
                # Find the corresponding tool response
                tool_result_content = "No result returned"
                for subsequent_msg in messages[i+1:]:
                    if isinstance(subsequent_msg, ToolMessage) and subsequent_msg.tool_call_id == tc["id"]:
                        tool_result_content = subsequent_msg.content
                        break
                steps.append({
                    "tool": tc["name"],
                    "args": tc["args"],
                    "result": tool_result_content
                })
        
        # Final answer is the last AIMessage content
        if isinstance(msg, AIMessage) and not msg.tool_calls:
            final_response = msg.content
            
    # Fallback if no clean final response was captured
    if not final_response and messages:
        final_response = messages[-1].content
        
    return final_response, steps

# User Input
if prompt := st.chat_input("Ask the agent to calculate, check weather, or write to database..."):
    if not os.getenv("GROQ_API_KEY"):
        st.error("Please set your Groq API Key in the sidebar to proceed.")
    else:
        # Render user message
        with st.chat_message("user"):
            st.markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Generate response
        with st.chat_message("assistant"):
            status_placeholder = st.empty()
            with status_placeholder.container():
                st.info("Thinking and coordinating with MCP servers...")
            
            try:
                # Execute agent query
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                response, steps = loop.run_until_complete(run_agent_workflow(prompt))
                loop.close()
                
                # Clear info status and render result
                status_placeholder.empty()
                st.markdown(response)
                
                # Render tool step logs if they exist
                if steps:
                    for step in steps:
                        with st.expander(f"⚙️ Tool Call: {step['tool']}", expanded=False):
                            st.code(f"Arguments: {step['args']}")
                            st.code(f"Result: {step['result']}")
                            
                # Save to history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response,
                    "steps": steps
                })
                
            except Exception as e:
                status_placeholder.empty()
                st.error(f"An error occurred: {str(e)}")
