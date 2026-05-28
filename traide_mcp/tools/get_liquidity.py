"""Get liquidity tool for TRAIDE MCP server."""

from typing import Annotated

from pydantic import BaseModel, Field

from traide_mcp.client import TRAIDEClient
from traide_mcp.schemas import GetLiquidityInput


class LiquidityReserves(BaseModel):
    """Reserves for each token in the pair."""
    token_0: str
    token_1: str


class GetLiquidityResult(BaseModel):
    """Result of get_liquidity tool call."""
    pair_address: str
    reserves: LiquidityReserves
    tvl_usd: float
    volume_24h_usd: float
    fee_apr_bps: int


async def get_liquidity(
    client: TRAIDEClient,
    input_data: GetLiquidityInput,
) -> GetLiquidityResult:
    """
    Read pool liquidity for a specific pair.
    
    Returns reserves, TVL, and recent volume.
    """
    path = f"/v1/pairs/{input_data.pair_address}/liquidity"
    params = {"chain_id": input_data.chain_id}
    
    response = await client.get(path, **params)
    
    return GetLiquidityResult(
        pair_address=response["pair_address"],
        reserves=LiquidityReserves(
            token_0=response["reserves"]["token_0"],
            token_1=response["reserves"]["token_1"],
        ),
        tvl_usd=response["tvl_usd"],
        volume_24h_usd=response["volume_24h_usd"],
        fee_apr_bps=response["fee_apr_bps"],
    )


TOOL_DEFINITION = {
    "name": "get_liquidity",
    "description": "Read pool liquidity for a specific pair. Returns reserves, TVL, and recent volume.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "chain_id": {
                "type": "integer",
                "description": "EVM chain ID",
            },
            "pair_address": {
                "type": "string",
                "description": "The pair/pool contract address",
            },
        },
        "required": ["chain_id", "pair_address"],
    },
}
