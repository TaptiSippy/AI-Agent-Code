import json
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

ORDER_DB = {
    "ORD-001": {"status": "Shipped", "carrier": "FedEx", "tracking": "7489234723"},
    "ORD-002": {"status": "Processing", "carrier": None, "tracking": None},
}

# High-level server initialize   (in v2 FastMCP is called MCPServer )
mcp = MCPServer("order-tools")


@mcp.tool()
def get_order_status(order_id: str) -> str:
    """
    Retrieve the current status, carrier, and tracking number for an order.
    Use when the user asks about the status or location of a specific order.
    Do not use for billing or refund questions.

    Args:
        order_id: The order ID, formatted as ORD-XXXX.
    """
    record = ORDER_DB.get(order_id)
    if record is None:
        # to raise ToolError - SDK itself send message is_error=True 
        raise ToolError(
            f"VALIDATION_ERROR: Order '{order_id}' not found. "
            "Confirm the order ID with the user and try again."
        )
    return json.dumps({"order_id": order_id, **record})


if __name__ == "__main__":
    # Default transport="stdio"
    # mcp.run()
    # mcp.run(transport="sse", host="0.0.0.0", port=8000)
    # *Remote / Network server (latest recommended)  Streamable HTTP 
    mcp.run(transport="streamable-http", port=8000)
