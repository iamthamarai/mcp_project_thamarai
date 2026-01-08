from mcp.server.fastmcp import FastMCP

# Initialize FastMCP
# We'll give it a distinct name
mcp = FastMCP("Independent-Math-Server")

@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiply two numbers together."""
    return a * b

@mcp.tool()
def divide(a: float, b: float) -> float:
    """Divide a by b."""
    if b == 0:
        return "Error: Cannot divide by zero"
    return a / b

if __name__ == "__main__":
    # Import uvicorn locally to ensure it's available
    import uvicorn
    
    print("--- Starting Independent SSE Server ---")
    print("This server will stay running in this terminal.")
    
    # FastMCP .run() with sse creates an ASGI app
    # We use the internal starlette/uvicorn setup
    mcp.run(transport="sse")