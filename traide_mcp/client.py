"""TRAIDE MCP Client - HTTP client wrapper for TRAIDE protocol API."""

from __future__ import annotations

import os
from typing import Any

import httpx

__all__ = ["TRAIDEClient", "TRAIDEAPIError"]


class TRAIDEAPIError(Exception):
    """Exception raised when the TRAIDE API returns an error response."""

    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        self.message = message
        super().__init__(f"TRAIDE API error ({status_code}): {message}")


class TRAIDEClient:
    """Async HTTP client for the TRAIDE protocol API."""

    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        timeout: float = 30.0,
    ) -> None:
        """Initialize the TRAIDE client.

        Args:
            base_url: Base URL for the TRAIDE API. Defaults to TRAIDE_API_BASE env var.
            api_key: Bearer token for authenticated reads. Defaults to TRAIDE_API_KEY env var.
            timeout: Request timeout in seconds. Defaults to 30.0.
        """
        self.base_url = (base_url or os.environ.get("TRAIDE_API_BASE", "")).rstrip("/")
        if not self.base_url:
            raise ValueError("TRAIDE_API_BASE environment variable is required")

        self.api_key = api_key or os.environ.get("TRAIDE_API_KEY")
        self.timeout = timeout
        self._client: httpx.AsyncClient | None = None

    def _get_headers(self) -> dict[str, str]:
        """Build request headers."""
        headers: dict[str, str] = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    async def _ensure_client(self) -> httpx.AsyncClient:
        """Lazily initialize the HTTP client."""
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers=self._get_headers(),
                timeout=self.timeout,
            )
        return self._client

    async def get(self, path: str, **params: Any) -> dict[str, Any]:
        """Perform a GET request to the TRAIDE API.

        Args:
            path: API endpoint path (e.g., "/v1/pairs").
            **params: Query parameters to include in the request.

        Returns:
            Parsed JSON response as a dictionary.

        Raises:
            TRAIDEAPIError: If the API returns an error status code.
        """
        client = await self._ensure_client()
        try:
            response = await client.get(path, params=params)
            if not response.is_success:
                raise TRAIDEAPIError(
                    status_code=response.status_code,
                    message=response.text or "Unknown error",
                )
            return response.json()
        except httpx.HTTPStatusError as exc:
            raise TRAIDEAPIError(
                status_code=exc.response.status_code,
                message=exc.response.text or "HTTP error",
            ) from exc

    async def post(self, path: str, json: dict[str, Any] | None = None) -> dict[str, Any]:
        """Perform a POST request to the TRAIDE API.

        Args:
            path: API endpoint path (e.g., "/v1/quote").
            json: JSON body to include in the request.

        Returns:
            Parsed JSON response as a dictionary.

        Raises:
            TRAIDEAPIError: If the API returns an error status code.
        """
        client = await self._ensure_client()
        try:
            response = await client.post(path, json=json)
            if not response.is_success:
                raise TRAIDEAPIError(
                    status_code=response.status_code,
                    message=response.text or "Unknown error",
                )
            return response.json()
        except httpx.HTTPStatusError as exc:
            raise TRAIDEAPIError(
                status_code=exc.response.status_code,
                message=exc.response.text or "HTTP error",
            ) from exc

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    async def __aenter__(self) -> "TRAIDEClient":
        """Async context manager entry."""
        await self._ensure_client()
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Async context manager exit."""
        await self.close()
