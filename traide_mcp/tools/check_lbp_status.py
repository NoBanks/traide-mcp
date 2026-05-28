"""Tool to check the current status of the $TRAIDE liquidity bootstrap pool."""

from typing import Any

from mcp.server.fastmcp import Context

from traide_mcp.schemas import CheckLbpStatusInput
from traide_mcp.client import TRAIDEClient, TRAIDEAPIError


async def check_lbp_status(
    ctx: Context,
    input_data: CheckLbpStatusInput,
) -> dict[str, Any]:
    """
    Get the current status of the $TRAIDE liquidity bootstrap pool.
    
    Returns current price, weights, time remaining, and TVL.
    """
    client: TRAIDEClient = ctx.request_context.client.state.traide_client
    
    try:
        result = await client.get("/v1/lbp/status")
        return result
    except TRAIDEAPIError as e:
        return {
            "error": f"Failed to fetch LBP status: {e.message}",
            "status_code": e.status_code,
        }
    except Exception as e:
        return {
            "error": f"Unexpected error fetching LBP status: {str(e)}",
        }
