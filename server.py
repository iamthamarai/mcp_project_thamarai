from mcp.server.fastmcp import FastMCP

# Initialize the server
mcp = FastMCP("MathServer")

@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers together."""
    return a + b

@mcp.tool()
def subtract(a: float, b: float) -> float:
    """Subtract b from a."""
    return a - b

if __name__ == "__main__":
    mcp.run(transport="stdio")