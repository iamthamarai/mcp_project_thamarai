import asyncio
import os
import json
from dotenv import load_dotenv
from groq import AsyncGroq
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.sse import sse_client

# 1. Setup
load_dotenv()
client = AsyncGroq(api_key=os.getenv("GROQ_API_KEY"))

# Configuration
MATH_URL = "http://127.0.0.1:8000/sse"
WEATHER_URL = "http://127.0.0.1:8001/sse"
MODEL_ID = "llama-3.3-70b-versatile"

async def run_mcp_client():
    local_params = StdioServerParameters(command="python3", args=["server.py"])

    print("Connecting to servers...")
    
    # 2. Establish connections
    async with stdio_client(local_params) as (l_read, l_write), \
               sse_client(MATH_URL) as (m_read, m_write), \
               sse_client(WEATHER_URL) as (w_read, w_write):
        
        async with ClientSession(l_read, l_write) as session_local, \
                   ClientSession(m_read, m_write) as session_math, \
                   ClientSession(w_read, w_write) as session_weather:
            
            # Initialize all sessions
            await asyncio.gather(
                session_local.initialize(),
                session_math.initialize(),
                session_weather.initialize()
            )
            
            # 3. Dynamic Tool Discovery
            l_tools = (await session_local.list_tools()).tools
            m_tools = (await session_math.list_tools()).tools
            w_tools = (await session_weather.list_tools()).tools
            
            all_tools = l_tools + m_tools + w_tools
            valid_tool_names = [t.name for t in all_tools]
            
            # Create tool definitions for Groq
            groq_tools = [
                {
                    "type": "function", 
                    "function": {
                        "name": t.name, 
                        "description": t.description, 
                        "parameters": t.inputSchema
                    }
                } for t in all_tools
            ]

            # 4. Generate Dynamic System Prompt
            tools_list_str = ", ".join(valid_tool_names)
            SYSTEM_PROMPT = f"""
            You are a helpful assistant with access to these tools: {tools_list_str}.

            1. MATH: Always reuse the previous result as the first number 'a'.
            2. WEATHER: Use NYC (40.71, -74.00) if no city is mentioned. Use estimated coordinates if a city is named.
            3. CHAT: You can respond to greetings and casual talk (like 'hello' or 'thanks') without using any tools.
            4. LIMITS: If a requested task is impossible with {tools_list_str}, say: "I don't have a tool for that yet."
            """
            print(f"--- All Servers Online (Tools: {valid_tool_names}) ---")
            history = [{"role": "system", "content": SYSTEM_PROMPT}]

            # 5. Interactive Loop
            while True:
                user_input = await asyncio.to_thread(input, "\nYou: ")
                if user_input.lower() in ["exit", "quit"]: break
                if not user_input.strip(): continue

                history.append({"role": "user", "content": user_input})

                try:
                    response = await client.chat.completions.create(
                        model=MODEL_ID,
                        messages=history,
                        tools=groq_tools,
                        tool_choice="auto"
                    )

                    res_msg = response.choices[0].message
                    
                    if res_msg.tool_calls:
                        history.append(res_msg)
                        
                        for tool_call in res_msg.tool_calls:
                            name = tool_call.function.name
                            args = json.loads(tool_call.function.arguments)
                            
                            # SAFETY CHECK: Hallucination Guardrail
                            if name not in valid_tool_names:
                                print(f"[!] Blocked unknown tool: {name}")
                                history.append({
                                    "role": "tool",
                                    "tool_call_id": tool_call.id,
                                    "name": name,
                                    "content": f"Error: Tool '{name}' is unavailable. Tell the user you don't have it."
                                })
                                continue

                            # 6. ROUTING
                            if name in [t.name for t in l_tools]:
                                print(f"[*] Local: {name}({args})")
                                result = await session_local.call_tool(name, args)
                            elif name in [t.name for t in m_tools]:
                                print(f"[*] Math (8000): {name}({args})")
                                result = await session_math.call_tool(name, args)
                            else:
                                print(f"[*] Weather (8001): {name}({args})")
                                result = await session_weather.call_tool(name, args)

                            history.append({
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "name": name,
                                "content": result.content[0].text
                            })

                        # Get final summary from AI
                        final_res = await client.chat.completions.create(
                            model=MODEL_ID,
                            messages=history
                        )
                        history.append(final_res.choices[0].message)
                        print(f"Groq: {final_res.choices[0].message.content}")
                    else:
                        history.append(res_msg)
                        print(f"Groq: {res_msg.content}")

                except Exception as e:
                    print(f"Connection Error: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(run_mcp_client())
    except KeyboardInterrupt:
        print("\nGoodbye!")