'''
pip install "mcp>=2"
'''
import json

import anyio
from mcp.server import Server, ServerRequestContext
from mcp.server.stdio import stdio_server
from mcp.types import (
    CallToolRequestParams,
    CallToolResult,
    ListToolsResult,
    PaginatedRequestParams,
    TextContent,
    Tool,
)

ORDER_DB = {
    "ORD-001": {"status": "Shipped", "carrier": "FedEx", "tracking": "7489234723"},
    "ORD-002": {"status": "Processing", "carrier": None, "tracking": None},
}

GET_ORDER_STATUS = Tool(
    name="get_order_status",
    description=(
        "Retrieve the current status, carrier, and tracking number for an order. "
        "Use when the user asks about the status or location of a specific order. "
        "Do not use for billing or refund questions."
    ),
    input_schema={
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The order ID, formatted as ORD-XXXX."
            }
        },
        "required": ["order_id"]
    },
)


async def list_tools(ctx: ServerRequestContext, params: PaginatedRequestParams | None) -> ListToolsResult:
    return ListToolsResult(tools=[GET_ORDER_STATUS])


async def call_tool(ctx: ServerRequestContext, params: CallToolRequestParams) -> CallToolResult:
    if params.name == "get_order_status":
        args = params.arguments or {}
        order_id = args.get("order_id", "")
        record = ORDER_DB.get(order_id)
        if record is None:
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=(
                        f"VALIDATION_ERROR: Order '{order_id}' not found. "
                        "Confirm the order ID with the user and try again."
                    ),
                )],
                is_error=True,
            )
        result = json.dumps({"order_id": order_id, **record})
        return CallToolResult(content=[TextContent(type="text", text=result)])

    return CallToolResult(
        content=[TextContent(type="text", text=f"VALIDATION_ERROR: Unknown tool '{params.name}'.")],
        is_error=True,
    )


server = Server("order-tools", on_list_tools=list_tools, on_call_tool=call_tool)


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    anyio.run(main)