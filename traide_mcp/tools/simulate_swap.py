"""Simulate swap tool for TRAIDE MCP server."""

from typing import Annotated

from mcp.types import Tool, TextContent
from pydantic import BaseModel, Field

from traide_mcp.client import TRAIDEClient, TRAIDEAPIError
from traide_mcp.schemas import SimulateSwapInput


class SimulateSwapOutput(BaseModel):
    """Output schema for simulate_swap tool."""
    success: bool
    amount_out: str
    amount_out_min: str
    would_revert: bool
    revert_reason: str | None = None
    gas_used: str


async def simulate_swap(
    client: TRAIDEClient,
    input_data: SimulateSwapInput,
) -> TextContent:
    """
    Dry-run a swap on a fork of the chain.
    
    Returns the exact expected output, slippage, and any reverts that would occur.
    Does NOT execute on chain.
    """
    payload = {
        "chain_id": input_data.chain_id,
        "token_in": input_data.token_in,
        "token_out": input_data.token_out,
        "amount_in": input_data.amount_in,
        "slippage_bps": input_data.slippage_bps,
        "wallet_address": input_data.wallet_address,
    }
    
    try:
        result = await client.post("/v1/simulate", json=payload)
        return TextContent(
            type="text",
            text=f"Swap simulation successful:\n"
                 f"Success: {result.get('success')}\n"
                 f"Amount Out: {result.get('amount_out')}\n"
                 f"Amount Out Min: {result.get('amount_out_min')}\n"
                 f"Would Revert: {result.get('would_revert')}\n"
                 f"Revert Reason: {result.get('revert_reason', 'N/A')}\n"
                 f"Gas Used: {result.get('gas_used')}"
        )
    except TRAIDEAPIError as e:
        return TextContent(
            type="text",
            text=f"Swap simulation failed: {e.message}"
        )


def get_simulate_swap_tool() -> Tool:
    """Return the simulate_swap tool definition."""
    return Tool(
        name="simulate_swap",
        description="Dry-run a swap on a fork of the chain. Returns the exact expected output, slippage, and any reverts that would occur. Does NOT execute on chain.",
        inputSchema={
            "type": "object",
            "properties": {
                "chain_id": {
                    "type": "integer",
                    "description": "EVM chain ID"
                },
                "token_in": {
                    "type": "string",
                    "description": "ERC-20 address of input token"
                },
                "token_out": {
                    "type": "string",
                    "description": "ERC-20 address of output token"
                },
                "amount_in": {
                    "type": "string",
                    "description": "Amount in wei or smallest unit"
                },
                "slippage_bps": {
                    "type": "integer",
                    "default": 50,
                    "description": "Max slippage in basis points"
                },
                "wallet_address": {
                    "type": "string",
                    "description": "Agent wallet address"
                }
            },
            "required": ["chain_id", "token_in", "token_out", "amount_in", "wallet_address"]
        }
    )
