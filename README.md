# MCP LangChain Adapter Project

A multi-server Model Context Protocol (MCP) integration with LangChain and LangGraph, demonstrating how a single AI agent can dynamically discover, coordinate, and query multiple MCP servers via different communication transports:
- **Math Server**: Runs locally via **STDIO** (standard input/output pipes).
- **SQLite DB Server**: Runs locally via **STDIO** (standard input/output pipes) to store and retrieve user notes.
- **Weather Server**: Runs locally via **SSE** (Server-Sent Events) over HTTP to fetch live forecasts using the free Open-Meteo API.

The orchestrator can be run as a console application ([client.py](file:///c:/Users/janvi/MCP_Langchain/client.py)) or as a web application ([app.py](file:///c:/Users/janvi/MCP_Langchain/app.py)) with an interactive Streamlit UI.

---

## Key Features

1. **Multi-Server Orchestration**: Seamlessly queries three distinct MCP servers running on different protocols simultaneously.
2. **LangGraph Agentic Flow**: Uses LangGraph's `create_react_agent` to reason about user queries and decide when/which server tools to call.
3. **Interactive Web Dashboard**: A built-in Streamlit app that showcases chat history, displays active server connections, and logs detailed tool execution steps in real-time.
4. **Live Weather Integration**: Connects to the live Open-Meteo API to fetch real-world coordinates and forecast data for any city.
5. **Persistent DB Operations**: A dedicated SQLite server allowing the agent to save notes, look up records, and manage text state dynamically.

---

## Project Structure

- [mathserver.py](file:///c:/Users/janvi/MCP_Langchain/mathserver.py): FastMCP math server offering arithmetic tools (`add`, `substract`, `multiply`, `divide`).
- [weather.py](file:///c:/Users/janvi/MCP_Langchain/weather.py): FastMCP weather server offering live weather forecasts via Open-Meteo API.
- [dbserver.py](file:///c:/Users/janvi/MCP_Langchain/dbserver.py): FastMCP database server (`DB_Server`) managing a local SQLite database (`data.db`) for note-taking tools (`add_note`, `list_notes`).
- [client.py](file:///c:/Users/janvi/MCP_Langchain/client.py): Command-line client initializing `MultiServerMCPClient` to orchestrate all three servers and execute a series of tool-use integration tests.
- [app.py](file:///c:/Users/janvi/MCP_Langchain/app.py): Complete Streamlit web interface with interactive chat, live tool log inspectability, and automatic background SSE weather server management.
- [requirement.txt](file:///c:/Users/janvi/MCP_Langchain/requirement.txt): Python dependency file.
- [.env](file:///c:/Users/janvi/MCP_Langchain/.env): Config file storing environment secrets (e.g. `GROQ_API_KEY`).
- [.gitignore](file:///c:/Users/janvi/MCP_Langchain/.gitignore): Git ignore list configured to ignore temporary database files and `.env`.

---

## Prerequisites

- **Python**: 3.10+ installed.
- **Groq API Key**: A valid Groq API key is required to query the LLM.

---

## Setup Instructions

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/Janviagrawal4127/MCP_Langchain.git
   cd MCP_Langchain
   ```

2. **Set up a Virtual Environment**:
   ```bash
   python -m venv .venv
   # On Windows:
   .venv\Scripts\activate
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirement.txt
   ```

4. **Configure Environment Variables**:
   Create a `.env` file in the root directory:
   ```env
   GROQ_API_KEY="your-groq-api-key"
   ```

---

## How to Run the Application

You can interact with the agent either via the **Command-line Interface (CLI)** or the **Streamlit Web Dashboard**.

### Option A: Running via Streamlit Web UI (Recommended)

The Streamlit dashboard handles spawning the SSE weather server in the background automatically if it's not already running.

To launch the dashboard:
```bash
streamlit run app.py
```
Open the local URL displayed in the terminal (typically `http://localhost:8501`) to start chatting!

### Option B: Running via Command Line (CLI)

1. **Start the SSE Weather Server**:
   Since the Weather Server runs as an SSE HTTP service, start it first in one terminal:
   ```bash
   python weather.py
   ```
   This runs the Server-Sent Events server at `http://localhost:8000/sse`. Keep this terminal window open.

2. **Run the Client Script**:
   Open a second terminal window, activate the virtual environment, and run:
   ```bash
   python client.py
   ```

   The script will automatically spawn the STDIO-based Math and DB servers, query all three servers, execute test prompts, and print the results in your console.
