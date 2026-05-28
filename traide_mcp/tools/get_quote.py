"""Get a real-time swap quote from TRAIDE."""

from typing import Any

from pydantic import BaseModel, Field

from traide_mcp.client import TRAIDEClient


class GetQuoteInput(BaseModel):
    """Input schema for get_quote tool."""

    chain_id: int = Field(description="EVM chain ID")
    token_in: str = Field(description="ERC-20 address of input token")
    token_out: str = Field(description="ERC-20 address of output token")
    amount_in: str = Field(description="Amount in wei or smallest unit")


class GetQuoteOutput(BaseModel):
    """Output schema for get_quote tool."""

    amount_out: str = Field(description="Expected output amount")
    price_impact_bps: int = Field(description="Price impact in basis points")
    route: list = Field(description="Swap route")
    gas_estimate_wei: str = Field(description="Estimated gas in wei")
    expires_at: str = Field(description="Quote expiration time in ISO8601 format")


async def get_quote(
    client: TRAIDEClient,
    chain_id: int,
    token_in: str,
    token_out: str,
    amount_in: str,
) -> dict[str, Any]:
    """
    Get a real-time swap quote without executing.

    Returns expected output amount, price impact, and route.
    """
    payload = {
        "chain_id": chain_id,
        "token_in": token_in,
        "token_out": token_out,
        "amount_in": amount_in,
    }

    response = await client.post("/v1/quote", json=payload)
    return response


def create_get_quote_tool() -> dict[str, Any]:
    """Create the get_quote tool definition for MCP."""

    async def handler(
        arguments: dict[str, Any] | None,
    ) -> list[dict[str, Any]]:
        if not arguments:
            raise ValueError("Arguments are required")

        input_data = GetQuoteInput(**arguments)

        async with TRAIDEClient() as client:
            result = await get_quote(
                client=client,
                chain_id=input_data.chain_id,
                token_in=input_data.token_in,
                token_out=input_data.token_out,
                amount_in=input_data.amount_in,
            )

        return [result]

    return {
        "name": "get_quote",
        "description": "Get a real-time swap quote without executing. Returns expected output amount, price impact, and route.",
        "inputSchema": GetQuoteInput.model_json_schema(),
        "handler": handler,
    }
