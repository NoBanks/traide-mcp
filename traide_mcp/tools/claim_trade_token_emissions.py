"""Tool for claiming $TRAIDE LP emissions."""

from typing import Annotated

from pydantic import BaseModel, Field

from traide_mcp.client import TRAIDEClient
from traide_mcp.schemas import ToolDefinition, ToolInput, ToolOutput


class ClaimTradeTokenEmissionsInput(BaseModel):
    """Input schema for claim_trade_token_emissions tool."""

    chain_id: Annotated[int, Field(description="EVM chain ID")]
    wallet_address: Annotated[str, Field(description="Agent wallet address")]
    position_id: Annotated[str, Field(description="TRAIDE LP position ID")]


class ClaimTradeTokenEmissionsOutput(BaseModel):
    """Output schema for claim_trade_token_emissions tool."""

    to: str
    data: str
    value: str
    estimated_claim_trade: str
    expires_at: str


async def claim_trade_token_emissions(
    client: TRAIDEClient,
    chain_id: int,
    wallet_address: str,
    position_id: str,
) -> ClaimTradeTokenEmissionsOutput:
    """
    Build the calldata for the agent to claim accrued $TRAIDE LP emissions
    for a position. Returns unsigned transaction the agent submits via its own signer.

    Args:
        client: TRAIDE API client
        chain_id: EVM chain ID
        wallet_address: Agent wallet address
        position_id: TRAIDE LP position ID

    Returns:
        Unsigned transaction data for claiming emissions
    """
    response = await client.post(
        "/v1/emissions/claim",
        json={
            "chain_id": chain_id,
            "wallet_address": wallet_address,
            "position_id": position_id,
        },
    )
    return ClaimTradeTokenEmissionsOutput(**response)


TOOL_DEFINITION = ToolDefinition(
    name="claim_trade_token_emissions",
    description="Build the calldata for the agent to claim accrued $TRAIDE LP emissions for a position. Returns unsigned transaction the agent submits via its own signer.",
    input_schema=ToolInput(ClaimTradeTokenEmissionsInput),
    output_schema=ToolOutput(ClaimTradeTokenEmissionsOutput),
    handler=claim_trade_token_emissions,
)
