# MCP LangChain Adapter Project

A multi-server Model Context Protocol (MCP) integration with LangChain/LangGraph, demonstrating how an AI agent can simultaneously query multiple MCP servers via different transports:
- **Math Server**: Runs locally via **STDIO** (standard input/output pipes).
- **Weather Server**: Runs locally via **SSE** (Server-Sent Events) over HTTP.

The orchestrator (`client.py`) is powered by LangGraph's `create_react_agent` and Groq's `llama-3.3-70b-versatile` LLM.

---

## Project Structure

- `mathserver.py`: FastMCP math server offering arithmetic tools (`add`, `substract`, `multiply`, `divide`) running on STDIO transport.
- `weather.py`: FastMCP weather server offering weather information via SSE transport on port 8000.
- `client.py`: Client script initializing `MultiServerMCPClient` to orchestrate both servers, compile tools, set up the LangGraph agent, and query both math and weather.
- `requirement.txt`: List of dependencies.
- `.env`: Stores environment secrets (like `GROQ_API_KEY`).
- `.gitignore`: Configured to protect sensitive environment files (like `.env`) and build artifacts from version control.

---

## Prerequisites

- **Python**: 3.10+ recommended.
- **Groq API Key**: You need an active Groq account and API key.

---

## Setup Instructions

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Janviagrawal4127/MCP_Langchain.git
   cd MCP_Langchain
   ```

2. **Set up a virtual environment (optional but recommended)**:
   ```bash
   python -m venv .venv
   # On Windows:
   .venv\Scripts\activate
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirement.txt
   ```

4. **Configure environment variables**:
   Create a `.env` file in the root directory:
   ```env
   GROQ_API_KEY="your-groq-api-key"
   ```

---

## How to Run

### Step 1: Start the SSE Weather Server
Since the Weather Server runs as an SSE HTTP service, you must start it first:
```bash
python weather.py
```
This runs the Server-Sent Events server at `http://localhost:8000/sse`. Keep this terminal window open.

### Step 2: Run the LangGraph Client
Open a second terminal window (ensure the virtual environment is activated and `.env` is loaded) and run the client:
```bash
python client.py
```

### Expected Output
The client will spin up the local `Math_Server` automatically in a subprocess via `stdio`, connect to the running `Weather_Server` over `sse`, fetch all tools from both servers, and execute the agent queries.

You should see output similar to:
```text
Square of 35: The square of 35 is 1225.
Weather: The weather in Paris is sunny.
```
