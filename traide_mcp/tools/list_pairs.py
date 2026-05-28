"""List trading pairs tool for TRAIDE MCP server."""

from typing import Annotated

from mcp.server.fastmcp import Context
from pydantic import BaseModel, Field

from traide_mcp.client import TRAIDEClient
from traide_mcp.schemas import ListPairsInput


class PairInfo(BaseModel):
    """Information about a trading pair."""
    pair_address: str
    token_in: str
    token_out: str
    fee_tier: int
    tvl_usd: float
    volume_24h_usd: float


class ListPairsOutput(BaseModel):
    """Output schema for list_pairs tool."""
    chain_id: int
    pairs: list[PairInfo]


async def list_pairs(
    ctx: Context,
    input_data: ListPairsInput,
) -> ListPairsOutput:
    """
    List all available trading pairs on TRAIDE for a given chain.

    Args:
        ctx: MCP server context
        input_data: Input parameters containing chain_id and limit

    Returns:
        ListPairsOutput with chain_id and list of trading pairs
    """
    client: TRAIDEClient = ctx.request_context.client
    chain_id = input_data.chain_id
    limit = input_data.limit

    params = {
        "chain_id": chain_id,
        "limit": limit,
    }

    response = await client.get("/v1/pairs", **params)

    pairs = [PairInfo(**pair) for pair in response.get("pairs", [])]

    return ListPairsOutput(
        chain_id=response.get("chain_id", chain_id),
        pairs=pairs,
    )
