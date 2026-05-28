"""Pydantic v2 schemas for TRAIDE MCP server tool inputs."""

from pydantic import BaseModel, Field


class ListPairsInput(BaseModel):
    """Input schema for list_pairs tool."""
    chain_id: int = Field(default=8453, description="EVM chain ID, defaults to Base 8453")
    limit: int = Field(default=50, ge=1, le=500, description="Maximum number of pairs to return")


class GetQuoteInput(BaseModel):
    """Input schema for get_quote tool."""
    chain_id: int = Field(description="EVM chain ID")
    token_in: str = Field(description="ERC-20 address of input token")
    token_out: str = Field(description="ERC-20 address of output token")
    amount_in: str = Field(description="Amount in wei or smallest unit")


class SimulateSwapInput(BaseModel):
    """Input schema for simulate_swap tool."""
    chain_id: int = Field(description="EVM chain ID")
    token_in: str = Field(description="ERC-20 address of input token")
    token_out: str = Field(description="ERC-20 address of output token")
    amount_in: str = Field(description="Amount in wei or smallest unit")
    slippage_bps: int = Field(default=50, description="Max slippage in basis points")
    wallet_address: str = Field(description="Agent wallet address for simulation")


class GetLiquidityInput(BaseModel):
    """Input schema for get_liquidity tool."""
    chain_id: int = Field(description="EVM chain ID")
    pair_address: str = Field(description="Uniswap V2 pair contract address")


class CheckLbpStatusInput(BaseModel):
    """Input schema for check_lbp_status tool."""
    pass


class ClaimTradeTokenEmissionsInput(BaseModel):
    """Input schema for claim_trade_token_emissions tool."""
    chain_id: int = Field(description="EVM chain ID")
    wallet_address: str = Field(description="Agent wallet address")
    position_id: str = Field(description="TRAIDE LP position ID")


class GetX402ReceiverInput(BaseModel):
    """Input schema for get_x402_receiver tool."""
    pass


class ListSupportedChainsInput(BaseModel):
    """Input schema for list_supported_chains tool."""
    pass
