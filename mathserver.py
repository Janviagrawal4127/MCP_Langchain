from mcp.server.fastmcp import FastMCP

mcp=FastMCP("Math_Server")

@mcp.tool()
def add (a:int, b:int)->int:
    """Add two numbers"""
    return a+b

@mcp.tool()
def substract (a:int, b:int)->int:
    """Substract two numbers"""
    return a-b

@mcp.tool()
def multiply (a:int, b:int)->int:
    """Multiply two numbers"""
    return a*b

@mcp.tool()
def divide (a:int, b:int)->int:
    """Divide two numbers"""
    return a/b


if __name__ == "__main__":
    mcp.run(transport="stdio")