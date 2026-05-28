"""Tests for TRAIDE MCP tools."""

import pytest
from unittest.mock import AsyncMock, patch
import respx
from httpx import Response

from traide_mcp.server import TRAIDEMCPServer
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


@pytest.fixture
def mock_env():
    """Mock environment variables."""
    with patch.dict(
        "os.environ",
        {
            "TRAIDE_API_BASE": "https://api.traidedefi.com",
            "TRAIDE_API_KEY": "test-api-key",
            "TRAIDE_CHAIN_DEFAULT": "8453",
            "TRAIDE_AGENT_WALLET": "0x1234567890123456789012345678901234567890",
        },
        clear=True,
    ):
        yield


@pytest.fixture
def server(mock_env):
    """Create server instance for testing."""
    return TRAIDEMCPServer()


# Test list_pairs
@respx.mock
@pytest.mark.asyncio
async def test_list_pairs_success(server):
    """Test successful listing of trading pairs."""
    mock_response = {
        "chain_id": 8453,
        "pairs": [
            {
                "pair_address": "0xABC123",
                "token_in": "0xTOKEN1",
                "token_out": "0xTOKEN2",
                "fee_tier": 30,
                "tvl_usd": 1000000.0,
                "volume_24h_usd": 500000.0,
            },
            {
                "pair_address": "0xDEF456",
                "token_in": "0xTOKEN3",
                "token_out": "0xTOKEN4",
                "fee_tier": 100,
                "tvl_usd": 2500000.0,
                "volume_24h_usd": 1200000.0,
            },
        ],
    }

    route = respx.get("https://api.traidedefi.com/v1/pairs").mock(
        return_value=Response(200, json=mock_response)
    )

    input_data = ListPairsInput(chain_id=8453, limit=50)
    result = await server.list_pairs(input_data)

    assert result["chain_id"] == 8453
    assert len(result["pairs"]) == 2
    assert result["pairs"][0]["pair_address"] == "0xABC123"
    assert route.called


@respx.mock
@pytest.mark.asyncio
async def test_list_pairs_default_chain(server):
    """Test list_pairs uses default chain when not specified."""
    mock_response = {"chain_id": 8453, "pairs": []}

    route = respx.get("https://api.traidedefi.com/v1/pairs").mock(
        return_value=Response(200, json=mock_response)
    )

    input_data = ListPairsInput()
    result = await server.list_pairs(input_data)

    assert "chain_id" in str(route.calls[0].request.url)
    assert result["chain_id"] == 8453


# Test get_quote
@respx.mock
@pytest.mark.asyncio
async def test_get_quote_success(server):
    """Test successful quote retrieval."""
    mock_response = {
        "amount_out": "950000000000000000",
        "price_impact_bps": 25,
        "route": ["0xTOKEN1", "0xPAIR1", "0xTOKEN2"],
        "gas_estimate_wei": "150000",
        "expires_at": "2026-01-01T12:00:00Z",
    }

    route = respx.post("https://api.traidedefi.com/v1/quote").mock(
        return_value=Response(200, json=mock_response)
    )

    input_data = GetQuoteInput(
        chain_id=8453,
        token_in="0xTOKEN1",
        token_out="0xTOKEN2",
        amount_in="1000000000000000000",
    )
    result = await server.get_quote(input_data)

    assert result["amount_out"] == "950000000000000000"
    assert result["price_impact_bps"] == 25
    assert len(result["route"]) == 3
    assert route.called


@respx.mock
@pytest.mark.asyncio
async def test_get_quote_validation(server):
    """Test get_quote requires all fields."""
    with pytest.raises(ValueError):
        GetQuoteInput(
            chain_id=8453,
            token_in="0xTOKEN1",
            # missing token_out and amount_in
        )


# Test simulate_swap
@respx.mock
@pytest.mark.asyncio
async def test_simulate_swap_success(server):
    """Test successful swap simulation."""
    mock_response = {
        "success": True,
        "amount_out": "940000000000000000",
        "amount_out_min": "930000000000000000",
        "would_revert": False,
        "revert_reason": None,
        "gas_used": "180000",
    }

    route = respx.post("https://api.traidedefi.com/v1/simulate").mock(
        return_value=Response(200, json=mock_response)
    )

    input_data = SimulateSwapInput(
        chain_id=8453,
        token_in="0xTOKEN1",
        token_out="0xTOKEN2",
        amount_in="1000000000000000000",
        slippage_bps=50,
        wallet_address="0x1234567890123456789012345678901234567890",
    )
    result = await server.simulate_swap(input_data)

    assert result["success"] is True
    assert result["would_revert"] is False
    assert result["amount_out"] == "940000000000000000"
    assert route.called


@respx.mock
@pytest.mark.asyncio
async def test_simulate_swap_would_revert(server):
    """Test simulation returns revert info when swap would fail."""
    mock_response = {
        "success": False,
        "amount_out": "0",
        "amount_out_min": "0",
        "would_revert": True,
        "revert_reason": "Insufficient liquidity",
        "gas_used": "0",
    }

    respx.post("https://api.traidedefi.com/v1/simulate").mock(
        return_value=Response(200, json=mock_response)
    )

    input_data = SimulateSwapInput(
        chain_id=8453,
        token_in="0xTOKEN1",
        token_out="0xTOKEN2",
        amount_in="1000000000000000000000000",  # Very large amount
        slippage_bps=50,
        wallet_address="0x1234567890123456789012345678901234567890",
    )
    result = await server.simulate_swap(input_data)

    assert result["success"] is False
    assert result["would_revert"] is True
    assert result["revert_reason"] == "Insufficient liquidity"


# Test get_liquidity
@respx.mock
@pytest.mark.asyncio
async def test_get_liquidity_success(server):
    """Test successful liquidity retrieval."""
    mock_response = {
        "pair_address": "0xABC123",
        "reserves": {
            "token_0": "1000000000000000000000",
            "token_1": "2000000000000000000000",
        },
        "tvl_usd": 5000000.0,
        "volume_24h_usd": 1500000.0,
        "fee_apr_bps": 450,
    }

    route = respx.get(
        "https://api.traidedefi.com/v1/pairs/0xABC123/liquidity"
    ).mock(return_value=Response(200, json=mock_response))

    input_data = GetLiquidityInput(chain_id=8453, pair_address="0xABC123")
    result = await server.get_liquidity(input_data)

    assert result["pair_address"] == "0xABC123"
    assert result["reserves"]["token_0"] == "1000000000000000000000"
    assert result["tvl_usd"] == 5000000.0
    assert result["fee_apr_bps"] == 450
    assert route.called


# Test check_lbp_status
@respx.mock
@pytest.mark.asyncio
async def test_check_lbp_status_active(server):
    """Test LBP status check when active."""
    mock_response = {
        "status": "active",
        "current_price_usd": "2.50",
        "weight_trade": 0.3,
        "weight_usdc": 0.7,
        "ends_at": "2026-02-01T12:00:00Z",
        "tvl_usd": "5000000",
    }

    route = respx.get("https://api.traidedefi.com/v1/lbp/status").mock(
        return_value=Response(200, json=mock_response)
    )

    input_data = CheckLbpStatusInput()
    result = await server.check_lbp_status(input_data)

    assert result["status"] == "active"
    assert result["current_price_usd"] == "2.50"
    assert result["weight_trade"] == 0.3
    assert route.called


@respx.mock
@pytest.mark.asyncio
async def test_check_lbp_status_pre_launch(server):
    """Test LBP status check when pre-launch."""
    mock_response = {
        "status": "pre_launch",
        "current_price_usd": "1.00",
        "weight_trade": 0.5,
        "weight_usdc": 0.5,
        "ends_at": "2026-01-15T12:00:00Z",
        "tvl_usd": "0",
    }

    respx.get("https://api.traidedefi.com/v1/lbp/status").mock(
        return_value=Response(200, json=mock_response)
    )

    input_data = CheckLbpStatusInput()
    result = await server.check_lbp_status(input_data)

    assert result["status"] == "pre_launch"
    assert result["tvl_usd"] == "0"


# Test claim_trade_token_emissions
@respx.mock
@pytest.mark.asyncio
async def test_claim_emissions_success(server):
    """Test successful emissions claim calldata generation."""
    mock_response = {
        "to": "0xEMISSIONS_CONTRACT",
        "data": "0xabcdef1234567890",
        "value": "0",
        "estimated_claim_trade": "1500000000000000000",
        "expires_at": "2026-01-01T12:00:00Z",
    }

    route = respx.post("https://api.traidedefi.com/v1/emissions/claim").mock(
        return_value=Response(200, json=mock_response)
    )

    input_data = ClaimTradeTokenEmissionsInput(
        chain_id=8453,
        wallet_address="0x1234567890123456789012345678901234567890",
        position_id="position-123",
    )
    result = await server.claim_trade_token_emissions(input_data)

    assert result["to"] == "0xEMISSIONS_CONTRACT"
    assert result["data"] == "0xabcdef1234567890"
    assert result["value"] == "0"
    assert result["estimated_claim_trade"] == "1500000000000000000"
    assert route.called


# Test get_x402_receiver
@respx.mock
@pytest.mark.asyncio
async def test_get_x402_receiver_success(server):
    """Test successful x402 receiver retrieval."""
    mock_response = {
        "chain": "base",
        "wallet": "0x897025A3d0260fAeA5Dc705e2037b8AFB0480F23",
        "note": "TRAIDE protocol public x402 receiver on Base",
    }

    route = respx.get("https://api.traidedefi.com/v1/x402/receiver").mock(
        return_value=Response(200, json=mock_response)
    )

    input_data = GetX402ReceiverInput()
    result = await server.get_x402_receiver(input_data)

    assert result["chain"] == "base"
    assert result["wallet"] == "0x897025A3d0260fAeA5Dc705e2037b8AFB0480F23"
    assert "x402" in result["note"].lower()
    assert route.called


# Test list_supported_chains
@respx.mock
@pytest.mark.asyncio
async def test_list_supported_chains_success(server):
    """Test successful chain listing."""
    mock_response = {
        "chains": [
            {
                "chain_id": 8453,
                "name": "Base",
                "status": "testnet",
                "router_address": "0xROUTER1",
                "factory_address": "0xFACTORY1",
            },
            {
                "chain_id": 1,
                "name": "Ethereum",
                "status": "testnet",
                "router_address": "0xROUTER2",
                "factory_address": "0xFACTORY2",
            },
            {
                "chain_id": 42161,
                "name": "Arbitrum",
                "status": "testnet",
                "router_address": "0xROUTER3",
                "factory_address": "0xFACTORY3",
            },
        ]
    }

    route = respx.get("https://api.traidedefi.com/v1/chains").mock(
        return_value=Response(200, json=mock_response)
    )

    input_data = ListSupportedChainsInput()
    result = await server.list_supported_chains(input_data)

    assert len(result["chains"]) == 3
    assert result["chains"][0]["chain_id"] == 8453
    assert result["chains"][0]["name"] == "Base"
    assert result["chains"][0]["status"] == "testnet"
    assert route.called


@respx.mock
@pytest.mark.asyncio
async def test_list_supported_chains_includes_base(server):
    """Test that supported chains includes Base."""
    mock_response = {
        "chains": [
            {
                "chain_id": 8453,
                "name": "Base",
                "status": "testnet",
                "router_address": "0xROUTER1",
                "factory_address": "0xFACTORY1",
            }
        ]
    }

    respx.get("https://api.traidedefi.com/v1/chains").mock(
        return_value=Response(200, json=mock_response)
    )

    input_data = ListSupportedChainsInput()
    result = await server.list_supported_chains(input_data)

    chain_names = [c["name"] for c in result["chains"]]
    assert "Base" in chain_names


# Test error handling
@respx.mock
@pytest.mark.asyncio
async def test_api_error_handling(server):
    """Test that API errors are handled gracefully."""
    from traide_mcp.client import TRAIDEAPIError

    respx.get("https://api.traidedefi.com/v1/pairs").mock(
        return_value=Response(500, json={"error": "Internal server error"})
    )

    input_data = ListPairsInput()

    with pytest.raises(TRAIDEAPIError) as exc_info:
        await server.list_pairs(input_data)

    assert exc_info.value.status_code == 500


@respx.mock
@pytest.mark.asyncio
async def test_not_found_error(server):
    """Test handling of 404 errors."""
    from traide_mcp.client import TRAIDEAPIError

    respx.get(
        "https://api.traidedefi.com/v1/pairs/0xNOTFOUND/liquidity"
    ).mock(return_value=Response(404, json={"error": "Pair not found"}))

    input_data = GetLiquidityInput(
        chain_id=8453, pair_address="0xNOTFOUND"
    )

    with pytest.raises(TRAIDEAPIError) as exc_info:
        await server.get_liquidity(input_data)

    assert exc_info.value.status_code == 404


# Test schema validation
def test_list_pairs_input_validation():
    """Test ListPairsInput schema validation."""
    # Valid inputs
    input1 = ListPairsInput()
    assert input1.limit == 50

    input2 = ListPairsInput(chain_id=1, limit=100)
    assert input2.chain_id == 1
    assert input2.limit == 100

    # Invalid limit
    with pytest.raises(ValueError):
        ListPairsInput(limit=0)

    with pytest.raises(ValueError):
        ListPairsInput(limit=600)


def test_simulate_swap_input_defaults():
    """Test SimulateSwapInput default values."""
    input_data = SimulateSwapInput(
        chain_id=8453,
        token_in="0xTOKEN1",
        token_out="0xTOKEN2",
        amount_in="1000000",
        wallet_address="0xWALLET",
    )

    assert input_data.slippage_bps == 50  # Default


def test_claim_emissions_input_required():
    """Test ClaimTradeTokenEmissionsInput required fields."""
    with pytest.raises(ValueError):
        ClaimTradeTokenEmissionsInput(
            chain_id=8453,
            wallet_address="0xWALLET",
            # missing position_id
        )
