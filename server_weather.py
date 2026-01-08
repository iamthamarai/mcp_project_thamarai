import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("WeatherServer")

@mcp.tool()
async def get_forecast(latitude: float, longitude: float) -> str:
    """Get a 5-day weather forecast for US coordinates."""
    url = f"https://api.weather.gov/points/{latitude},{longitude}"
    headers = {"User-Agent": "MCP-Test-App/1.0"}
    
    async with httpx.AsyncClient() as client:
        # Step 1: Get the forecast URL for these coordinates
        resp = await client.get(url, headers=headers)
        if resp.status_code != 200:
            return "Error: Could not find forecast for these coordinates. (NWS only supports US)"
        
        forecast_url = resp.json()["properties"]["forecast"]
        
        # Step 2: Get the actual forecast
        forecast_resp = await client.get(forecast_url, headers=headers)
        periods = forecast_resp.json()["properties"]["periods"]
        
        # Format the first 3 periods
        summary = [f"{p['name']}: {p['temperature']}°{p['temperatureUnit']} - {p['shortForecast']}" for p in periods[:3]]
        return "\n".join(summary)

if __name__ == "__main__":
    # We run this on 8001
    # Start an HTTP server on port 8000
    import uvicorn
    starlette_app = mcp.sse_app()
    
    print("Starting Weather Server on Port 8001...")
    uvicorn.run(starlette_app, host="127.0.0.1", port=8001)