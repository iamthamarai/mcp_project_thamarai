# MCP Multi-Server Orchestrator

This project implements a **Model Context Protocol (MCP)** network that connects a **Groq-powered LLM** to three distinct tool servers. It features an intelligent client that handles math chaining, US weather forecasts, and dynamic tool discovery.

[Image of an MCP architecture showing multiple servers connecting to a single client hub]

## 🚀 Features

- **Dynamic Discovery:** Automatically detects tools from all connected servers at startup.
- **Contextual Math:** Automatically uses the result of the previous calculation as the input for the next (chaining).
- **Smart Weather:** Estimates coordinates for US cities and defaults to NYC if no location is provided.
- **Hybrid Transport:** Supports both `Stdio` (Local) and `SSE` (Remote/Web) server transports simultaneously.
- **Hallucination Guardrail:** Blocks and corrects the LLM if it attempts to use non-existent tools.

---

## 🛠 Project Structure

- `client.py`: The master orchestrator (Groq LLM + MCP Client).
- `server.py`: Local tools (Stdio transport) – `add`, `subtract`.
- `server_sse.py`: Math server (SSE transport, Port 8000) – `multiply`, `divide`.
- `server_weather.py`: Weather server (SSE transport, Port 8001) – `get_forecast`.

---

## 📦 Installation

1. **Clone and Enter Directory:**

   ```bash
   cd mcp_project_thamarai
   ```

2. **Setup Virtual Environment:**

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   ```

3. **Install Dependencies:**

   ```bash
   pip install mcp groq python-dotenv httpx uvicorn starlette
   ```

4. **Setup Environment Variables: Create a .env file in the root:**
   ```bash
   GROQ_API_KEY=your_api_key_here
   ```

---

## 🚦 How to Run

To launch your multi-server network, open **three** separate terminal windows and execute the commands in the order listed below:

| Step  | Terminal   | Command                    | Purpose                                                                |
| :---- | :--------- | :------------------------- | :--------------------------------------------------------------------- |
| **1** | Terminal 1 | `python server_sse.py`     | Starts the **Math Server** on `http://127.0.0.1:8000`                  |
| **2** | Terminal 2 | `python server_weather.py` | Starts the **Weather Server** on `http://127.0.0.1:8001`               |
| **3** | Terminal 3 | `python client.py`         | Launches the **AI Assistant** (Local `server.py` starts automatically) |

### 💡 Quick Launch Tips

- **Order Matters:** Always ensure the SSE servers (Terminals 1 & 2) are running before you start the Client (Terminal 3) so it can discover the tools.
- **Virtual Env:** Make sure you have activated your `.venv` in every terminal window before running the commands.
- **Port Check:** If you get a "Port already in use" error, ensure you don't have old instances of the servers running in the background.

## 💬 Usage Examples

### 1. Math Chaining

> **You:** `add 2 and 2`  
> **Groq:** `The result is 4.0. What would you like to do next?`  
> **You:** `+ 7`  
> **Groq:** `Adding 7 to 4 gives us 11.0.`

### 2. Conversational Weather

> **You:** `What is the weather today?`  
> **Groq:** `Checking NYC... The weather in NYC is 48°F with light fog.`  
> **You:** `What about in Chicago?`  
> **Groq:** `(Estimates Chicago coordinates) In Chicago, it's currently 32°F and windy.`

### 3. Missing Tool Guardrail

> **You:** `Calculate 10 mod 3`  
> **Groq:** `I don't have a tool for that yet.`

---

## ⚠️ Troubleshooting & Limits

- **Rate Limits (429):** If you hit a token limit error, wait ~5 minutes for your Groq quota to reset. The client is programmed to trim history to prevent large token usage.
- **US Only Weather:** The weather tool uses the NWS API, which only provides data for US-based coordinates. If you ask for weather in Chennai, the NWS API will return an error.
- **Syntax Errors (400):** If the LLM misses a bracket in the tool call, the client will catch the error. Try repeating the command if it crashes.
- **Port Conflicts:** Ensure Port 8000 and 8001 are free before starting. You can check this by running `lsof -i :8000` on Mac.
