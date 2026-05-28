"""List supported chains tool for TRAIDE MCP Server."""

from typing import Any

from mcp.types import Tool, TextContent

from traide_mcp.schemas import ListSupportedChainsInput
from traide_mcp.client import TRAIDEClient, TRAIDEAPIError


def get_list_supported_chains_tool() -> Tool:
    """Return the list_supported_chains tool definition."""
    return Tool(
        name="list_supported_chains",
        description="List all chains TRAIDE is currently deployed on, with chain_id, name, and deployment status.",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    )


async def list_supported_chains(
    client: TRAIDEClient,
    input_data: ListSupportedChainsInput
) -> TextContent:
    """
    List all supported chains on TRAIDE.

    Args:
        client: TRAIDE API client
        input_data: Input data (empty for this tool)

    Returns:
        TextContent with chain information
    """
    try:
        result = await client.get("/v1/chains")
        return TextContent(
            type="text",
            text="",
            data=result
        )
    except TRAIDEAPIError as e:
        return TextContent(
            type="text",
            text="",
            data={"error": f"API error: {e.message}", "status_code": e.status_code}
        )
    except Exception as e:
        return TextContent(
            type="text",
            text="",
            data={"error": f"Unexpected error: {str(e)}"}
        )
