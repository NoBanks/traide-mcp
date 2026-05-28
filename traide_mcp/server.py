"""TRAIDE MCP Server - x402-payable DEX for AI agents."""

import os
import sys
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from traide_mcp.client import TRAIDEClient, TRAIDEAPIError
from traide_mcp.schemas import (
    ListPairsInput,
    GetQuoteInput,
    SimulateSwapInput,
    GetLiquidityInput,
    CheckLbpStatusInput,
    ClaimTradeTokenEmissionsInput,
    GetX402ReceiverInput,
    ListSupportedChainsInput,
)

# Server instance
APP_NAME = "traide-mcp"
APP_VERSION = "1.0.0"

server = Server(name=APP_NAME, version=APP_VERSION)


def get_client() -> TRAIDEClient:
    """Get configured TRAIDE client from environment."""
    api_base = os.environ.get("TRAIDE_API_BASE")
    if not api_base:
        raise ValueError("TRAIDE_API_BASE environment variable is required")
    api_key = os.environ.get("TRAIDE_API_KEY")
    return TRAIDEClient(api_base=api_base, api_key=api_key)


# Tool definitions
LIST_PAIRS_TOOL = Tool(
    name="list_pairs",
    description="List all available trading pairs on TRAIDE for a given chain.",
    inputSchema={
        "type": "object",
        "properties": {
            "chain_id": {
                "type": "integer",
                "description": "EVM chain ID, defaults to Base 8453"
            },
            "limit": {
                "type": "integer",
                "default": 50,
                "minimum": 1,
                "maximum": 500,
                "description": "Maximum number of pairs to return"
            }
        },
        "required": []
    }
)

GET_QUOTE_TOOL = Tool(
    name="get_quote",
    description="Get a real-time swap quote without executing. Returns expected output amount, price impact, and route.",
    inputSchema={
        "type": "object",
        "properties": {
            "chain_id": {"type": "integer", "description": "EVM chain ID"},
            "token_in": {"type": "string", "description": "ERC-20 address of input token"},
            "token_out": {"type": "string", "description": "ERC-20 address of output token"},
            "amount_in": {"type": "string", "description": "Amount in wei or smallest unit"}
        },
        "required": ["chain_id", "token_in", "token_out", "amount_in"]
    }
)

SIMULATE_SWAP_TOOL = Tool(
    name="simulate_swap",
    description="Dry-run a swap on a fork of the chain. Returns the exact expected output, slippage, and any reverts that would occur. Does NOT execute on chain.",
    inputSchema={
        "type": "object",
        "properties": {
            "chain_id": {"type": "integer", "description": "EVM chain ID"},
            "token_in": {"type": "string", "description": "ERC-20 address of input token"},
            "token_out": {"type": "string", "description": "ERC-20 address of output token"},
            "amount_in": {"type": "string", "description": "Amount in wei or smallest unit"},
            "slippage_bps": {
                "type": "integer",
                "default": 50,
                "description": "Max slippage in basis points"
            },
            "wallet_address": {"type": "string", "description": "Wallet address for simulation"}
        },
        "required": ["chain_id", "token_in", "token_out", "amount_in", "wallet_address"]
    }
)

GET_LIQUIDITY_TOOL = Tool(
    name="get_liquidity",
    description="Read pool liquidity for a specific pair. Returns reserves, TVL, and recent volume.",
    inputSchema={
        "type": "object",
        "properties": {
            "chain_id": {"type": "integer", "description": "EVM chain ID"},
            "pair_address": {"type": "string", "description": "Pair contract address"}
        },
        "required": ["chain_id", "pair_address"]
    }
)

CHECK_LBP_STATUS_TOOL = Tool(
    name="check_lbp_status",
    description="Get the current status of the $TRAIDE liquidity bootstrap pool. Returns current price, weights, time remaining, and TVL.",
    inputSchema={
        "type": "object",
        "properties": {},
        "required": []
    }
)

CLAIM_TRADE_TOKEN_EMISSIONS_TOOL = Tool(
    name="claim_trade_token_emissions",
    description="Build the calldata for the agent to claim accrued $TRAIDE LP emissions for a position. Returns unsigned transaction the agent submits via its own signer.",
    inputSchema={
        "type": "object",
        "properties": {
            "chain_id": {"type": "integer", "description": "EVM chain ID"},
            "wallet_address": {"type": "string", "description": "Wallet address"},
            "position_id": {"type": "string", "description": "TRAIDE LP position ID"}
        },
        "required": ["chain_id", "wallet_address", "position_id"]
    }
)

GET_X402_RECEIVER_TOOL = Tool(
    name="get_x402_receiver",
    description="Return the TRAIDE protocol public x402 receiver wallet on Base for agent-to-protocol micropayments.",
    inputSchema={
        "type": "object",
        "properties": {},
        "required": []
    }
)

LIST_SUPPORTED_CHAINS_TOOL = Tool(
    name="list_supported_chains",
    description="List all chains TRAIDE is currently deployed on, with chain_id, name, and deployment status.",
    inputSchema={
        "type": "object",
        "properties": {},
        "required": []
    }
)


@server.list_tools()
async def list_tools() -> list[Tool]:
    """Return all available tools."""
    return [
        LIST_PAIRS_TOOL,
        GET_QUOTE_TOOL,
        SIMULATE_SWAP_TOOL,
        GET_LIQUIDITY_TOOL,
        CHECK_LBP_STATUS_TOOL,
        CLAIM_TRADE_TOKEN_EMISSIONS_TOOL,
        GET_X402_RECEIVER_TOOL,
        LIST_SUPPORTED_CHAINS_TOOL,
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle tool calls by routing to appropriate handlers."""
    client = get_client()
    
    try:
        if name == "list_pairs":
            return await handle_list_pairs(client, arguments)
        elif name == "get_quote":
            return await handle_get_quote(client, arguments)
        elif name == "simulate_swap":
            return await handle_simulate_swap(client, arguments)
        elif name == "get_liquidity":
            return await handle_get_liquidity(client, arguments)
        elif name == "check_lbp_status":
            return await handle_check_lbp_status(client, arguments)
        elif name == "claim_trade_token_emissions":
            return await handle_claim_trade_token_emissions(client, arguments)
        elif name == "get_x402_receiver":
            return await handle_get_x402_receiver(client, arguments)
        elif name == "list_supported_chains":
            return await handle_list_supported_chains(client, arguments)
        else:
            raise ValueError(f"Unknown tool: {name}")
    except TRAIDEAPIError as e:
        return [TextContent(type="text", text=f"API Error ({e.status_code}): {e.message}")]
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {str(e)}")]


async def handle_list_pairs(client: TRAIDEClient, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle list_pairs tool call."""
    input_data = ListPairsInput(**arguments)
    
    params = {}
    if input_data.chain_id is not None:
        params["chain_id"] = input_data.chain_id
    if input_data.limit is not None:
        params["limit"] = input_data.limit
    
    result = await client.get("/v1/pairs", **params)
    return [TextContent(type="text", text=str(result))]


async def handle_get_quote(client: TRAIDEClient, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle get_quote tool call."""
    input_data = GetQuoteInput(**arguments)
    
    body = {
        "chain_id": input_data.chain_id,
        "token_in": input_data.token_in,
        "token_out": input_data.token_out,
        "amount_in": input_data.amount_in,
    }
    
    result = await client.post("/v1/quote", json=body)
    return [TextContent(type="text", text=str(result))]


async def handle_simulate_swap(client: TRAIDEClient, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle simulate_swap tool call."""
    input_data = SimulateSwapInput(**arguments)
    
    body = {
        "chain_id": input_data.chain_id,
        "token_in": input_data.token_in,
        "token_out": input_data.token_out,
        "amount_in": input_data.amount_in,
        "wallet_address": input_data.wallet_address,
    }
    if input_data.slippage_bps is not None:
        body["slippage_bps"] = input_data.slippage_bps
    
    result = await client.post("/v1/simulate", json=body)
    return [TextContent(type="text", text=str(result))]


async def handle_get_liquidity(client: TRAIDEClient, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle get_liquidity tool call."""
    input_data = GetLiquidityInput(**arguments)
    
    result = await client.get(
        f"/v1/pairs/{input_data.pair_address}/liquidity",
        chain_id=input_data.chain_id
    )
    return [TextContent(type="text", text=str(result))]


async def handle_check_lbp_status(client: TRAIDEClient, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle check_lbp_status tool call."""
    input_data = CheckLbpStatusInput(**arguments)
    
    result = await client.get("/v1/lbp/status")
    return [TextContent(type="text", text=str(result))]


async def handle_claim_trade_token_emissions(client: TRAIDEClient, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle claim_trade_token_emissions tool call."""
    input_data = ClaimTradeTokenEmissionsInput(**arguments)
    
    body = {
        "chain_id": input_data.chain_id,
        "wallet_address": input_data.wallet_address,
        "position_id": input_data.position_id,
    }
    
    result = await client.post("/v1/emissions/claim", json=body)
    return [TextContent(type="text", text=str(result))]


async def handle_get_x402_receiver(client: TRAIDEClient, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle get_x402_receiver tool call."""
    input_data = GetX402ReceiverInput(**arguments)
    
    result = await client.get("/v1/x402/receiver")
    return [TextContent(type="text", text=str(result))]


async def handle_list_supported_chains(client: TRAIDEClient, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle list_supported_chains tool call."""
    input_data = ListSupportedChainsInput(**arguments)
    
    result = await client.get("/v1/chains")
    return [TextContent(type="text", text=str(result))]


async def main() -> None:
    """Main entry point for the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )


def main_sync() -> None:
    """Synchronous entry point for console script."""
    try:
        import asyncio
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main_sync()
