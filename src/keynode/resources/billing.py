from __future__ import annotations
from typing import Any


class BillingResource:
    """Access billing information."""

    def __init__(self, client):
        self._client = client

    def me(self, period: str = "7d") -> dict[str, Any]:
        """Get current credit, spending, transactions, and GPU billing."""
        return self._client.get("/billing/me", params={"period": period})

    def plans(self) -> list[dict[str, Any]]:
        """List available billing plans."""
        return self._client.get("/billing/plans")
