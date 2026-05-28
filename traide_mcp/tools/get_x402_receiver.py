"""Tool for getting the TRAIDE x402 receiver wallet."""

from typing import Any

from ..schemas import GetX402ReceiverInput
from ..client import TRAIDEClient


async def get_x402_receiver(
    client: TRAIDEClient,
    input_data: GetX402ReceiverInput,
) -> dict[str, Any]:
    """
    Get the TRAIDE protocol public x402 receiver wallet on Base.
    
    This endpoint returns the wallet address that agents can use to send
    x402 micropayments to the TRAIDE protocol for premium services.
    
    Args:
        client: TRAIDE API client
        input_data: Input data (empty for this tool)
    
    Returns:
        dict containing chain, wallet address, and note
    """
    response = await client.get("/v1/x402/receiver")
    return response


TOOL_SPEC = {
    "name": "get_x402_receiver",
    "description": "Return the TRAIDE protocol public x402 receiver wallet on Base for agent-to-protocol micropayments.",
    "inputSchema": GetX402ReceiverInput.model_json_schema(),
}
